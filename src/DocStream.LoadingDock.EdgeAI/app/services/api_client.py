import httpx

from app.config import settings


class ApiUnavailableError(Exception):
    pass


class ApiClient:
    def __init__(self) -> None:
        self._base_url = settings.api_base_url.rstrip("/")
        self._timeout = settings.api_timeout_seconds

    async def check_health(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.get(f"{self._base_url}/health")
                return response.status_code == 200
        except httpx.HTTPError:
            return False

    async def create_expected_load(self, payload: dict) -> dict:
        return await self._post("/api/expected-loads", payload)

    async def create_scanned_load(self, payload: dict) -> dict:
        return await self._post("/api/scanned-loads", payload)

    async def _post(self, path: str, payload: dict) -> dict:
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}{path}",
                    json=payload,
                    headers={"Content-Type": "application/json"},
                )
                response.raise_for_status()
                if response.content:
                    return response.json()
                return {}
        except httpx.HTTPError as exc:
            raise ApiUnavailableError(str(exc)) from exc


api_client = ApiClient()
