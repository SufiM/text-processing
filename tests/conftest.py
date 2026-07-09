import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac


@pytest.fixture
async def auth_token(client: AsyncClient) -> str:
    response = await client.post(
        "/auth/login", json={"username": "test", "password": "test"}
    )
    return response.json()["access_token"]
