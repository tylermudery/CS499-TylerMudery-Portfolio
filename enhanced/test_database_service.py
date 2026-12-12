"""
Tests for paginated dashboard service behavior.

No live MongoDB connection is required.
"""

import unittest
from unittest.mock import Mock

from repository import (
    DatabaseAccessError,
    InvalidTableOptionsError,
)
from service import (
    InvalidRescueProfileError,
    RescueService,
    build_query,
)


class PaginatedServiceTests(unittest.TestCase):
    """Verify validation, paging metadata, and repository coordination."""

    def setUp(self):
        self.repository = Mock()
        self.repository.count_matching.return_value = 13
        self.repository.read_page.return_value = [
            {
                "_id": "internal-id",
                "animal_id": "A001",
                "name": "River",
                "breed": "Labrador Retriever Mix",
            }
        ]
        self.repository.breed_counts.return_value = [
            {
                "breed": "Labrador Retriever Mix",
                "count": 10,
            },
            {
                "breed": "Unknown breed",
                "count": 3,
            },
        ]
        self.service = RescueService(self.repository)

    def test_page_returns_prepared_records_and_full_totals(self):
        sorting = [
            {
                "column_id": "name",
                "direction": "asc",
            }
        ]

        result = self.service.load_page(
            "water", 1, 6, sorting
        )

        query = build_query("water")

        self.repository.count_matching.assert_called_once_with(
            query
        )
        self.repository.read_page.assert_called_once_with(
            query, 1, 6, sorting
        )
        self.repository.breed_counts.assert_called_once_with(
            query
        )

        self.assertEqual(result.label, "Water Rescue")
        self.assertEqual(result.count, 1)
        self.assertEqual(result.total_count, 13)
        self.assertEqual(result.page_current, 1)
        self.assertEqual(result.page_size, 6)
        self.assertEqual(result.page_count, 3)

        self.assertNotIn("_id", result.records[0])
        self.assertIn(
            "_id",
            self.repository.read_page.return_value[0],
        )

        self.assertEqual(
            sum(item["count"] for item in result.breed_counts),
            13,
        )

        self.repository.read.assert_not_called()
        self.repository.iter_candidates.assert_not_called()

    def test_page_beyond_end_moves_to_last_page(self):
        result = self.service.load_page(
            "reset", 99, 6
        )

        self.assertEqual(result.page_current, 2)
        self.assertEqual(result.page_count, 3)
        self.repository.read_page.assert_called_once_with(
            {}, 2, 6, None
        )

    def test_exact_page_boundary_has_no_extra_page(self):
        self.repository.count_matching.return_value = 12

        result = self.service.load_page(
            "reset", 1, 6
        )

        self.assertEqual(result.page_count, 2)
        self.assertEqual(result.page_current, 1)

    def test_empty_dataset_has_zero_pages(self):
        self.repository.count_matching.return_value = 0
        self.repository.read_page.return_value = []
        self.repository.breed_counts.return_value = []

        result = self.service.load_page(
            "reset", 50, 6
        )

        self.assertEqual(result.records, [])
        self.assertEqual(result.total_count, 0)
        self.assertEqual(result.count, 0)
        self.assertEqual(result.page_current, 0)
        self.assertEqual(result.page_count, 0)
        self.assertEqual(result.breed_counts, [])

        self.repository.read_page.assert_called_once_with(
            {}, 0, 6, None
        )

    def test_invalid_profile_makes_no_database_calls(self):
        with self.assertRaises(InvalidRescueProfileError):
            self.service.load_page(
                "unsupported", 0, 6
            )

        self.assertEqual(self.repository.mock_calls, [])

    def test_invalid_table_settings_make_no_database_calls(self):
        invalid_settings = [
            (-1, 6, None),
            (0, 101, None),
            (
                0,
                6,
                [
                    {
                        "column_id": "$where",
                        "direction": "asc",
                    }
                ],
            ),
        ]

        for page, size, sorting in invalid_settings:
            with self.subTest(
                page=page,
                size=size,
                sorting=sorting,
            ):
                self.repository.reset_mock()

                with self.assertRaises(InvalidTableOptionsError):
                    self.service.load_page(
                        "reset", page, size, sorting
                    )

                self.assertEqual(
                    self.repository.mock_calls,
                    [],
                )

    def test_count_failure_stops_remaining_requests(self):
        self.repository.count_matching.side_effect = (
            DatabaseAccessError("Simulated count failure.")
        )

        with self.assertRaises(DatabaseAccessError):
            self.service.load_page("reset", 0, 6)

        self.repository.read_page.assert_not_called()
        self.repository.breed_counts.assert_not_called()

    def test_page_failure_stops_aggregation(self):
        self.repository.read_page.side_effect = (
            DatabaseAccessError("Simulated page failure.")
        )

        with self.assertRaises(DatabaseAccessError):
            self.service.load_page("reset", 0, 6)

        self.repository.breed_counts.assert_not_called()

    def test_aggregation_failure_does_not_return_partial_response(self):
        self.repository.breed_counts.side_effect = (
            DatabaseAccessError(
                "Simulated aggregation failure."
            )
        )

        with self.assertRaises(DatabaseAccessError):
            self.service.load_page("reset", 0, 6)

        self.repository.read_page.assert_called_once()


if __name__ == "__main__":
    unittest.main()