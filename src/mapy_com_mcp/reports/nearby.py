"""Places of a few categories around a point, nearest first."""

from __future__ import annotations

import asyncio
import itertools
import math
from typing import Literal, NamedTuple

from pydantic import BaseModel, Field

from ..links.urls import Point
from ..mapy_api.client import MapyClient
from ..mapy_api.geocoding import GeocodeMatch
from ..static_map.profile import haversine

Category = Literal[
    "viewpoints",
    "castles",
    "churches",
    "museums",
    "nature",
    "swimming",
    "restaurants",
    "cafes",
    "pubs",
    "hotels",
    "campsites",
    "groceries",
    "pharmacies",
    "atms",
    "info_centers",
]


class CategorySearch(NamedTuple):
    meaning: str
    words: tuple[str, ...]


# Czech words whatever the language: `lang` only translates names and labels,
# the same places are found.
CATEGORIES: dict[Category, CategorySearch] = {
    "viewpoints": CategorySearch(
        "lookout towers and viewpoints", ("rozhledna", "vyhlídka")
    ),
    "castles": CategorySearch("castles and chateaux", ("hrad", "zámek")),
    "churches": CategorySearch("churches and monasteries", ("kostel", "klášter")),
    "museums": CategorySearch("museums and galleries", ("muzeum", "galerie")),
    "nature": CategorySearch(
        "natural sights: notable trees, rocks, waterfalls",
        ("přírodní zajímavost", "skála", "vodopád"),
    ),
    "swimming": CategorySearch("swimming pools and beaches", ("koupaliště", "pláž")),
    "restaurants": CategorySearch("restaurants", ("restaurace",)),
    "cafes": CategorySearch("cafés and patisseries", ("kavárna", "cukrárna")),
    "pubs": CategorySearch("pubs", ("pivnice",)),
    "hotels": CategorySearch("hotels and guesthouses", ("hotel", "penzion")),
    "campsites": CategorySearch("campsites", ("kemp",)),
    "groceries": CategorySearch("grocery stores", ("potraviny",)),
    "pharmacies": CategorySearch("pharmacies", ("lékárna",)),
    "atms": CategorySearch("ATMs", ("bankomat",)),
    "info_centers": CategorySearch(
        "tourist information centres", ("informační centrum",)
    ),
}

_API_LIMIT = 15  # most results the geocoding API returns per call
_METERS_PER_DEGREE_LAT = 111_320


class NearbyPlace(BaseModel):
    name: str = Field(description="Place name as mapy.com has it.")
    type: str = Field(
        description="mapy.com's label for the place (e.g. 'Restaurant', 'Castle')."
    )
    distance_m: int = Field(
        description="Straight-line distance from the center, in meters."
    )
    lon: float = Field(description="WGS84 longitude.")
    lat: float = Field(description="WGS84 latitude.")


class NearbyCategory(BaseModel):
    category: Category = Field(description="The requested category.")
    places: list[NearbyPlace] = Field(description="Nearest first; may be empty.")
    may_have_more: bool = Field(
        description=(
            "True: the places are a sample and more may exist within the "
            "radius. False: complete for this category and radius."
        )
    )


class NearbyResult(BaseModel):
    center: Point = Field(description="Echo of the point searched around.")
    radius_m: int = Field(description="Echo of the search radius, in meters.")
    categories: list[NearbyCategory] = Field(
        description="One entry per requested category, in request order."
    )


async def explore(
    client: MapyClient,
    center: Point,
    categories: list[Category],
    radius_m: int,
    language: str,
) -> NearbyResult:
    """Search every word of each category at once; errors propagate."""
    box = _bounding_box(center, radius_m)
    batches: dict[Category, list[list[GeocodeMatch]]] = {c: [] for c in categories}
    searches: list[tuple[Category, str]] = [
        (c, word) for c in batches for word in CATEGORIES[c].words
    ]
    results = await asyncio.gather(
        *(
            client.search_pois(word, box=box, lang=language, limit=_API_LIMIT)
            for _, word in searches
        )
    )
    for (category, _), matches in zip(searches, results, strict=True):
        batches[category].append(matches)
    return NearbyResult(
        center=center,
        radius_m=radius_m,
        categories=[
            _nearest_first(category, category_batches, center, radius_m)
            for category, category_batches in batches.items()
        ],
    )


def _bounding_box(center: Point, radius_m: int) -> tuple[float, float, float, float]:
    d_lat = radius_m / _METERS_PER_DEGREE_LAT
    d_lon = d_lat / math.cos(math.radians(center.lat))
    return (
        center.lon - d_lon,
        center.lat - d_lat,
        center.lon + d_lon,
        center.lat + d_lat,
    )


def _nearest_first(
    category: Category,
    batches: list[list[GeocodeMatch]],
    center: Point,
    radius_m: int,
) -> NearbyCategory:
    """Places inside the circle, one per name and position, nearest first."""
    places: dict[tuple[str, float, float], NearbyPlace] = {}
    for match in itertools.chain.from_iterable(batches):
        distance = haversine((center.lon, center.lat), (match.lon, match.lat))
        if distance <= radius_m:
            key = (match.name, round(match.lon, 5), round(match.lat, 5))
            places.setdefault(
                key,
                NearbyPlace(
                    name=match.name,
                    type=match.label,
                    distance_m=round(distance),
                    lon=match.lon,
                    lat=match.lat,
                ),
            )
    return NearbyCategory(
        category=category,
        places=sorted(places.values(), key=lambda place: place.distance_m),
        # The API ranks by relevance, not distance, so a full batch can miss
        # nearer places.
        may_have_more=any(len(batch) == _API_LIMIT for batch in batches),
    )
