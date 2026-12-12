"""
Tests for streaming nearest-search candidates.

Run:
    python -m unittest -v test_repository

These tests use simulated MongoDB clients and cursors.
"""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock

from pymongo.errors import PyMongoError

from repository import AnimalRepository, DatabaseAccessError


class CandidateStreamingTests(unittest.TestCase):
    """Check candidate iteration and safe database errors."""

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

    def test_candidates_preserve_identifiers_and_query(self):
        documents = [
            {
                "_id": "unique-document-id",
                "animal_id": "A001",
                "location_lat": 30,
                "location_long": -97,
            }
        ]
        self.cursor.__iter__.return_value = iter(documents)
        query = {"animal_type": "Dog"}

        results = list(
            self.repository.iter_candidates(query)
        )

        self.assertEqual(results, documents)
        self.assertEqual(
            results[0]["_id"],
            "unique-document-id",
        )
        self.collection.find.assert_called_once_with(query)
        self.cursor.close.assert_called_once_with()

    def test_invalid_query_does_not_access_database(self):
        with self.assertRaises(TypeError):
            list(
                self.repository.iter_candidates(
                    "not a mapping"
                )
            )

        self.collection.find.assert_not_called()

    def test_find_failure_becomes_safe_application_error(self):
        self.collection.find.side_effect = PyMongoError(
            "Private connection details"
        )

        with self.assertRaises(DatabaseAccessError) as caught:
            list(self.repository.iter_candidates({}))

        self.assertNotIn(
            "Private connection details",
            str(caught.exception),
        )

    def test_failure_during_iteration_closes_cursor(self):
        def interrupted_records():
            yield {"_id": "first"}
            raise PyMongoError("Private connection details")

        self.cursor.__iter__.return_value = (
            interrupted_records()
        )

        with self.assertRaises(DatabaseAccessError) as caught:
            list(self.repository.iter_candidates({}))

        self.cursor.close.assert_called_once_with()
        self.assertNotIn(
            "Private connection details",
            str(caught.exception),
        )

    def test_stream_does_not_consume_all_records_at_once(self):
        consumed = []

        def records():
            for identifier in ["first", "second", "third"]:
                consumed.append(identifier)
                yield {"_id": identifier}

        self.cursor.__iter__.return_value = records()
        stream = self.repository.iter_candidates({})

        try:
            self.collection.find.assert_not_called()

            first_record = next(stream)

            self.assertEqual(first_record["_id"], "first")
            self.assertEqual(consumed, ["first"])
            self.cursor.close.assert_not_called()
        finally:
            stream.close()

        self.cursor.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()