"""
MongoDB access for the Grazioso Salvare Rescue Dashboard.

Supports:
- Legacy full-profile retrieval.
- Validated server-side pagination and sorting.
- Matching-record counts.
- Breed aggregation across the full matching dataset.
- Streaming candidates for nearest searching.

Queries must come from approved application rules, not raw user input.
Database failures are translated into safe application-level errors.
"""

import logging
from typing import Any, Dict, Iterator, List, Mapping, Optional

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import Settings


logger = logging.getLogger(__name__)

MAX_PAGE_SIZE = 100

# Only these dataset fields may be used for table sorting.
# Internal identifiers are added by the application, not selected by users.
SORTABLE_FIELDS = frozenset(
    {
        "animal_id",
        "name",
        "animal_type",
        "breed",
        "sex_upon_outcome",
        "age_upon_outcome_in_weeks",
        "outcome_type",
        "location_lat",
        "location_long",
        "age_upon_outcome",
        "color",
        "date_of_birth",
    }
)


class DatabaseAccessError(RuntimeError):
    """Raised when a database operation cannot be completed."""


class InvalidTableOptionsError(ValueError):
    """Raised when page or sort settings are unsupported."""


def validate_table_options(
    page_current: int,
    page_size: int,
    sort_by: Any = None,
) -> List[tuple]:
    """
    Validate Dash table settings and build a stable MongoDB sort.

    Page numbers are zero-based.
    Booleans and fractional values are not accepted as integers.
    Empty sorting defaults to animal_id ascending.

    The unique _id field breaks equal-value ties. Stable ordering
    assumes the underlying dataset is not changing between requests.
    """

    if (
        isinstance(page_current, bool)
        or not isinstance(page_current, int)
        or page_current < 0
    ):
        raise InvalidTableOptionsError(
            "The page number must be a nonnegative whole number."
        )

    if (
        isinstance(page_size, bool)
        or not isinstance(page_size, int)
        or not 1 <= page_size <= MAX_PAGE_SIZE
    ):
        raise InvalidTableOptionsError(
            f"The page size must be a whole number "
            f"from 1 to {MAX_PAGE_SIZE}."
        )

    if sort_by is None:
        sort_by = []

    if not isinstance(sort_by, list):
        raise InvalidTableOptionsError(
            "Sort settings must be a list."
        )

    if len(sort_by) > len(SORTABLE_FIELDS):
        raise InvalidTableOptionsError(
            "Too many sort fields were requested."
        )

    mongo_sort = []
    seen_fields = set()

    for option in sort_by:
        if (
            not isinstance(option, Mapping)
            or set(option) != {"column_id", "direction"}
        ):
            raise InvalidTableOptionsError(
                "Each sort setting must specify a field and direction."
            )

        field = option["column_id"]
        direction = option["direction"]

        if (
            not isinstance(field, str)
            or field not in SORTABLE_FIELDS
        ):
            raise InvalidTableOptionsError(
                "Please choose a supported sort field."
            )

        if (
            not isinstance(direction, str)
            or direction not in ("asc", "desc")
        ):
            raise InvalidTableOptionsError(
                "The sort direction must be asc or desc."
            )

        if field in seen_fields:
            raise InvalidTableOptionsError(
                "A sort field must not be repeated."
            )

        seen_fields.add(field)
        mongo_sort.append(
            (field, 1 if direction == "asc" else -1)
        )

    if not mongo_sort:
        mongo_sort = [("animal_id", 1)]

    mongo_sort.append(("_id", 1))

    return mongo_sort


def validate_query(query: Mapping[str, Any]) -> Dict[str, Any]:
    """
    Require a mapping and return a shallow copy.

    This is a type check, not a sanitizer for arbitrary MongoDB queries.
    The service must build queries from approved rescue-profile rules.
    """

    if not isinstance(query, Mapping):
        raise TypeError(
            "The database query must be a mapping."
        )

    return dict(query)


class AnimalRepository:
    """Provides read access to animal records in MongoDB."""

    def __init__(
        self,
        settings: Settings,
        client: Optional[Any] = None,
    ) -> None:
        """Configure access, optionally using an injected test client."""

        self._owns_client = client is None

        try:
            if client is None:
                self._client = MongoClient(
                    host=settings.host,
                    port=settings.port,
                    username=settings.username,
                    password=settings.password,
                    authSource=settings.auth_source,
                    serverSelectionTimeoutMS=settings.timeout_ms,
                    connectTimeoutMS=settings.timeout_ms,
                    socketTimeoutMS=settings.timeout_ms,
                )
            else:
                self._client = client

            self._collection = self._client[
                settings.database
            ][settings.collection]

        except PyMongoError:
            logger.error(
                "Database client initialization failed."
            )
            raise DatabaseAccessError(
                "Database access could not be initialized. "
                "Check the application configuration."
            ) from None

    def check_connection(self) -> None:
        """Check server availability, not collection permissions."""

        try:
            self._client.admin.command("ping")
        except PyMongoError:
            logger.error(
                "Database connection check failed."
            )
            raise DatabaseAccessError(
                "The application could not connect to the database. "
                "Check the database service and configuration."
            ) from None

    def read(
        self,
        query: Mapping[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all matches for existing callers.

        Retained for compatibility during the pagination enhancement.
        The new paginated dashboard will use read_page instead.
        """

        approved_query = validate_query(query)

        try:
            cursor = self._collection.find(approved_query)
            try:
                return list(cursor)
            finally:
                cursor.close()

        except PyMongoError:
            logger.error(
                "Animal record retrieval failed."
            )
            raise DatabaseAccessError(
                "Animal records could not be loaded. "
                "Please try again later."
            ) from None

    def read_page(
        self,
        query: Mapping[str, Any],
        page_current: int,
        page_size: int,
        sort_by: Any = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve only the requested page using a stable sort.

        A page beyond the available records returns an empty list.
        _id is retained internally and removed by record preparation.

        Offset pagination may become slower on later pages because
        MongoDB must advance past skipped results.
        """

        approved_query = validate_query(query)
        mongo_sort = validate_table_options(
            page_current,
            page_size,
            sort_by,
        )
        offset = page_current * page_size

        try:
            cursor = self._collection.find(approved_query)

            try:
                cursor.sort(mongo_sort)
                cursor.skip(offset)
                cursor.limit(page_size)
                return list(cursor)
            finally:
                cursor.close()

        except PyMongoError:
            logger.error(
                "Paginated animal record retrieval failed."
            )
            raise DatabaseAccessError(
                "The requested animal page could not be loaded. "
                "Please try again later."
            ) from None

    def count_matching(
        self,
        query: Mapping[str, Any],
    ) -> int:
        """Count all matching records, independently of table paging."""

        approved_query = validate_query(query)

        try:
            return self._collection.count_documents(
                approved_query
            )

        except PyMongoError:
            logger.error(
                "Matching animal count failed."
            )
            raise DatabaseAccessError(
                "The matching animal count could not be loaded. "
                "Please try again later."
            ) from None

    def breed_counts(
        self,
        query: Mapping[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Count breeds across the full matching dataset in MongoDB.

        Missing, null, empty, and non-string breeds become
        'Unknown breed'. Breed strings are otherwise preserved.

        The result contains dictionaries with breed and count fields.
        It is not restricted to a table page.
        """

        approved_query = validate_query(query)

        normalized_breed = {
            "$cond": [
                {
                    "$and": [
                        {
                            "$eq": [
                                {"$type": "$breed"},
                                "string",
                            ]
                        },
                        {"$ne": ["$breed", ""]},
                    ]
                },
                "$breed",
                "Unknown breed",
            ]
        }

        pipeline = [
            {"$match": approved_query},
            {
                "$group": {
                    "_id": normalized_breed,
                    "count": {"$sum": 1},
                }
            },
            {"$sort": {"count": -1, "_id": 1}},
            {
                "$project": {
                    "_id": 0,
                    "breed": "$_id",
                    "count": 1,
                }
            },
        ]

        try:
            cursor = self._collection.aggregate(pipeline)

            try:
                return list(cursor)
            finally:
                cursor.close()

        except PyMongoError:
            logger.error(
                "Breed aggregation failed."
            )
            raise DatabaseAccessError(
                "Breed summaries could not be loaded. "
                "Please try again later."
            ) from None

    def iter_candidates(
        self,
        query: Mapping[str, Any],
    ) -> Iterator[Dict[str, Any]]:
        """
        Yield all matching candidates without creating a full list.

        This path is independent of table pagination.
        Keep _id for deterministic nearest-search tie-breaking.

        Validation and retrieval occur when iteration begins.
        The cursor closes on completion, failure, or explicit close.
        """

        approved_query = validate_query(query)

        try:
            cursor = self._collection.find(approved_query)

            try:
                for document in cursor:
                    yield document
            finally:
                cursor.close()

        except PyMongoError:
            logger.error(
                "Nearest-search candidate retrieval failed."
            )
            raise DatabaseAccessError(
                "Search records could not be loaded. "
                "Please try again later."
            ) from None

    def close(self) -> None:
        """Close owned clients; injected clients belong to the caller."""

        if self._owns_client:
            self._client.close()