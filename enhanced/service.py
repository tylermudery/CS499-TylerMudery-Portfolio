"""
Application rules for the Grazioso Salvare Rescue Dashboard.

Responsibilities:
- Validate rescue-profile selections.
- Build approved MongoDB rescue queries.
- Coordinate paginated records, totals, and breed aggregation.
- Prepare JSON-compatible dashboard records.
- Validate recorded location coordinates.
- Coordinate nearest-animal searching.

This module does not create Dash components or open database connections.
"""

import json
import math
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Tuple

import pandas as pd

from repository import validate_table_options


FILTER_LABELS = {
    "reset": "Reset / All Animals",
    "water": "Water Rescue",
    "mountain": "Mountain or Wilderness Rescue",
    "disaster": "Disaster or Individual Tracking",
}


# These criteria preserve the original CS 340 dashboard behavior.
RESCUE_PROFILES = {
    "water": {
        "breeds": [
            "Labrador Retriever Mix",
            "Chesapeake Bay Retriever",
            "Newfoundland",
        ],
        "sex": "Intact Female",
        "minimum_age": 26,
        "maximum_age": 156,
    },
    "mountain": {
        "breeds": [
            "German Shepherd",
            "Alaskan Malamute",
            "Old English Sheepdog",
            "Siberian Husky",
            "Rottweiler",
        ],
        "sex": "Intact Male",
        "minimum_age": 26,
        "maximum_age": 156,
    },
    "disaster": {
        "breeds": [
            "Doberman Pinscher",
            "German Shepherd",
            "Golden Retriever",
            "Bloodhound",
            "Rottweiler",
        ],
        "sex": "Intact Male",
        "minimum_age": 20,
        "maximum_age": 300,
    },
}


PREFERRED_COLUMNS = (
    "animal_id",
    "name",
    "animal_type",
    "breed",
    "sex_upon_outcome",
    "age_upon_outcome_in_weeks",
    "outcome_type",
    "location_lat",
    "location_long",
)


class InvalidRescueProfileError(ValueError):
    """Raised when an unsupported rescue profile is selected."""


@dataclass
class DashboardData:
    """Prepared records for full-profile or nearest-search views."""

    records: List[Dict[str, Any]]
    columns: List[str]
    label: str

    @property
    def count(self) -> int:
        """Return the number of returned records."""

        return len(self.records)


@dataclass
class DashboardPage:
    """
    Prepared page and full-profile summary.

    count is the number of records on this page.
    total_count covers all records matching the rescue profile.
    breed_counts also covers the full matching dataset.
    """

    records: List[Dict[str, Any]]
    columns: List[str]
    label: str
    total_count: int
    page_current: int
    page_size: int
    page_count: int
    breed_counts: List[Dict[str, Any]]

    @property
    def count(self) -> int:
        """Return the number of records on this page."""

        return len(self.records)


def build_query(filter_type: str) -> Dict[str, Any]:
    """
    Build a MongoDB query using only approved rescue-profile rules.

    Dashboard input selects a profile name. It does not provide a raw
    MongoDB query.
    """

    if (
        not isinstance(filter_type, str)
        or filter_type not in FILTER_LABELS
    ):
        raise InvalidRescueProfileError(
            "Please select a supported rescue profile."
        )

    if filter_type == "reset":
        return {}

    profile = RESCUE_PROFILES[filter_type]

    return {
        "animal_type": "Dog",
        "breed": {
            "$in": list(profile["breeds"]),
        },
        "sex_upon_outcome": profile["sex"],
        "age_upon_outcome_in_weeks": {
            "$gte": profile["minimum_age"],
            "$lte": profile["maximum_age"],
        },
    }


def prepare_dataframe(
    records: List[Dict[str, Any]],
) -> pd.DataFrame:
    """
    Remove MongoDB identifiers and place useful columns first.

    Other dataset fields are retained after the preferred columns.
    The original input records are not modified.
    """

    frame = pd.DataFrame.from_records(records)

    frame.drop(
        columns=["_id"],
        errors="ignore",
        inplace=True,
    )

    first_columns = [
        column
        for column in PREFERRED_COLUMNS
        if column in frame.columns
    ]

    remaining_columns = [
        column
        for column in frame.columns
        if column not in first_columns
    ]

    return frame[first_columns + remaining_columns]


def dataframe_records(
    frame: pd.DataFrame,
) -> List[Dict[str, Any]]:
    """
    Convert a DataFrame into JSON-compatible dashboard records.

    Missing values become None, and dates use ISO formatting.
    """

    return json.loads(
        frame.to_json(
            orient="records",
            date_format="iso",
        )
    )


def get_coordinates(
    animal: Mapping[str, Any],
) -> Optional[Tuple[float, float]]:
    """
    Return valid recorded coordinates, or None when invalid.

    These are recorded outcome coordinates, not confirmation of an
    animal's current location.
    """

    raw_latitude = animal.get("location_lat")
    raw_longitude = animal.get("location_long")

    if (
        isinstance(raw_latitude, bool)
        or isinstance(raw_longitude, bool)
    ):
        return None

    try:
        latitude = float(raw_latitude)
        longitude = float(raw_longitude)
    except (TypeError, ValueError, OverflowError):
        return None

    if (
        not math.isfinite(latitude)
        or not math.isfinite(longitude)
        or not -90 <= latitude <= 90
        or not -180 <= longitude <= 180
    ):
        return None

    return latitude, longitude


class RescueService:
    """Coordinate rescue rules, database requests, and record preparation."""

    def __init__(self, repository: Any) -> None:
        """Accept an injected repository for independent testing."""

        self._repository = repository

    def load_profile(self, filter_type: str) -> DashboardData:
        """
        Retrieve all profile records for existing callers.

        Retained for compatibility. The paginated dashboard will use
        load_page instead.
        """

        query = build_query(filter_type)
        documents = self._repository.read(query)

        frame = prepare_dataframe(documents)

        return DashboardData(
            records=dataframe_records(frame),
            columns=frame.columns.tolist(),
            label=FILTER_LABELS[filter_type],
        )

    def load_page(
        self,
        filter_type: str,
        page_current: int,
        page_size: int,
        sort_by: Any = None,
    ) -> DashboardPage:
        """
        Retrieve a page plus full-profile totals and breed counts.

        Validate every table setting before any database operation.
        Queries are built only from approved rescue-profile rules.

        Requests beyond the last page are moved to the last available
        page. Empty datasets use page_current=0 and page_count=0.

        Count, page, and aggregation are separate database operations,
        not an atomic snapshot. Concurrent changes to the collection
        can cause temporary differences between their results.

        Database errors propagate to the presentation layer. A failure
        does not return a partially assembled dashboard response.
        """

        query = build_query(filter_type)

        validate_table_options(
            page_current,
            page_size,
            sort_by,
        )

        total_count = self._repository.count_matching(query)

        page_count = (
            total_count + page_size - 1
        ) // page_size

        effective_page = min(
            page_current,
            max(page_count - 1, 0),
        )

        documents = self._repository.read_page(
            query,
            effective_page,
            page_size,
            sort_by,
        )

        breed_counts = self._repository.breed_counts(query)

        frame = prepare_dataframe(documents)

        return DashboardPage(
            records=dataframe_records(frame),
            columns=frame.columns.tolist(),
            label=FILTER_LABELS[filter_type],
            total_count=total_count,
            page_current=effective_page,
            page_size=page_size,
            page_count=page_count,
            breed_counts=breed_counts,
        )

    def search_nearest(
        self,
        filter_type: str,
        latitude: Any,
        longitude: Any,
        radius_km: Any,
        limit: Any,
    ) -> DashboardData:
        """
        Search all matching candidates using the bounded heap.

        Validate the profile and search settings before retrieving
        candidates. Preserve _id during ranking, then remove it from
        display data.

        This path is independent of table pagination.
        Partial results are not returned when retrieval fails.
        """

        # nearest imports get_coordinates from this module.
        # Import here to avoid a circular import during startup.
        from nearest import nearest_with_heap, validate_search

        query = build_query(filter_type)
        settings = validate_search(
            latitude,
            longitude,
            radius_km,
            limit,
        )

        candidates = self._repository.iter_candidates(query)

        try:
            selected = nearest_with_heap(
                candidates,
                settings,
            )
        finally:
            close_candidates = getattr(
                candidates,
                "close",
                None,
            )

            if callable(close_candidates):
                close_candidates()

        documents = []

        for result in selected:
            document = dict(result.record)
            document["distance_km"] = result.distance_km
            documents.append(document)

        frame = prepare_dataframe(documents)

        if "distance_km" in frame.columns:
            ordered_columns = ["distance_km"] + [
                column
                for column in frame.columns
                if column != "distance_km"
            ]
            frame = frame[ordered_columns]

        return DashboardData(
            records=dataframe_records(frame),
            columns=frame.columns.tolist(),
            label=(
                f"{FILTER_LABELS[filter_type]} — "
                f"Nearest recorded locations within "
                f"{settings.radius_km:g} km"
            ),
        )