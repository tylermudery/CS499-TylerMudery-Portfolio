"""
Unit tests for database paging, sorting, counts, and aggregation.

Run:
    python -m unittest -v test_database_queries

No live MongoDB connection is required.
"""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock

from pymongo.errors import PyMongoError

from repository import (
    AnimalRepository,
    DatabaseAccessError,
    InvalidTableOptionsError,
    validate_table_options,
)


class TableOptionsTests(unittest.TestCase):
    """Check validation and stable sort construction."""

    def test_default_sort_is_stable(self):
        self.assertEqual(
            validate_table_options(0, 6),
            [("animal_id", 1), ("_id", 1)],
        )

    def test_multi_column_sort_preserves_priority(self):
        self.assertEqual(
            validate_table_options(
                2,
                25,
                [
                    {
                        "column_id": "breed",
                        "direction": "asc",
                    },
                    {
                        "column_id": "name",
                        "direction": "desc",
                    },
                ],
            ),
            [
                ("breed", 1),
                ("name", -1),
                ("_id", 1),
            ],
        )

    def test_invalid_page_numbers_are_rejected(self):
        for value in [-1, True, 1.5, "1", None]:
            with self.subTest(value=value):
                with self.assertRaises(
                    InvalidTableOptionsError
                ):
                    validate_table_options(value, 6)

    def test_invalid_page_sizes_are_rejected(self):
        for value in [0, -1, 101, True, 6.5, "6", None]:
            with self.subTest(value=value):
                with self.assertRaises(
                    InvalidTableOptionsError
                ):
                    validate_table_options(0, value)

    def test_invalid_sort_options_are_rejected(self):
        invalid_options = [
            "name",
            {},
            [None],
            [{}],
            [
                {
                    "column_id": "_id",
                    "direction": "asc",
                }
            ],
            [
                {
                    "column_id": "$where",
                    "direction": "asc",
                }
            ],
            [
                {
                    "column_id": "name",
                    "direction": "sideways",
                }
            ],
            [
                {
                    "column_id": {"$ne": None},
                    "direction": "asc",
                }
            ],
            [
                {
                    "column_id": "name",
                    "direction": {"$gt": ""},
                }
            ],
            [
                {
                    "column_id": "name",
                    "direction": "asc",
                    "extra": "not allowed",
                }
            ],
            [
                {
                    "column_id": "name",
                    "direction": "asc",
                },
                {
                    "column_id": "name",
                    "direction": "desc",
                },
            ],
        ]

        for options in invalid_options:
            with self.subTest(options=options):
                with self.assertRaises(
                    InvalidTableOptionsError
                ):
                    validate_table_options(0, 6, options)


class DatabaseQueryTests(unittest.TestCase):
    """Check repository calls and safe error translation."""

    def setUp(self):
        settings = SimpleNamespace(
            database="aac",
            collection="animals",
        )

        self.client = MagicMock()
        self.collection = (
            self.client.__getitem__.return_value
            .__getitem__.return_value
        )
        self.cursor = MagicMock()
        self.collection.find.return_value = self.cursor

        self.repository = AnimalRepository(
            settings,
            client=self.client,
        )

    def test_page_uses_sort_skip_limit_and_closes_cursor(self):
        documents = [
            {"_id": "first", "animal_id": "A001"}
        ]
        self.cursor.__iter__.return_value = iter(documents)
        query = {"animal_type": "Dog"}

        result = self.repository.read_page(
            query,
            page_current=2,
            page_size=6,
            sort_by=[
                {
                    "column_id": "name",
                    "direction": "desc",
                }
            ],
        )

        self.assertEqual(result, documents)
        self.collection.find.assert_called_once_with(query)
        self.cursor.sort.assert_called_once_with(
            [("name", -1), ("_id", 1)]
        )
        self.cursor.skip.assert_called_once_with(12)
        self.cursor.limit.assert_called_once_with(6)
        self.cursor.close.assert_called_once_with()

        calls = [
            call[0]
            for call in self.cursor.method_calls
        ]
        self.assertEqual(
            calls,
            ["sort", "skip", "limit", "close"],
        )

    def test_invalid_options_do_not_query_database(self):
        with self.assertRaises(InvalidTableOptionsError):
            self.repository.read_page({}, 0, 0)

        self.collection.find.assert_not_called()

    def test_invalid_query_does_not_query_database(self):
        with self.assertRaises(TypeError):
            self.repository.read_page("not a query", 0, 6)

        self.collection.find.assert_not_called()

    def test_empty_page_is_not_a_database_error(self):
        self.cursor.__iter__.return_value = iter([])

        result = self.repository.read_page({}, 100, 6)

        self.assertEqual(result, [])
        self.cursor.skip.assert_called_once_with(600)
        self.cursor.close.assert_called_once_with()

    def test_page_iteration_failure_closes_cursor(self):
        def interrupted():
            yield {"animal_id": "A001"}
            raise PyMongoError("Private connection details")

        self.cursor.__iter__.return_value = interrupted()

        with self.assertRaises(DatabaseAccessError) as caught:
            self.repository.read_page({}, 0, 6)

        self.cursor.close.assert_called_once_with()
        self.assertNotIn(
            "Private connection details",
            str(caught.exception),
        )

    def test_count_uses_full_matching_query(self):
        query = {"animal_type": "Dog"}
        self.collection.count_documents.return_value = 145

        result = self.repository.count_matching(query)

        self.assertEqual(result, 145)
        self.collection.count_documents.assert_called_once_with(
            query
        )
        self.collection.find.assert_not_called()

    def test_count_failure_has_safe_message(self):
        self.collection.count_documents.side_effect = (
            PyMongoError("Private connection details")
        )

        with self.assertRaises(DatabaseAccessError) as caught:
            self.repository.count_matching({})

        self.assertNotIn(
            "Private connection details",
            str(caught.exception),
        )

    def test_aggregation_uses_full_query_without_paging(self):
        query = {"animal_type": "Dog"}
        aggregate_cursor = MagicMock()
        expected = [
            {"breed": "Labrador Retriever Mix", "count": 30},
            {"breed": "Unknown breed", "count": 2},
        ]
        aggregate_cursor.__iter__.return_value = iter(expected)
        self.collection.aggregate.return_value = aggregate_cursor

        result = self.repository.breed_counts(query)

        self.assertEqual(result, expected)
        pipeline = (
            self.collection.aggregate.call_args.args[0]
        )

        self.assertEqual(pipeline[0], {"$match": query})
        self.assertEqual(
            pipeline[1]["$group"]["count"],
            {"$sum": 1},
        )
        self.assertEqual(
            pipeline[2],
            {"$sort": {"count": -1, "_id": 1}},
        )
        self.assertEqual(
            pipeline[3],
            {
                "$project": {
                    "_id": 0,
                    "breed": "$_id",
                    "count": 1,
                }
            },
        )

        normalized_breed = pipeline[1]["$group"]["_id"]
        self.assertEqual(
            normalized_breed["$cond"][1:],
            ["$breed", "Unknown breed"],
        )

        for stage in pipeline:
            self.assertNotIn("$skip", stage)
            self.assertNotIn("$limit", stage)

        aggregate_cursor.close.assert_called_once_with()
        self.collection.find.assert_not_called()

    def test_aggregation_failure_has_safe_message(self):
        self.collection.aggregate.side_effect = PyMongoError(
            "Private connection details"
        )

        with self.assertRaises(DatabaseAccessError) as caught:
            self.repository.breed_counts({})

        self.assertNotIn(
            "Private connection details",
            str(caught.exception),
        )

    def test_aggregation_iteration_failure_closes_cursor(self):
        aggregate_cursor = MagicMock()

        def interrupted():
            yield {"breed": "Example", "count": 1}
            raise PyMongoError("Private connection details")

        aggregate_cursor.__iter__.return_value = interrupted()
        self.collection.aggregate.return_value = aggregate_cursor

        with self.assertRaises(DatabaseAccessError):
            self.repository.breed_counts({})

        aggregate_cursor.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()