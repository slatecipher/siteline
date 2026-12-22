from uuid import UUID

import httpx2
from siteline import ApiKey, UniFiNetwork

SITE = UUID("88f7af54-98f8-306a-a1c7-c9349722b1f6")
PAGE = {
    "offset": 0,
    "limit": 25,
    "count": 1,
    "totalCount": 1,
    "data": [{"id": str(SITE), "internalReference": "default", "name": "Default"}],
}


def answer(request: httpx2.Request) -> httpx2.Response:
    assert request.headers["X-API-KEY"] == "test-key"
    return httpx2.Response(200, json=PAGE)


def test_default_site() -> None:
    transport = httpx2.MockTransport(answer)
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("test-key"), transport=transport) as api:
        assert api.sites.default().id == SITE
