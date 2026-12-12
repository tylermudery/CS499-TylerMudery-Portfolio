"""
Tests for nearest-search service integration.

These tests do not connect to MongoDB or start the dashboard.
"""

import unittest
from unittest.mock import Mock

from nearest import InvalidSearchInputError
from repository import DatabaseAccessError
from service import (
    InvalidRescueProfileError,
    RescueService,
    build_query,
)


class NearestServiceTests(unittest.TestCase):
    """Check validation, candidate access, and display preparation."""

    def setUp(self):
        self.repository = Mock()
        self.service = RescueService(self.repository)

    def test_search_returns_ordered_display_records(self):
        documents = [
            {
                "_id": "far-id",
                "animal_id": "Far",
                "location_lat": 0,
                "location_long": 2,
            },
            {
                "_id": "near-id",
                "animal_id": "Near",
                "location_lat": 0,
                "location_long": 1,
            },
        ]

        self.repository.iter_candidates.return_value = iter(
            documents
        )

        result = self.service.search_nearest(
            "water", 0, 0, 1000, 2
        )

        self.repository.iter_candidates.assert_called_once_with(
            build_query("water")
        )
        self.repository.read.assert_not_called()

        self.assertEqual(result.count, 2)
        self.assertEqual(
            [record["animal_id"] for record in result.records],
            ["Near", "Far"],
        )
        self.assertEqual(result.columns[0], "distance_km")
        self.assertAlmostEqual(
            result.records[0]["distance_km"],
            111.195,
            places=3,
        )

        for record in result.records:
            self.assertNotIn("_id", record)

        # Original records are not changed.
        self.assertNotIn("distance_km", documents[0])
        self.assertIn("_id", documents[0])

    def test_invalid_profile_does_not_read_candidates(self):
        with self.assertRaises(InvalidRescueProfileError):
            self.service.search_nearest(
                "unsupported", 0, 0, 100, 10
            )

        self.repository.iter_candidates.assert_not_called()
        self.repository.read.assert_not_called()

    def test_invalid_search_does_not_read_candidates(self):
        with self.assertRaises(InvalidSearchInputError):
            self.service.search_nearest(
                "reset", 91, 0, 100, 10
            )

        self.repository.iter_candidates.assert_not_called()
        self.repository.read.assert_not_called()

    def test_empty_candidates_return_empty_results(self):
        self.repository.iter_candidates.return_value = iter([])

        result = self.service.search_nearest(
            "reset", 0, 0, 100, 10
        )

        self.assertEqual(result.records, [])
        self.assertEqual(result.count, 0)
        self.assertIn("100 km", result.label)

    def test_stream_failure_does_not_return_partial_results(self):
        closed = []

        def failing_candidates():
            try:
                yield {
                    "_id": "first",
                    "location_lat": 0,
                    "location_long": 0,
                }

                raise DatabaseAccessError(
                    "Simulated retrieval failure."
                )
            finally:
                closed.append(True)

        self.repository.iter_candidates.return_value = (
            failing_candidates()
        )

        with self.assertRaises(DatabaseAccessError):
            self.service.search_nearest(
                "reset", 0, 0, 100, 10
            )

        self.assertEqual(closed, [True])

    def test_equal_distances_rank_before_identifiers_removed(self):
        self.repository.iter_candidates.return_value = iter(
            [
                {
                    "_id": "B",
                    "animal_id": "SameAnimal",
                    "name": "Second",
                    "location_lat": 0,
                    "location_long": 1,
                },
                {
                    "_id": "A",
                    "animal_id": "SameAnimal",
                    "name": "First",
                    "location_lat": 0,
                    "location_long": 1,
                },
            ]
        )

        result = self.service.search_nearest(
            "reset", 0, 0, 1000, 1
        )

        self.assertEqual(result.count, 1)
        self.assertEqual(result.records[0]["name"], "First")
        self.assertNotIn("_id", result.records[0])


if __name__ == "__main__":
    unittest.main()