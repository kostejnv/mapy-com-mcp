"""Tests for reports/nearby.py and tools/explore_nearby.py.

All HTTP is mocked with respx; no real network calls are made.
"""

from __future__ import annotations

import math
from typing import Any, get_args

import httpx
import pytest
import respx
from fastmcp import Client, FastMCP
from fastmcp.exceptions import ToolError
from httpx import Request, Response

from mapy_com_mcp.api_key import REJECTED_KEY_MESSAGE
from mapy_com_mcp.reports.nearby import CATEGORIES, Category
from mapy_com_mcp.server import create_app

_GEOCODE_URL = "https://api.mapy.com/v1/geocode"
_LON = 14.4
_LAT = 50.0
_CENTER = {"lon": _LON, "lat": _LAT, "label": "Center"}
_M_PER_DEG_LAT = 111_320


@pytest.fixture
def mcp_with_key(monkeypatch: pytest.MonkeyPatch) -> FastMCP:
    monkeypatch.setenv("MAPY_API_KEY", "fake-test-key")
    return create_app()


def _item(name: str, north_m: float, east_m: float = 0, label: str = "Hrad") -> Any:
    """A geocode item the given meters north/east of the center."""
    d_lat = north_m / _M_PER_DEG_LAT
    d_lon = east_m / _M_PER_DEG_LAT / math.cos(math.radians(_LAT))
    return {
        "name": name,
        "label": label,
        "position": {"lon": _LON + d_lon, "lat": _LAT + d_lat},
        "type": "poi",
        "location": "Praha",
    }


def _by_word(responses: dict[str, list[Any]]) -> Any:
    def handler(request: Request) -> Response:
        return Response(
            200, json={"items": responses.get(request.url.params["query"], [])}
        )

    return handler


async def _call(mcp: FastMCP, **args: Any) -> Any:
    args.setdefault("center", _CENTER)
    async with Client(mcp) as client:
        return await client.call_tool("explore_nearby", args)


def test_every_category_has_search_words_and_vice_versa() -> None:
    assert set(get_args(Category)) == set(CATEGORIES)
    for search in CATEGORIES.values():
        assert search.meaning
        assert search.words


@respx.mock
async def test_places_sorted_nearest_first_with_int_distance_and_label(
    mcp_with_key: FastMCP,
) -> None:
    route = respx.get(_GEOCODE_URL).mock(
        side_effect=_by_word(
            {"restaurace": [_item("Far", 900, label="Restaurace"), _item("Near", 100)]}
        )
    )
    result = await _call(mcp_with_key, categories=["restaurants"], language="cs")
    data = result.structured_content
    assert data["radius_m"] == 2000
    [category] = data["categories"]
    assert category["category"] == "restaurants"
    assert [p["name"] for p in category["places"]] == ["Near", "Far"]
    assert category["places"][0]["distance_m"] == pytest.approx(100, abs=2)
    assert isinstance(category["places"][0]["distance_m"], int)
    assert category["places"][1]["type"] == "Restaurace"
    assert category["may_have_more"] is False
    assert route.call_count == 1
    assert route.calls.last.request.url.params["lang"] == "cs"
    assert route.calls.last.request.url.params["limit"] == "15"


@respx.mock
async def test_places_in_box_corner_outside_circle_are_dropped(
    mcp_with_key: FastMCP,
) -> None:
    # 1000 m north + 1000 m east is inside the 1000 m box but ~1414 m away.
    respx.get(_GEOCODE_URL).mock(
        side_effect=_by_word(
            {"restaurace": [_item("Corner", 1000, 1000), _item("Inside", 500)]}
        )
    )
    result = await _call(mcp_with_key, categories=["restaurants"], radius_m=1000)
    names = [p["name"] for p in result.structured_content["categories"][0]["places"]]
    assert names == ["Inside"]


@respx.mock
async def test_request_box_covers_the_radius(mcp_with_key: FastMCP) -> None:
    route = respx.get(_GEOCODE_URL).mock(side_effect=_by_word({}))
    await _call(mcp_with_key, categories=["pubs"], radius_m=1000)
    locality = route.calls.last.request.url.params["locality"]
    min_lon, min_lat, max_lon, max_lat = map(
        float, locality.removeprefix("BOX(").removesuffix(")").split(",")
    )
    assert (min_lat + max_lat) / 2 == pytest.approx(50.0, abs=1e-5)
    assert max_lat - min_lat == pytest.approx(2000 / _M_PER_DEG_LAT, abs=1e-5)
    assert (max_lon - min_lon) > (max_lat - min_lat)  # wider in degrees at 50N


@respx.mock
async def test_one_search_per_word_and_dedupe_within_category(
    mcp_with_key: FastMCP,
) -> None:
    same = _item("Dup", 200)
    route = respx.get(_GEOCODE_URL).mock(
        side_effect=_by_word(
            {
                "přírodní zajímavost": [same],
                "skála": [same],
                "vodopád": [_item("Fall", 300)],
            }
        )
    )
    result = await _call(mcp_with_key, categories=["nature"])
    assert route.call_count == 3
    names = [p["name"] for p in result.structured_content["categories"][0]["places"]]
    assert names == ["Dup", "Fall"]


@respx.mock
async def test_same_place_is_kept_in_each_category(mcp_with_key: FastMCP) -> None:
    same = _item("Both", 200)
    respx.get(_GEOCODE_URL).mock(
        side_effect=_by_word({"kavárna": [same], "pivnice": [same]})
    )
    result = await _call(mcp_with_key, categories=["cafes", "pubs"])
    categories = result.structured_content["categories"]
    assert [c["category"] for c in categories] == ["cafes", "pubs"]
    assert all(len(c["places"]) == 1 for c in categories)


@respx.mock
async def test_may_have_more_only_when_a_word_returns_a_full_batch(
    mcp_with_key: FastMCP,
) -> None:
    full = [_item(f"Place {i}", 10 + i) for i in range(15)]
    respx.get(_GEOCODE_URL).mock(
        side_effect=_by_word({"hotel": full, "kemp": full[:14]})
    )
    result = await _call(mcp_with_key, categories=["hotels", "campsites"])
    flags = {
        c["category"]: c["may_have_more"]
        for c in result.structured_content["categories"]
    }
    assert flags == {"hotels": True, "campsites": False}


@respx.mock
async def test_may_have_more_counts_batch_before_circle_filter(
    mcp_with_key: FastMCP,
) -> None:
    far = [_item(f"Far {i}", 1900) for i in range(15)]
    respx.get(_GEOCODE_URL).mock(side_effect=_by_word({"kemp": far}))
    result = await _call(mcp_with_key, categories=["campsites"], radius_m=1000)
    [category] = result.structured_content["categories"]
    assert category["places"] == []
    assert category["may_have_more"] is True


@respx.mock
async def test_empty_category_has_no_places(mcp_with_key: FastMCP) -> None:
    respx.get(_GEOCODE_URL).mock(side_effect=_by_word({}))
    result = await _call(mcp_with_key, categories=["atms"])
    assert result.structured_content["categories"] == [
        {"category": "atms", "places": [], "may_have_more": False}
    ]


@respx.mock
async def test_duplicate_categories_collapse_to_one_entry(
    mcp_with_key: FastMCP,
) -> None:
    route = respx.get(_GEOCODE_URL).mock(side_effect=_by_word({}))
    result = await _call(mcp_with_key, categories=["atms", "atms"])
    assert len(result.structured_content["categories"]) == 1
    assert route.call_count == 1


@pytest.mark.parametrize(
    "args",
    [
        {"categories": []},
        {"categories": ["atms", "pubs", "cafes", "hotels"]},
        {"categories": ["zoo"]},
        {"categories": ["atms"], "radius_m": 99},
        {"categories": ["atms"], "radius_m": 10001},
    ],
)
@respx.mock
async def test_invalid_arguments_rejected_without_http(
    mcp_with_key: FastMCP, args: dict[str, Any]
) -> None:
    route = respx.route().mock(return_value=Response(200, json={"items": []}))
    with pytest.raises(ToolError):
        await _call(mcp_with_key, **args)
    assert not route.called


@respx.mock
@pytest.mark.parametrize("radius", [100, 10000])
async def test_radius_bounds_are_accepted(mcp_with_key: FastMCP, radius: int) -> None:
    respx.get(_GEOCODE_URL).mock(side_effect=_by_word({}))
    result = await _call(mcp_with_key, categories=["atms"], radius_m=radius)
    assert result.structured_content["radius_m"] == radius


@respx.mock
@pytest.mark.parametrize("status", [422, 500])
async def test_api_error_becomes_tool_error(mcp_with_key: FastMCP, status: int) -> None:
    respx.get(_GEOCODE_URL).mock(return_value=Response(status, text="boom"))
    with pytest.raises(ToolError, match="Nearby search failed"):
        await _call(mcp_with_key, categories=["atms"])


@respx.mock
async def test_timeout_becomes_tool_error(mcp_with_key: FastMCP) -> None:
    respx.get(_GEOCODE_URL).mock(side_effect=httpx.ReadTimeout("slow"))
    with pytest.raises(ToolError, match="Nearby search failed"):
        await _call(mcp_with_key, categories=["atms"])


@respx.mock
@pytest.mark.parametrize("status", [401, 403])
async def test_rejected_key_gives_rejected_message(
    mcp_with_key: FastMCP, status: int
) -> None:
    respx.get(_GEOCODE_URL).mock(return_value=Response(status))
    with pytest.raises(ToolError) as exc_info:
        await _call(mcp_with_key, categories=["atms"])
    assert str(exc_info.value) == REJECTED_KEY_MESSAGE


async def test_tool_is_read_only_and_open_world(mcp_with_key: FastMCP) -> None:
    async with Client(mcp_with_key) as client:
        tools = {t.name: t for t in await client.list_tools()}
    annotations = tools["explore_nearby"].annotations
    assert annotations is not None
    assert annotations.read_only_hint is True
    assert annotations.destructive_hint is False
    assert annotations.open_world_hint is True
