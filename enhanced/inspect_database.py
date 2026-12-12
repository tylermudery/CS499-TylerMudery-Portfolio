"""
Read-only inspection of existing indexes and dashboard query plans.

Run before creating enhancement indexes:
    python inspect_database.py

Creates:
    database_baseline.json

Does not create indexes, modify records, or change permissions.
Existing reports are not overwritten.
"""

import json
from pathlib import Path

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import ConfigurationError, Settings
from service import build_query


def collect_plan_details(value):
    """Collect stage and index names from a winning query plan."""

    stages = set()
    indexes = set()

    def visit(node):
        if isinstance(node, dict):
            stage = node.get("stage")
            index_name = node.get("indexName")

            if isinstance(stage, str):
                stages.add(stage)

            if isinstance(index_name, str):
                indexes.add(index_name)

            for child in node.values():
                visit(child)

        elif isinstance(node, list):
            for child in node:
                visit(child)

    visit(value)

    return sorted(stages), sorted(indexes)


def main():
    """Record existing indexes and explain selected dashboard queries."""

    output_path = Path(__file__).resolve().with_name(
        "database_baseline.json"
    )

    if output_path.exists():
        print(
            "database_baseline.json already exists. "
            "It was not overwritten."
        )
        print(
            "Keep the original baseline for the before-and-after "
            "comparison."
        )
        return

    try:
        settings = Settings.from_environment()
    except ConfigurationError:
        print(
            "Configuration is missing or invalid. Set the same "
            "database environment variables used by the dashboard."
        )
        return

    client = None

    try:
        client = MongoClient(
            host=settings.host,
            port=settings.port,
            username=settings.username,
            password=settings.password,
            authSource=settings.auth_source,
            serverSelectionTimeoutMS=settings.timeout_ms,
            connectTimeoutMS=settings.timeout_ms,
            socketTimeoutMS=settings.timeout_ms,
        )

        database = client[settings.database]
        collection = database[settings.collection]

        report = {
            "description": (
                "Existing-index baseline. Explain statistics are "
                "diagnostic measurements, not end-to-end dashboard "
                "latency or a repeated timing benchmark."
            ),
            "database": settings.database,
            "collection": settings.collection,
            "page_size": settings.page_size,
            "existing_indexes": [],
            "queries": [],
        }

        index_cursor = collection.list_indexes()

        try:
            for index in index_cursor:
                report["existing_indexes"].append(
                    {
                        "name": index["name"],
                        "keys": list(index["key"].items()),
                        "unique": index.get("unique", False),
                    }
                )
        finally:
            index_cursor.close()

        print("Existing indexes:")

        for index in report["existing_indexes"]:
            print(
                f"  {index['name']}: {index['keys']}"
            )

        print()
        print("Dashboard query plans:")

        for profile in (
            "reset",
            "water",
            "mountain",
            "disaster",
        ):
            query = build_query(profile)
            total_count = collection.count_documents(query)

            last_page = max(
                (total_count - 1) // settings.page_size,
                0,
            )

            cases = [
                ("first_page", 0),
            ]

            if last_page > 0:
                cases.append(("last_page", last_page))

            for case_name, page_current in cases:
                offset = page_current * settings.page_size

                find_command = {
                    "find": settings.collection,
                    "filter": query,
                    "sort": {
                        "animal_id": 1,
                        "_id": 1,
                    },
                    "skip": offset,
                    "limit": settings.page_size,
                    "maxTimeMS": 30000,
                }

                explanation = database.command(
                    {
                        "explain": find_command,
                        "verbosity": "executionStats",
                    }
                )

                execution = explanation["executionStats"]
                winning_plan = explanation[
                    "queryPlanner"
                ]["winningPlan"]

                stages, indexes = collect_plan_details(
                    winning_plan
                )

                result = {
                    "profile": profile,
                    "case": case_name,
                    "matching_count": total_count,
                    "page_current": page_current,
                    "skip": offset,
                    "command": find_command,
                    "returned": execution["nReturned"],
                    "documents_examined": execution[
                        "totalDocsExamined"
                    ],
                    "keys_examined": execution[
                        "totalKeysExamined"
                    ],
                    "execution_time_ms": execution[
                        "executionTimeMillis"
                    ],
                    "stages": stages,
                    "indexes_used": indexes,
                    "winning_plan": winning_plan,
                }

                report["queries"].append(result)

                print(
                    f"  {profile:8} | {case_name:10} | "
                    f"returned={result['returned']} | "
                    f"docs={result['documents_examined']} | "
                    f"keys={result['keys_examined']} | "
                    f"time={result['execution_time_ms']} ms"
                )
                print(
                    f"    stages={stages} | "
                    f"indexes={indexes}"
                )

        # Exclusive creation protects an existing baseline report.
        with output_path.open(
            "x",
            encoding="utf-8",
        ) as output_file:
            json.dump(
                report,
                output_file,
                indent=2,
                default=str,
            )

        print()
        print(f"Baseline saved to: {output_path}")
        print(
            "No records, indexes, or permissions were modified."
        )

    except PyMongoError as error:
        print(
            "Database inspection failed. Check database availability "
            "and permissions."
        )

        code = getattr(error, "code", None)

        if code is not None:
            print(f"MongoDB error code: {code}")

        print(
            "Private connection details have not been printed. "
            "No complete baseline report was saved."
        )

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()