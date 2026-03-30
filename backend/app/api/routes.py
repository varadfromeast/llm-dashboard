"""REST API routes."""
import logging
import csv
import io
from typing import Optional, List
from fastapi import APIRouter, Query, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse

from app.models import database as db_module
from app.services.scraper_service import run_all_scrapers, run_single_scraper
from app.services.ranking import RankingEngine
from app.scrapers.registry import ALL_SCRAPERS
from app.utils import utc_now

logger = logging.getLogger(__name__)

router = APIRouter()
ranking_engine = RankingEngine()


@router.get("/models")
async def get_models(
    provider: Optional[str] = Query(None, description="Filter by provider"),
    tool_calling: Optional[bool] = Query(None, description="Filter by tool calling"),
    multimodal: Optional[bool] = Query(None, description="Filter by multimodal"),
    reasoning: Optional[bool] = Query(None, description="Filter by reasoning"),
    code_gen: Optional[bool] = Query(None, description="Filter by code gen"),
    vision: Optional[bool] = Query(None, description="Filter by vision"),
    min_context: Optional[int] = Query(None, description="Minimum context window"),
    min_rpm: Optional[int] = Query(None, description="Minimum RPM"),
    min_score: Optional[float] = Query(None, description="Minimum score"),
    sort_by: str = Query("score", description="Sort field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """Get all models with filtering and sorting."""
    async with db_module.async_session() as session:
        from sqlalchemy import select, desc, asc, func
        
        query = select(db_module.Model).where(db_module.Model.is_active == True)
        
        # Apply filters
        if provider:
            query = query.where(db_module.Model.provider == provider)
        if tool_calling is not None:
            query = query.where(db_module.Model.tool_calling == tool_calling)
        if multimodal is not None:
            query = query.where(db_module.Model.multimodal == multimodal)
        if reasoning is not None:
            query = query.where(db_module.Model.reasoning == reasoning)
        if code_gen is not None:
            query = query.where(db_module.Model.code_gen == code_gen)
        if vision is not None:
            query = query.where(db_module.Model.vision == vision)
        if min_context is not None:
            query = query.where(db_module.Model.context_window >= min_context)
        if min_rpm is not None:
            query = query.where(db_module.Model.rpm >= min_rpm)
        if min_score is not None:
            query = query.where(db_module.Model.score >= min_score)
        
        # Sorting (whitelist allowed fields)
        ALLOWED_SORT_FIELDS = {"score", "context_window", "rpm", "tpm", "rpd", "display_name", "provider", "last_updated"}
        if sort_by not in ALLOWED_SORT_FIELDS:
            sort_by = "score"
        sort_column = getattr(db_module.Model, sort_by)
        if sort_order == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
        
        # Pagination
        query = query.offset(offset).limit(limit)
        
        result = await session.execute(query)
        models = result.scalars().all()

        # Get total count (without pagination) for proper pagination metadata
        count_query = select(func.count(db_module.Model.id)).where(db_module.Model.is_active == True)
        # Re-apply same filters for accurate count
        if provider:
            count_query = count_query.where(db_module.Model.provider == provider)
        if tool_calling is not None:
            count_query = count_query.where(db_module.Model.tool_calling == tool_calling)
        if multimodal is not None:
            count_query = count_query.where(db_module.Model.multimodal == multimodal)
        if reasoning is not None:
            count_query = count_query.where(db_module.Model.reasoning == reasoning)
        if code_gen is not None:
            count_query = count_query.where(db_module.Model.code_gen == code_gen)
        if vision is not None:
            count_query = count_query.where(db_module.Model.vision == vision)
        if min_context is not None:
            count_query = count_query.where(db_module.Model.context_window >= min_context)
        if min_rpm is not None:
            count_query = count_query.where(db_module.Model.rpm >= min_rpm)
        if min_score is not None:
            count_query = count_query.where(db_module.Model.score >= min_score)

        count_result = await session.execute(count_query)
        total = count_result.scalar() or 0

        return {
            "models": [_model_to_dict(m) for m in models],
            "total": total,
            "offset": offset,
            "limit": limit,
        }


@router.get("/models/{model_id}")
async def get_model(model_id: int):
    """Get a specific model by ID."""
    async with db_module.async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(db_module.Model).where(db_module.Model.id == model_id)
        )
        model = result.scalar_one_or_none()
        
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        return _model_to_dict(model)


@router.get("/providers")
async def get_providers():
    """Get list of all providers with model counts."""
    async with db_module.async_session() as session:
        from sqlalchemy import select, func
        result = await session.execute(
            select(
                db_module.Model.provider,
                func.count(db_module.Model.id).label("model_count"),
                func.avg(db_module.Model.score).label("avg_score"),
                func.max(db_module.Model.score).label("max_score"),
            )
            .where(db_module.Model.is_active == True)
            .group_by(db_module.Model.provider)
        )
        
        providers = []
        for row in result:
            providers.append({
                "name": row.provider,
                "model_count": row.model_count,
                "avg_score": round(row.avg_score or 0, 2),
                "max_score": round(row.max_score or 0, 2),
            })
        
        providers.sort(key=lambda p: p["avg_score"], reverse=True)
        return {"providers": providers}


@router.get("/stats")
async def get_stats():
    """Get overall statistics."""
    async with db_module.async_session() as session:
        from sqlalchemy import select, func
        
        # Total models
        total_result = await session.execute(
            select(func.count(db_module.Model.id)).where(db_module.Model.is_active == True)
        )
        total_models = total_result.scalar() or 0
        
        # Total providers
        providers_result = await session.execute(
            select(func.count(func.distinct(db_module.Model.provider))).where(db_module.Model.is_active == True)
        )
        total_providers = providers_result.scalar() or 0
        
        # Best model
        best_result = await session.execute(
            select(db_module.Model).where(db_module.Model.is_active == True).order_by(db_module.Model.score.desc()).limit(1)
        )
        best_model = best_result.scalar_one_or_none()
        
        # Models with tool calling
        tool_result = await session.execute(
            select(func.count(db_module.Model.id)).where(
                db_module.Model.is_active == True,
                db_module.Model.tool_calling == True,
            )
        )
        tool_calling_count = tool_result.scalar() or 0
        
        # Models with reasoning
        reasoning_result = await session.execute(
            select(func.count(db_module.Model.id)).where(
                db_module.Model.is_active == True,
                db_module.Model.reasoning == True,
            )
        )
        reasoning_count = reasoning_result.scalar() or 0
        
        # Last scrape
        last_scrape_result = await session.execute(
            select(db_module.ScrapeRun).order_by(db_module.ScrapeRun.completed_at.desc()).limit(1)
        )
        last_scrape = last_scrape_result.scalar_one_or_none()
        
        return {
            "total_models": total_models,
            "total_providers": total_providers,
            "tool_calling_models": tool_calling_count,
            "reasoning_models": reasoning_count,
            "best_model": {
                "name": best_model.display_name,
                "provider": best_model.provider,
                "score": round(best_model.score, 2),
            } if best_model else None,
            "last_scrape": {
                "time": last_scrape.completed_at.isoformat() if last_scrape and last_scrape.completed_at else None,
                "success": last_scrape.success if last_scrape else None,
            } if last_scrape else None,
        }


@router.post("/scrape")
async def trigger_scrape():
    """Trigger a full scrape of all providers."""
    results = await run_all_scrapers()
    return results


@router.post("/scrape/{provider}")
async def trigger_provider_scrape(provider: str):
    """Trigger scrape for a specific provider."""
    result = await run_single_scraper(provider)
    return result


@router.get("/export/json")
async def export_json():
    """Export all models as JSON."""
    async with db_module.async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(db_module.Model).where(db_module.Model.is_active == True).order_by(db_module.Model.score.desc())
        )
        models = result.scalars().all()
        
        data = {
            "exported_at": utc_now().isoformat(),
            "total_models": len(models),
            "models": [_model_to_dict(m) for m in models],
        }
        
        return JSONResponse(content=data)


@router.get("/export/csv")
async def export_csv():
    """Export all models as CSV."""
    async with db_module.async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(db_module.Model).where(db_module.Model.is_active == True).order_by(db_module.Model.score.desc())
        )
        models = result.scalars().all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            "Rank", "Provider", "Model Name", "Model ID", "Context Window",
            "RPM", "TPM", "RPD", "Tool Calling", "Multimodal", "Reasoning",
            "Code Gen", "Vision", "Audio", "JSON Mode", "Free Tier Status",
            "Score", "Score Context", "Score Rate Limit", "Score Agentic",
            "Score Coding", "Conditions",
        ])
        
        for i, m in enumerate(models, 1):
            writer.writerow([
                i, m.provider, m.display_name, m.model_id, m.context_window,
                m.rpm, m.tpm, m.rpd, m.tool_calling, m.multimodal, m.reasoning,
                m.code_gen, m.vision, m.audio, m.json_mode, m.free_tier_status.value if m.free_tier_status else "",
                round(m.score, 2), round(m.score_context, 2), round(m.score_rate_limit, 2),
                round(m.score_agentic, 2), round(m.score_coding, 2),
                m.free_tier_conditions or "",
            ])
        
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=free-llm-leaderboard.csv"},
        )


@router.get("/scrape-history")
async def get_scrape_history(limit: int = Query(20, ge=1, le=100)):
    """Get scrape run history."""
    async with db_module.async_session() as session:
        from sqlalchemy import select, desc
        result = await session.execute(
            select(db_module.ScrapeRun).order_by(desc(db_module.ScrapeRun.started_at)).limit(limit)
        )
        runs = result.scalars().all()
        
        return {
            "runs": [
                {
                    "id": r.id,
                    "provider": r.provider,
                    "started_at": r.started_at.isoformat() if r.started_at else None,
                    "completed_at": r.completed_at.isoformat() if r.completed_at else None,
                    "success": r.success,
                    "models_found": r.models_found,
                    "error_message": r.error_message,
                }
                for r in runs
            ]
        }


@router.get("/weights")
async def get_weights():
    """Get current scoring weights."""
    return {
        "weights": {
            "context_window": ranking_engine.weight_context,
            "rate_limit": ranking_engine.weight_rate_limit,
            "agentic": ranking_engine.weight_agentic,
            "coding": ranking_engine.weight_coding,
        },
        "descriptions": {
            "context_window": "Context window size (log scale)",
            "rate_limit": "Rate limits: RPM + TPM + RPD",
            "agentic": "Agent capabilities: tool calling, JSON, reasoning",
            "coding": "Coding capabilities: code gen, tools, context",
        }
    }


@router.get("/rank")
async def rank_with_weights(
    context_window: float = Query(0.25, ge=0.0, le=1.0),
    rate_limit: float = Query(0.30, ge=0.0, le=1.0),
    agentic: float = Query(0.25, ge=0.0, le=1.0),
    coding: float = Query(0.20, ge=0.0, le=1.0),
):
    """Re-rank all models with custom weights. Returns re-scored models."""
    total = context_window + rate_limit + agentic + coding
    if total == 0:
        return {"error": "Weights cannot all be zero"}

    # Normalize weights to sum to 1.0
    w_ctx = context_window / total
    w_rate = rate_limit / total
    w_agent = agentic / total
    w_code = coding / total

    async with db_module.async_session() as session:
        from sqlalchemy import select, func
        result = await session.execute(
            select(db_module.Model).where(db_module.Model.is_active == True)
        )
        models = result.scalars().all()

        # Re-score each model with custom weights
        rescored = []
        for m in models:
            score = (
                m.score_context * w_ctx +
                m.score_rate_limit * w_rate +
                m.score_agentic * w_agent +
                m.score_coding * w_code
            )
            model_dict = _model_to_dict(m)
            model_dict["score"] = round(score, 2)
            model_dict["weights_used"] = {
                "context_window": round(w_ctx, 4),
                "rate_limit": round(w_rate, 4),
                "agentic": round(w_agent, 4),
                "coding": round(w_code, 4),
            }
            rescored.append(model_dict)

        # Sort by new score
        rescored.sort(key=lambda x: x["score"], reverse=True)

        # Add rank
        for i, m in enumerate(rescored, 1):
            m["rank"] = i

        return {
            "models": rescored,
            "total": len(rescored),
            "weights": {
                "context_window": round(w_ctx, 4),
                "rate_limit": round(w_rate, 4),
                "agentic": round(w_agent, 4),
                "coding": round(w_code, 4),
            }
        }


def _model_to_dict(m: db_module.Model) -> dict:
    """Convert Model to dictionary."""
    return {
        "id": m.id,
        "provider": m.provider,
        "model_id": m.model_id,
        "display_name": m.display_name,
        "endpoint": m.endpoint,
        "model_url": m.model_url,
        "context_window": m.context_window,
        "max_output_tokens": m.max_output_tokens,
        "rpm": m.rpm,
        "tpm": m.tpm,
        "rpd": m.rpd,
        "tool_calling": m.tool_calling,
        "multimodal": m.multimodal,
        "reasoning": m.reasoning,
        "code_gen": m.code_gen,
        "vision": m.vision,
        "audio": m.audio,
        "json_mode": m.json_mode,
        "free_tier_status": m.free_tier_status.value if m.free_tier_status else None,
        "free_tier_conditions": m.free_tier_conditions,
        "score": round(m.score, 2),
        "score_context": round(m.score_context, 2),
        "score_rate_limit": round(m.score_rate_limit, 2),
        "score_agentic": round(m.score_agentic, 2),
        "score_coding": round(m.score_coding, 2),
        "score_color": ranking_engine.get_score_color(m.score),
        "rpm_color": ranking_engine.get_rate_limit_color(m.rpm),
        "context_color": ranking_engine.get_context_color(m.context_window),
        "last_updated": m.last_updated.isoformat() if m.last_updated else None,
    }
