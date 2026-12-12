"""
Tests for nearest-animal searching.

Run:
    python -m unittest -v test_nearest

These tests do not use MongoDB or start the dashboard.
"""

import copy
import random
import unittest

from nearest import (
    EARTH_RADIUS_KM,
    InvalidSearchInputError,
    haversine_km,
    nearest_with_heap,
    nearest_with_sort,
    validate_search,
)


class SearchInputTests(unittest.TestCase):
    """Check accepted inputs and invalid search settings."""

    def test_numeric_strings_and_whole_number_limit(self):
        settings = validate_search(
            "30.27", "-97.74", "100", 10.0
        )

        self.assertEqual(settings.latitude, 30.27)
        self.assertEqual(settings.longitude, -97.74)
        self.assertEqual(settings.radius_km, 100.0)
        self.assertEqual(settings.limit, 10)

    def test_boundary_coordinates(self):
        for latitude, longitude in [
            (-90, -180),
            (90, 180),
            (0, 0),
        ]:
            with self.subTest(
                latitude=latitude,
                longitude=longitude,
            ):
                settings = validate_search(
                    latitude, longitude, 1, 1
                )
                self.assertEqual(
                    settings.latitude,
                    float(latitude),
                )

    def test_invalid_inputs_are_rejected(self):
        invalid_inputs = [
            (None, 0, 100, 10),
            (True, 0, 100, 10),
            (91, 0, 100, 10),
            (0, -181, 100, 10),
            (0, float("nan"), 100, 10),
            (0, 0, float("inf"), 10),
            (0, 0, 0, 10),
            (0, 0, -1, 10),
            (0, 0, 20051, 10),
            (0, 0, 100, 0),
            (0, 0, 100, 501),
            (0, 0, 100, 2.5),
            (0, 0, 100, False),
            (0, 0, 100, "invalid"),
        ]

        for inputs in invalid_inputs:
            with self.subTest(inputs=inputs):
                with self.assertRaises(
                    InvalidSearchInputError
                ):
                    validate_search(*inputs)


class DistanceTests(unittest.TestCase):
    """Check basic geographic distance calculations."""

    def test_identical_points_have_zero_distance(self):
        self.assertAlmostEqual(
            haversine_km(30.27, -97.74, 30.27, -97.74),
            0.0,
        )

    def test_one_degree_at_equator(self):
        self.assertAlmostEqual(
            haversine_km(0, 0, 0, 1),
            111.195,
            places=3,
        )

    def test_crossing_date_line_uses_short_distance(self):
        self.assertAlmostEqual(
            haversine_km(0, 179, 0, -179),
            222.390,
            places=3,
        )

    def test_opposite_points(self):
        import math

        self.assertAlmostEqual(
            haversine_km(0, 0, 0, 180),
            math.pi * EARTH_RADIUS_KM,
            places=6,
        )


class NearestSelectionTests(unittest.TestCase):
    """Compare bounded-heap selection with full sorting."""

    @staticmethod
    def make_record(identifier, latitude, longitude):
        return {
            "_id": identifier,
            "animal_id": f"Animal-{identifier}",
            "location_lat": latitude,
            "location_long": longitude,
        }

    @staticmethod
    def result_signature(results):
        return [
            (result.record_key, result.distance_km)
            for result in results
        ]

    def test_nearest_records_are_ordered(self):
        records = [
            self.make_record("far", 0, 3),
            self.make_record("near", 0, 1),
            self.make_record("middle", 0, 2),
        ]
        settings = validate_search(0, 0, 1000, 2)

        results = nearest_with_heap(records, settings)

        self.assertEqual(
            [result.record_key for result in results],
            ["near", "middle"],
        )

    def test_radius_excludes_far_records(self):
        records = [
            self.make_record("inside", 0, 0.1),
            self.make_record("outside", 0, 1),
        ]
        settings = validate_search(0, 0, 20, 10)

        for method in [nearest_with_heap, nearest_with_sort]:
            with self.subTest(method=method.__name__):
                results = method(records, settings)
                self.assertEqual(
                    [result.record_key for result in results],
                    ["inside"],
                )

    def test_invalid_record_coordinates_are_skipped(self):
        records = [
            self.make_record("valid", 0, 0),
            self.make_record("missing", None, 0),
            self.make_record("range", 100, 0),
            self.make_record("boolean", True, 0),
            self.make_record("nan", float("nan"), 0),
            {"_id": "no-coordinates"},
        ]
        settings = validate_search(0, 0, 100, 10)

        results = nearest_with_heap(records, settings)

        self.assertEqual(
            [result.record_key for result in results],
            ["valid"],
        )

    def test_equal_distances_use_unique_identifier(self):
        records = [
            self.make_record("C", 0, 1),
            self.make_record("A", 0, 1),
            self.make_record("B", 0, 1),
        ]
        settings = validate_search(0, 0, 1000, 2)

        for source in [records, list(reversed(records))]:
            for method in [
                nearest_with_heap,
                nearest_with_sort,
            ]:
                with self.subTest(method=method.__name__):
                    results = method(source, settings)
                    self.assertEqual(
                        [
                            result.record_key
                            for result in results
                        ],
                        ["A", "B"],
                    )

    def test_empty_and_no_matching_results(self):
        settings = validate_search(0, 0, 1, 10)
        far_records = [
            self.make_record("far", 40, 40)
        ]

        for records in [[], far_records]:
            for method in [
                nearest_with_heap,
                nearest_with_sort,
            ]:
                with self.subTest(method=method.__name__):
                    self.assertEqual(
                        method(records, settings),
                        [],
                    )

    def test_limit_larger_than_available_records(self):
        records = [
            self.make_record("A", 0, 0),
            self.make_record("B", 0, 1),
        ]
        settings = validate_search(0, 0, 1000, 50)

        self.assertEqual(
            len(nearest_with_heap(records, settings)),
            2,
        )

    def test_duplicate_keys_do_not_compare_dictionaries(self):
        records = [
            self.make_record("same", 0, 1),
            self.make_record("same", 0, 1),
            self.make_record("same", 0, 1),
        ]
        settings = validate_search(0, 0, 1000, 2)

        heap_results = nearest_with_heap(records, settings)
        sort_results = nearest_with_sort(records, settings)

        self.assertEqual(len(heap_results), 2)
        self.assertEqual(
            self.result_signature(heap_results),
            self.result_signature(sort_results),
        )

    def test_records_are_not_modified(self):
        records = [
            self.make_record("A", 0, 1)
        ]
        original = copy.deepcopy(records)
        settings = validate_search(0, 0, 1000, 10)

        nearest_with_heap(records, settings)
        nearest_with_sort(records, settings)

        self.assertEqual(records, original)

    def test_heap_matches_full_sort_on_seeded_data(self):
        generator = random.Random(499)
        records = [
            self.make_record(
                f"{index:05d}",
                generator.uniform(-90, 90),
                generator.uniform(-180, 180),
            )
            for index in range(1000)
        ]

        for limit in [1, 10, 100]:
            with self.subTest(limit=limit):
                settings = validate_search(
                    30.27, -97.74, 20050, limit
                )

                # Use iterators to check single-pass input support.
                heap_results = nearest_with_heap(
                    iter(records), settings
                )
                sort_results = nearest_with_sort(
                    iter(records), settings
                )

                self.assertEqual(
                    self.result_signature(heap_results),
                    self.result_signature(sort_results),
                )


if __name__ == "__main__":
    unittest.main()