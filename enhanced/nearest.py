"""
Nearest-animal search algorithms.

Distances use recorded outcome coordinates and a spherical Earth model.
They are not driving distances or verified current animal locations.

The heap method retains at most k results during selection.
The full-sort method provides a reference for correctness and timing.
Neither method opens a database connection.
"""

import heapq
import math
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Mapping, Tuple

from service import get_coordinates


EARTH_RADIUS_KM = 6371.0088
MAX_RADIUS_KM = 20050.0
MAX_RESULTS = 500


class InvalidSearchInputError(ValueError):
    """Raised when search settings are missing or invalid."""


@dataclass(frozen=True)
class SearchSettings:
    """Validated settings shared by both search methods."""

    latitude: float
    longitude: float
    radius_km: float
    limit: int


@dataclass
class NearestResult:
    """An original record and its calculated distance."""

    record: Dict[str, Any]
    distance_km: float
    record_key: str


@dataclass
class _HeapEntry:
    """
    Reverse normal ranking so the worst retained result is at the root.

    MongoDB's unique _id provides the tie-breaker for database records.
    Position prevents comparisons between dictionaries if keys repeat.
    """

    rank: Tuple[float, str, int]
    result: NearestResult = field(compare=False)

    def __lt__(self, other: "_HeapEntry") -> bool:
        return self.rank > other.rank


def _finite_number(value: Any, label: str) -> float:
    """Accept finite numbers or numeric strings, but not booleans."""

    if isinstance(value, bool):
        raise InvalidSearchInputError(
            f"{label} must be a valid number."
        )

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        raise InvalidSearchInputError(
            f"{label} must be a valid number."
        ) from None

    if not math.isfinite(number):
        raise InvalidSearchInputError(
            f"{label} must be a finite number."
        )

    return number


def validate_search(
    latitude: Any,
    longitude: Any,
    radius_km: Any,
    limit: Any,
) -> SearchSettings:
    """Validate search inputs before reading database records."""

    latitude = _finite_number(latitude, "Latitude")
    longitude = _finite_number(longitude, "Longitude")
    radius_km = _finite_number(radius_km, "Search radius")
    numeric_limit = _finite_number(limit, "Result limit")

    if not -90 <= latitude <= 90:
        raise InvalidSearchInputError(
            "Latitude must be between -90 and 90."
        )

    if not -180 <= longitude <= 180:
        raise InvalidSearchInputError(
            "Longitude must be between -180 and 180."
        )

    if not 0 < radius_km <= MAX_RADIUS_KM:
        raise InvalidSearchInputError(
            f"Search radius must be greater than zero "
            f"and no more than {MAX_RADIUS_KM:g} kilometers."
        )

    if (
        not numeric_limit.is_integer()
        or not 1 <= numeric_limit <= MAX_RESULTS
    ):
        raise InvalidSearchInputError(
            f"Result limit must be a whole number "
            f"between 1 and {MAX_RESULTS}."
        )

    return SearchSettings(
        latitude=latitude,
        longitude=longitude,
        radius_km=radius_km,
        limit=int(numeric_limit),
    )


def haversine_km(
    latitude_a: float,
    longitude_a: float,
    latitude_b: float,
    longitude_b: float,
) -> float:
    """
    Calculate great-circle distance between valid coordinates.

    Callers validate coordinates before calling this function.
    Clamping protects against small floating-point rounding errors.
    """

    lat_a = math.radians(latitude_a)
    lat_b = math.radians(latitude_b)
    delta_lat = math.radians(latitude_b - latitude_a)
    delta_long = math.radians(longitude_b - longitude_a)

    haversine_value = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat_a)
        * math.cos(lat_b)
        * math.sin(delta_long / 2) ** 2
    )

    haversine_value = min(1.0, max(0.0, haversine_value))

    central_angle = 2 * math.atan2(
        math.sqrt(haversine_value),
        math.sqrt(1 - haversine_value),
    )

    return EARTH_RADIUS_KM * central_angle


def _candidate_entries(
    records: Iterable[Mapping[str, Any]],
    settings: SearchSettings,
) -> Iterable[_HeapEntry]:
    """
    Yield eligible records without collecting the full candidate set.

    Real MongoDB records should retain _id until selection is complete.
    For test records without _id, animal_id is used when available.
    Input position is the final fallback; repeated or missing IDs
    therefore have stable order only for the same input sequence.
    """

    for position, record in enumerate(records):
        coordinates = get_coordinates(record)

        if coordinates is None:
            continue

        distance = haversine_km(
            settings.latitude,
            settings.longitude,
            coordinates[0],
            coordinates[1],
        )

        if distance > settings.radius_km:
            continue

        identifier = record.get("_id")

        if identifier is None:
            identifier = record.get("animal_id")

        if identifier is None:
            record_key = f"position:{position:020d}"
        else:
            record_key = str(identifier)

        result = NearestResult(
            record=dict(record),
            distance_km=distance,
            record_key=record_key,
        )

        yield _HeapEntry(
            rank=(distance, record_key, position),
            result=result,
        )


def nearest_with_heap(
    records: Iterable[Mapping[str, Any]],
    settings: SearchSettings,
) -> List[NearestResult]:
    """
    Keep at most k results, then return them in nearest-first order.

    Selection examines every candidate and uses a bounded max-heap.
    """

    heap: List[_HeapEntry] = []

    for entry in _candidate_entries(records, settings):
        if len(heap) < settings.limit:
            heapq.heappush(heap, entry)

        elif entry.rank < heap[0].rank:
            heapq.heapreplace(heap, entry)

    ordered = sorted(heap, key=lambda entry: entry.rank)

    return [entry.result for entry in ordered]


def nearest_with_sort(
    records: Iterable[Mapping[str, Any]],
    settings: SearchSettings,
) -> List[NearestResult]:
    """Sort every eligible record and return the first k results."""

    entries = sorted(
        _candidate_entries(records, settings),
        key=lambda entry: entry.rank,
    )

    return [
        entry.result
        for entry in entries[:settings.limit]
    ]