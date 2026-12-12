"""
Compare bounded-heap selection with full sorting.

Run:
    python benchmark_nearest.py

Uses repeatable synthetic records, not MongoDB.

Timing includes coordinate checks, distance calculations, selection,
and final result ordering. It excludes database access, dataset
creation, dashboard rendering, and conversion to display records.

Memory measurements exclude the already-created input dataset.
Memory tracing runs separately so it does not affect timing results.

Results are saved to benchmark_results.csv.
"""

import csv
import gc
import random
import statistics
import time
import tracemalloc
from pathlib import Path

from nearest import (
    nearest_with_heap,
    nearest_with_sort,
    validate_search,
)


DATASET_SIZES = (1000, 10000, 100000)
RESULT_LIMITS = (10, 100, 500)
REPEATS = 5


def create_records(count):
    """Create repeatable records near the reference location."""

    generator = random.Random(499)

    return [
        {
            "_id": f"{index:08d}",
            "animal_id": f"A{index:08d}",
            "location_lat": generator.uniform(29.5, 31.0),
            "location_long": generator.uniform(-98.5, -97.0),
        }
        for index in range(count)
    ]


def result_signature(results):
    """Compare selected identifiers, order, and distances."""

    return [
        (result.record_key, result.distance_km)
        for result in results
    ]


def measure_pair(records, settings):
    """
    Measure both methods and alternate which runs first.

    Return median times in milliseconds.
    Each call receives a fresh iterator over the same dataset.
    """

    methods = {
        "heap": nearest_with_heap,
        "sort": nearest_with_sort,
    }
    measurements = {
        "heap": [],
        "sort": [],
    }

    for repeat in range(REPEATS):
        order = (
            ("heap", "sort")
            if repeat % 2 == 0
            else ("sort", "heap")
        )

        for name in order:
            gc.collect()

            start = time.perf_counter()
            results = methods[name](iter(records), settings)
            elapsed = time.perf_counter() - start

            measurements[name].append(elapsed * 1000)

            # Release results outside the measured section.
            del results

    return (
        statistics.median(measurements["heap"]),
        statistics.median(measurements["sort"]),
    )


def measure_peak_memory(method, records, settings):
    """
    Measure peak traced Python allocations in KiB.

    This is not total process memory. It excludes the input dataset
    because that dataset was created before tracing began.
    """

    gc.collect()
    tracemalloc.start()

    try:
        results = method(iter(records), settings)
        _, peak_bytes = tracemalloc.get_traced_memory()

        del results
    finally:
        tracemalloc.stop()

    return peak_bytes / 1024


def main():
    """Check correctness, run benchmarks, and save results."""

    report = []

    print("Nearest-search benchmark")
    print(f"Timing repeats per method: {REPEATS}")
    print("Dataset: repeatable synthetic location records")
    print("Database and browser time are excluded.")
    print()

    for count in DATASET_SIZES:
        records = create_records(count)

        for limit in RESULT_LIMITS:
            # This radius includes all generated coordinates.
            settings = validate_search(
                30.2672,
                -97.7431,
                1000,
                limit,
            )

            # These calls also warm up both methods before timing.
            heap_results = nearest_with_heap(
                iter(records), settings
            )
            sort_results = nearest_with_sort(
                iter(records), settings
            )

            if result_signature(heap_results) != result_signature(
                sort_results
            ):
                raise RuntimeError(
                    f"Results differ for n={count}, k={limit}."
                )

            if len(heap_results) != limit:
                raise RuntimeError(
                    "The benchmark did not return the expected "
                    "number of eligible results."
                )

            del heap_results
            del sort_results

            heap_ms, sort_ms = measure_pair(
                records,
                settings,
            )

            heap_peak = measure_peak_memory(
                nearest_with_heap,
                records,
                settings,
            )
            sort_peak = measure_peak_memory(
                nearest_with_sort,
                records,
                settings,
            )

            ratio = sort_ms / heap_ms

            row = {
                "candidate_count": count,
                "result_limit": limit,
                "results_equal": True,
                "heap_median_ms": round(heap_ms, 3),
                "sort_median_ms": round(sort_ms, 3),
                "sort_time_divided_by_heap_time": round(ratio, 3),
                "heap_peak_kib": round(heap_peak, 3),
                "sort_peak_kib": round(sort_peak, 3),
                "timing_repeats": REPEATS,
            }

            report.append(row)

            print(
                f"n={count:>6,} | k={limit:>3} | "
                f"heap={heap_ms:>9.3f} ms | "
                f"sort={sort_ms:>9.3f} ms | "
                f"equal=True"
            )
            print(
                f"    Peak traced memory: "
                f"heap={heap_peak:,.1f} KiB | "
                f"sort={sort_peak:,.1f} KiB"
            )

        del records

    output_path = Path(__file__).resolve().with_name(
        "benchmark_results.csv"
    )

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as output_file:
        writer = csv.DictWriter(
            output_file,
            fieldnames=list(report[0].keys()),
        )
        writer.writeheader()
        writer.writerows(report)

    print()
    print(f"Results saved to: {output_path}")
    print(
        "A sort/heap time ratio above 1 means the heap was faster."
    )
    print(
        "A ratio below 1 means full sorting was faster."
    )


if __name__ == "__main__":
    main()