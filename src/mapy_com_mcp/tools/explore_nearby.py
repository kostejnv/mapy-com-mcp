"""MCP tool: explore_nearby."""

from __future__ import annotations

from typing import Annotated

import httpx
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

from ..links.urls import Language, Point
from ..mapy_api.client import MapyAPIError, MapyClient
from ..reports.nearby import CATEGORIES, Category, NearbyResult, explore

_CATEGORY_MEANINGS = "; ".join(
    f"'{name}': {search.meaning}" for name, search in CATEGORIES.items()
)


def register(mcp: FastMCP, *, client: MapyClient, **_: object) -> None:
    async def explore_nearby(
        center: Annotated[
            Point,
            Field(
                description=(
                    "The point to explore around: WGS84 lon/lat and a short "
                    "label, usually a match from find_places."
                ),
            ),
        ],
        categories: Annotated[
            list[Category],
            Field(
                description=(
                    f"1 to 3 kinds of places to look for. {_CATEGORY_MEANINGS}."
                ),
                min_length=1,
                max_length=3,
            ),
        ],
        radius_m: Annotated[
            int,
            Field(
                description="Search radius around the center in meters.",
                ge=100,
                le=10000,
            ),
        ] = 2000,
        language: Annotated[
            Language,
            Field(
                description=(
                    "Language for place names and type labels. 'en' "
                    "(default), 'cs' for Czech, 'sk' for Slovak, 'de' for "
                    "German, 'pl' for Polish. Doesn't change which places "
                    "are found."
                ),
            ),
        ] = "en",
    ) -> NearbyResult:
        """Find places of up to 3 categories around a point, nearest first.

        Use this to explore what's around a place: sights, food, a place to
        stay, services, ideas for a trip. Get `center` from find_places
        first. Call again for more than 3 categories. You get the data; to
        show places to the user, pass the ones worth showing to show_places.

        Each category has `may_have_more`. True: its places are a sample —
        mapy.com ranks by relevance, not distance, and returns at most 15
        per search word — so nearer or other places may be missing; a
        smaller radius can help. False: the list is complete for this
        category and radius.
        """
        try:
            return await explore(client, center, categories, radius_m, language)
        except (MapyAPIError, httpx.HTTPError) as exc:
            raise ToolError(f"Nearby search failed: {exc}") from exc

    mcp.tool(
        explore_nearby,
        annotations={
            "title": "Explore places around a point",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": True,
        },
    )
