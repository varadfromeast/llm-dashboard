"""Scraping service - orchestrates scraping and storage."""
import logging
import json
from datetime import timedelta
from typing import List, Optional

from app.models import database as db_module
from app.scrapers.base import ModelData
from app.scrapers.registry import ALL_SCRAPERS, get_all_scrapers, get_scraper_by_name
from app.services.ranking import RankingEngine
from app.api.websocket import broadcast_update
from app.utils import utc_now

logger = logging.getLogger(__name__)

ranking_engine = RankingEngine()


async def run_all_scrapers() -> dict:
    """Run all scrapers and store results."""
    scrapers = get_all_scrapers()
    results = {
        "total_models": 0,
        "providers": {},
        "errors": [],
        "started_at": utc_now().isoformat(),
        "total_providers": len(scrapers),
    }

    all_models: List[ModelData] = []
    
    for index, scraper in enumerate(scrapers, start=1):
        provider = scraper.PROVIDER_NAME
        run = None
        
        try:
            # Record scrape run
            run_id = None
            async with db_module.async_session() as session:
                run = db_module.ScrapeRun(provider=provider, started_at=utc_now())
                session.add(run)
                await session.commit()
                run_id = run.id  # Save ID before session closes
            
            # Scrape
            models = await scraper.scrape()
            all_models.extend(models)
            
            # Update run record
            if run_id is not None:
                async with db_module.async_session() as session:
                    from sqlalchemy import select
                    result = await session.execute(
                        select(db_module.ScrapeRun).where(db_module.ScrapeRun.id == run_id)
                    )
                    run_record = result.scalar_one()
                    run_record.completed_at = utc_now()
                    run_record.success = True
                    run_record.models_found = len(models)
                    await session.commit()
            
            results["providers"][provider] = {
                "models_found": len(models),
                "status": "success",
            }
            results["total_models"] += len(models)
            
        except Exception as e:
            logger.error(f"Scraper {provider} failed: {e}")
            
            if run_id is not None:
                try:
                    async with db_module.async_session() as session:
                        from sqlalchemy import select
                        result = await session.execute(
                            select(db_module.ScrapeRun).where(db_module.ScrapeRun.id == run_id)
                        )
                        run_record = result.scalar_one()
                        run_record.completed_at = utc_now()
                        run_record.success = False
                        run_record.error_message = str(e)
                        await session.commit()
                except Exception as inner_e:
                    logger.error(f"Failed to record error for {provider}: {inner_e}")
            
            results["providers"][provider] = {
                "models_found": 0,
                "status": "error",
                "error": str(e),
            }
            results["errors"].append({"provider": provider, "error": str(e)})
        
        finally:
            await broadcast_update({
                "type": "scrape_progress",
                "data": {
                    "current_provider": provider,
                    "completed_providers": index,
                    "total_providers": results["total_providers"],
                    "total_models": results["total_models"],
                    "provider_result": results["providers"].get(provider, {}),
                },
            })
            await scraper.close()
    
    # Rank all models
    if all_models:
        all_models = ranking_engine.rank_models(all_models)
        await _store_models(all_models)
    
    results["completed_at"] = utc_now().isoformat()
    
    # Broadcast update via WebSocket
    await broadcast_update({
        "type": "scrape_complete",
        "data": results,
    })
    
    logger.info(f"Scraping complete: {results['total_models']} models from {len(results['providers'])} providers")
    return results


async def run_single_scraper(provider_name: str) -> dict:
    """Run a single provider scraper."""
    scraper = get_scraper_by_name(provider_name)
    if not scraper:
        return {"error": f"Unknown provider: {provider_name}"}
    
    try:
        models = await scraper.scrape()
        
        if models:
            models = ranking_engine.rank_models(models)
            await _store_models(models)
        
        await broadcast_update({
            "type": "scrape_complete",
            "data": {"provider": provider_name, "models_found": len(models)},
        })
        
        return {
            "provider": provider_name,
            "models_found": len(models),
            "status": "success",
        }
    except Exception as e:
        logger.error(f"Scraper {provider_name} failed: {e}")
        return {"provider": provider_name, "error": str(e), "status": "error"}
    finally:
        await scraper.close()


async def _store_models(models: List[ModelData]):
    """Store scraped models in database."""
    async with db_module.async_session() as session:
        from sqlalchemy import select, delete, update
        
        # Collect active model keys from this scrape
        active_keys = {(m.provider, m.model_id) for m in models}
        
        for model_data in models:
            # Check if model exists
            result = await session.execute(
                select(db_module.Model).where(
                    db_module.Model.provider == model_data.provider,
                    db_module.Model.model_id == model_data.model_id,
                )
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                # Update existing
                existing.display_name = model_data.display_name
                existing.endpoint = model_data.endpoint
                existing.context_window = model_data.context_window
                existing.max_output_tokens = model_data.max_output_tokens
                existing.rpm = model_data.rpm
                existing.tpm = model_data.tpm
                existing.rpd = model_data.rpd
                existing.tool_calling = model_data.tool_calling
                existing.multimodal = model_data.multimodal
                existing.reasoning = model_data.reasoning
                existing.code_gen = model_data.code_gen
                existing.vision = model_data.vision
                existing.audio = model_data.audio
                existing.json_mode = model_data.json_mode
                existing.free_tier_status = model_data.free_tier_status
                existing.free_tier_conditions = model_data.free_tier_conditions
                existing.score = model_data.score
                existing.score_context = model_data.score_context
                existing.score_rate_limit = model_data.score_rate_limit
                existing.score_agentic = model_data.score_agentic
                existing.score_coding = model_data.score_coding
                existing.last_updated = utc_now()
                existing.is_active = True
                existing.model_url = model_data.model_url
                existing.raw_data = json.dumps(model_data.raw_data) if model_data.raw_data else None
            else:
                # Create new
                new_model = db_module.Model(
                    provider=model_data.provider,
                    model_id=model_data.model_id,
                    display_name=model_data.display_name,
                    endpoint=model_data.endpoint,
                    context_window=model_data.context_window,
                    max_output_tokens=model_data.max_output_tokens,
                    rpm=model_data.rpm,
                    tpm=model_data.tpm,
                    rpd=model_data.rpd,
                    tool_calling=model_data.tool_calling,
                    multimodal=model_data.multimodal,
                    reasoning=model_data.reasoning,
                    code_gen=model_data.code_gen,
                    vision=model_data.vision,
                    audio=model_data.audio,
                    json_mode=model_data.json_mode,
                    free_tier_status=model_data.free_tier_status,
                    free_tier_conditions=model_data.free_tier_conditions,
                    score=model_data.score,
                    score_context=model_data.score_context,
                    score_rate_limit=model_data.score_rate_limit,
                    score_agentic=model_data.score_agentic,
                    score_coding=model_data.score_coding,
                    is_active=True,
                    model_url=model_data.model_url,
                    raw_data=json.dumps(model_data.raw_data) if model_data.raw_data else None,
                )
                session.add(new_model)
        
        # Mark models from scraped providers as inactive if not in this scrape.
        scraped_providers = {m.provider for m in models}
        if scraped_providers:
            from sqlalchemy import and_
            for provider in scraped_providers:
                provider_model_ids = [mid for (prov, mid) in active_keys if prov == provider]
                if provider_model_ids:
                    await session.execute(
                        db_module.Model.__table__.update().where(
                            and_(
                                db_module.Model.provider == provider,
                                db_module.Model.model_id.notin_(provider_model_ids),
                            )
                        ).values(is_active=False)
                    )
        # Remove old active providers that are no longer backed by a live scraper.
        active_provider_names = {scraper.PROVIDER_NAME for scraper in ALL_SCRAPERS}
        await session.execute(
            update(db_module.Model)
            .where(db_module.Model.provider.notin_(active_provider_names))
            .values(is_active=False)
        )

        # Delete stale inactive models older than 24h
        from sqlalchemy import and_
        cutoff = utc_now() - timedelta(hours=24)
        await session.execute(
            delete(db_module.Model).where(
                and_(
                    db_module.Model.is_active == False,
                    db_module.Model.last_updated < cutoff,
                )
            )
        )
        
        await session.commit()
    
    logger.info(f"Stored {len(models)} models in database")
