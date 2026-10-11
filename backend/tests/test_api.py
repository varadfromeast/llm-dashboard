"""Tests for FastAPI endpoints."""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.models.database import init_db


@pytest.fixture
async def client():
    await init_db()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_health_check(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_get_models_empty(client):
    resp = await client.get("/api/models")
    assert resp.status_code == 200
    data = resp.json()
    assert "models" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_providers(client):
    resp = await client.get("/api/providers")
    assert resp.status_code == 200
    data = resp.json()
    assert "providers" in data


@pytest.mark.asyncio
async def test_get_stats(client):
    resp = await client.get("/api/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_models" in data
    assert "total_providers" in data


@pytest.mark.asyncio
async def test_export_json(client):
    resp = await client.get("/api/export/json")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/json")


@pytest.mark.asyncio
async def test_export_csv(client):
    resp = await client.get("/api/export/csv")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]


@pytest.mark.asyncio
async def test_scrape_history(client):
    resp = await client.get("/api/scrape-history")
    assert resp.status_code == 200
    data = resp.json()
    assert "runs" in data


@pytest.mark.asyncio
async def test_model_not_found(client):
    resp = await client.get("/api/models/999999")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_models_filter_by_provider(client):
    resp = await client.get("/api/models?provider=Groq")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_models_filter_tool_calling(client):
    resp = await client.get("/api/models?tool_calling=true")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_models_sorting(client):
    resp = await client.get("/api/models?sort_by=context_window&sort_order=asc")
    assert resp.status_code == 200
