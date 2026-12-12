"""
Automated checks for rescue rules, record preparation, and dashboard helpers.

Run from the enhanced directory:
    python -m unittest -v test_dashboard

These tests do not connect to MongoDB or start the dashboard server.
"""

import copy
import json
import unittest
from unittest.mock import Mock

import pandas as pd

from callbacks import build_animal_map, build_breed_figure
from repository import DatabaseAccessError
from service import (
    InvalidRescueProfileError,
    RescueService,
    build_query,
    dataframe_records,
    get_coordinates,
    prepare_dataframe,
)


class RescueQueryTests(unittest.TestCase):
    """Verify approved profiles produce the intended queries."""

    def test_reset_returns_unfiltered_query(self):
        self.assertEqual(build_query("reset"), {})

    def test_rescue_profiles_have_expected_criteria(self):
        expected_profiles = {
            "water": {
                "breeds": [
                    "Labrador Retriever Mix",
                    "Chesapeake Bay Retriever",
                    "Newfoundland",
                ],
                "sex": "Intact Female",
                "minimum": 26,
                "maximum": 156,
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
                "minimum": 26,
                "maximum": 156,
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
                "minimum": 20,
                "maximum": 300,
            },
        }

        for profile, expected in expected_profiles.items():
            with self.subTest(profile=profile):
                self.assertEqual(
                    build_query(profile),
                    {
                        "animal_type": "Dog",
                        "breed": {"$in": expected["breeds"]},
                        "sex_upon_outcome": expected["sex"],
                        "age_upon_outcome_in_weeks": {
                            "$gte": expected["minimum"],
                            "$lte": expected["maximum"],
                        },
                    },
                )

    def test_invalid_profiles_are_rejected(self):
        invalid_values = [
            None,
            "",
            "unknown",
            "WATER",
            123,
            {},
            {"$where": "unapproved input"},
        ]

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(InvalidRescueProfileError):
                    build_query(value)

    def test_modifying_query_does_not_change_profile_rules(self):
        query = build_query("water")
        query["breed"]["$in"].append("Unexpected breed")

        fresh_query = build_query("water")

        self.assertNotIn(
            "Unexpected breed",
            fresh_query["breed"]["$in"],
        )


class RecordPreparationTests(unittest.TestCase):
    """Verify records are prepared safely for the dashboard."""

    def test_identifier_removed_and_columns_ordered(self):
        documents = [
            {
                "_id": "database-only-id",
                "extra_field": "retained",
                "breed": "Labrador Retriever Mix",
                "name": "River",
                "animal_id": "A001",
            }
        ]
        original = copy.deepcopy(documents)

        frame = prepare_dataframe(documents)

        self.assertEqual(
            frame.columns.tolist(),
            ["animal_id", "name", "breed", "extra_field"],
        )
        self.assertNotIn("_id", frame.columns)
        self.assertEqual(documents, original)

    def test_missing_values_and_dates_are_json_compatible(self):
        frame = pd.DataFrame(
            [
                {
                    "name": None,
                    "age": float("nan"),
                    "outcome_date": pd.Timestamp("2024-01-02"),
                }
            ]
        )

        records = dataframe_records(frame)

        self.assertIsNone(records[0]["name"])
        self.assertIsNone(records[0]["age"])
        self.assertEqual(
            records[0]["outcome_date"],
            "2024-01-02T00:00:00.000",
        )

        # Reject nonstandard NaN/Infinity values during serialization.
        json.dumps(records, allow_nan=False)

    def test_empty_records_are_supported(self):
        frame = prepare_dataframe([])

        self.assertTrue(frame.empty)
        self.assertEqual(dataframe_records(frame), [])


class CoordinateTests(unittest.TestCase):
    """Verify numeric, boundary, and invalid coordinates."""

    def test_valid_coordinates(self):
        examples = [
            (30.27, -97.74),
            ("30.27", "-97.74"),
            (0, 0),
            (-90, -180),
            (90, 180),
        ]

        for latitude, longitude in examples:
            with self.subTest(
                latitude=latitude,
                longitude=longitude,
            ):
                self.assertEqual(
                    get_coordinates(
                        {
                            "location_lat": latitude,
                            "location_long": longitude,
                        }
                    ),
                    (float(latitude), float(longitude)),
                )

    def test_invalid_coordinates(self):
        examples = [
            {},
            {"location_lat": 30},
            {"location_lat": None, "location_long": -97},
            {"location_lat": "invalid", "location_long": -97},
            {"location_lat": True, "location_long": -97},
            {"location_lat": 30, "location_long": False},
            {"location_lat": 91, "location_long": 0},
            {"location_lat": 0, "location_long": -181},
            {"location_lat": float("nan"), "location_long": 0},
            {"location_lat": 0, "location_long": float("inf")},
        ]

        for animal in examples:
            with self.subTest(animal=animal):
                self.assertIsNone(get_coordinates(animal))


class RescueServiceTests(unittest.TestCase):
    """Verify repository interactions without using MongoDB."""

    def test_load_profile_returns_prepared_records(self):
        repository = Mock()
        repository.read.return_value = [
            {
                "_id": "database-only-id",
                "animal_id": "A001",
                "name": "River",
                "breed": "Labrador Retriever Mix",
            }
        ]

        result = RescueService(repository).load_profile("water")

        repository.read.assert_called_once_with(
            build_query("water")
        )
        self.assertEqual(result.count, 1)
        self.assertEqual(result.label, "Water Rescue")
        self.assertEqual(result.records[0]["name"], "River")
        self.assertNotIn("_id", result.records[0])
        self.assertEqual(
            result.columns,
            ["animal_id", "name", "breed"],
        )

    def test_empty_query_result_is_not_an_error(self):
        repository = Mock()
        repository.read.return_value = []

        result = RescueService(repository).load_profile("reset")

        repository.read.assert_called_once_with({})
        self.assertEqual(result.records, [])
        self.assertEqual(result.count, 0)
        self.assertEqual(result.label, "Reset / All Animals")

    def test_invalid_profile_does_not_query_repository(self):
        repository = Mock()
        service = RescueService(repository)

        with self.assertRaises(InvalidRescueProfileError):
            service.load_profile("unsupported")

        repository.read.assert_not_called()

    def test_database_failure_is_not_treated_as_empty_results(self):
        repository = Mock()
        repository.read.side_effect = DatabaseAccessError(
            "Simulated database failure."
        )

        with self.assertRaises(DatabaseAccessError):
            RescueService(repository).load_profile("reset")


class DashboardHelperTests(unittest.TestCase):
    """Check chart and map helpers without browser interactions."""

    def test_empty_chart_has_no_matches_title(self):
        figure = build_breed_figure([])

        self.assertEqual(
            figure.layout.title.text,
            "No matching animals",
        )
        self.assertTrue(figure.layout.annotations)

    def test_chart_counts_breeds_and_missing_values(self):
        figure = build_breed_figure(
            [
                {"breed": "Labrador Retriever Mix"},
                {"breed": "Labrador Retriever Mix"},
                {"breed": ""},
                {},
            ]
        )

        counts = dict(
            zip(figure.data[0].labels, figure.data[0].values)
        )

        self.assertEqual(
            counts,
            {
                "Labrador Retriever Mix": 2,
                "Unknown breed": 2,
            },
        )

    def test_empty_map_displays_message(self):
        message = build_animal_map([], [])

        self.assertEqual(
            message.children,
            "No matching animals to display on the map.",
        )

    def test_invalid_location_displays_message(self):
        message = build_animal_map(
            [
                {
                    "name": "Test Animal",
                    "location_lat": 100,
                    "location_long": -97.74,
                }
            ],
            [0],
        )

        self.assertEqual(
            message.children,
            "The selected animal has no valid location coordinates.",
        )

    def test_map_uses_selected_row(self):
        rows = [
            {
                "name": "First Animal",
                "location_lat": 30,
                "location_long": -97,
            },
            {
                "name": "Second Animal",
                "location_lat": 31,
                "location_long": -98,
            },
        ]

        components = build_animal_map(rows, [1])
        map_component = components[1]

        self.assertEqual(map_component.center, [31.0, -98.0])

    def test_map_falls_back_to_first_row_for_invalid_selection(self):
        rows = [
            {
                "name": "First Animal",
                "location_lat": 30,
                "location_long": -97,
            }
        ]

        components = build_animal_map(rows, [99])
        map_component = components[1]

        self.assertEqual(map_component.center, [30.0, -97.0])


if __name__ == "__main__":
    unittest.main()