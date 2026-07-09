import asyncio

import pytest


@pytest.mark.asyncio
async def test_create_job_requires_auth(client):
    response = await client.post("/jobs", json={"text": "hello"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_and_check_job(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}

    create_resp = await client.post(
        "/jobs", json={"text": "hello world hello"}, headers=headers
    )
    assert create_resp.status_code == 201
    job_id = create_resp.json()["job_id"]

    status_resp = await client.get(f"/jobs/{job_id}", headers=headers)
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] in ("pending", "processing", "completed")


@pytest.mark.asyncio
async def test_job_not_found(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = await client.get("/jobs/nonexistent-id", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_job_completes_eventually(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    create_resp = await client.post(
        "/jobs", json={"text": "test test unique words"}, headers=headers
    )
    job_id = create_resp.json()["job_id"]

    for _ in range(10):
        resp = await client.get(f"/jobs/{job_id}", headers=headers)
        if resp.json()["status"] == "completed":
            result = resp.json()["result"]
            assert result["word_count"] == 4
            assert result["unique_words"] == 3
            return
        await asyncio.sleep(0.5)

    pytest.fail("Job did not complete in time")
