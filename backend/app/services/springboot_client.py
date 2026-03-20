"""
HTTP client for Spring Boot API interactions.

Each method corresponds to a tool in function_registry.py.
To add a new endpoint:
1. Add a method here
2. Add matching tool definition in function_registry.py
3. Register in TOOL_HANDLERS in rag_chain.py
"""

import httpx

from app.config import get_settings


class SpringBootClient:
    def __init__(self):
        settings = get_settings()
        self._base_url = settings.springboot_base_url.rstrip("/")
        self._client = httpx.AsyncClient(timeout=30.0)

    async def get_user_medications(self, user_id: str) -> dict:
        url = f"{self._base_url}/api/users/{user_id}/medications"
        return await self._get(url)

    async def get_user_appointments(self, user_id: str) -> dict:
        url = f"{self._base_url}/api/users/{user_id}/appointments"
        return await self._get(url)

    async def get_user_profile(self, user_id: str) -> dict:
        url = f"{self._base_url}/api/users/{user_id}/profile"
        return await self._get(url)

    async def _get(self, url: str) -> dict:
        try:
            response = await self._client.get(url)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"API returned status {e.response.status_code}"}
        except httpx.ConnectError:
            return {
                "error": "Spring Boot API is not available. The service may not be configured yet."
            }
        except Exception as e:
            return {"error": str(e)}

    async def close(self):
        await self._client.aclose()


_client: SpringBootClient | None = None


def get_springboot_client() -> SpringBootClient:
    global _client
    if _client is None:
        _client = SpringBootClient()
    return _client
