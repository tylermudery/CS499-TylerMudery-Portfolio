"""
Compare current query plans with the saved pre-index baseline.

Run:
    python compare_database_indexes.py

Uses the dashboard's read-only database credentials.

Does not change records, indexes, or permissions.
Does not overwrite existing reports.
"""

import json
from pathlib import Path

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import ConfigurationError, Settings
from inspect_database import collect_plan_details


def main():
    folder = Path(__file__).resolve().parent
    baseline_path = folder / "database_baseline.json"
    output_path = folder / "database_after_indexes.json"

    if not baseline_path.exists():
        print("database_baseline.json was not found.")
        return

    if output_path.exists():
        print(
            "database_after_indexes.json already exists. "
            "It was not overwritten."
        )
        return

    try:
        baseline = json.loads(
            baseline_path.read_text(encoding="utf-8")
        )
        settings = Settings.from_environment()

    except ConfigurationError:
        print(
            "Set the same database environment variables "
            "used by the dashboard."
        )
        return

    except (OSError, ValueError):
        print("The baseline file could not be read.")
        return

    if (
        baseline["database"] != settings.database
        or baseline["collection"] != settings.collection
    ):
        print(
            "The configured database or collection differs "
            "from the baseline. Stopped."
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
            socketTimeoutMS=60000,
        )

        database = client[settings.database]
        collection = database[settings.collection]

        report = {
            "description": (
                "After-index query-plan comparison using the "
                "same commands saved in database_baseline.json. "
                "Explain times are diagnostic, not a repeated "
                "end-to-end performance benchmark. Authorization "
                "was also enabled between the two reports."
            ),
            "database": settings.database,
            "collection": settings.collection,
            "existing_indexes": [],
            "queries": [],
        }

        cursor = collection.list_indexes()

        try:
            for index in cursor:
                report["existing_indexes"].append(
                    {
                        "name": index["name"],
                        "keys": list(index["key"].items()),
                    }
                )
        finally:
            cursor.close()

        print("Before -> after index comparison")
        print()

        for before in baseline["queries"]:
            # Reuse the exact filter, sort, offset, and limit.
            command = before["command"]

            current_total = collection.count_documents(
                command["filter"]
            )

            if current_total != before["matching_count"]:
                print(
                    "Matching counts changed since the baseline. "
                    "Stopped without saving a comparison."
                )
                return

            explanation = database.command(
                {
                    "explain": command,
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

            after = {
                "profile": before["profile"],
                "case": before["case"],
                "matching_count": current_total,
                "command": command,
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

            report["queries"].append(
                {
                    "before": before,
                    "after": after,
                }
            )

            print(
                f"{before['profile']} | {before['case']}"
            )
            print(
                "  Returned: "
                f"{before['returned']} -> "
                f"{after['returned']}"
            )
            print(
                "  Documents examined: "
                f"{before['documents_examined']:,} -> "
                f"{after['documents_examined']:,}"
            )
            print(
                "  Keys examined: "
                f"{before['keys_examined']:,} -> "
                f"{after['keys_examined']:,}"
            )
            print(
                "  Explain time: "
                f"{before['execution_time_ms']} -> "
                f"{after['execution_time_ms']} ms"
            )
            print(f"  After stages: {stages}")
            print(f"  After indexes: {indexes}")
            print()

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

        print(f"Comparison saved to: {output_path}")
        print("The original baseline was not changed.")
        print("No database changes were made.")

    except PyMongoError as error:
        print(
            "Comparison failed. Check database availability "
            "and dashboard-account credentials."
        )

        code = getattr(error, "code", None)

        if code is not None:
            print(f"MongoDB error code: {code}")

        print("Private connection details were not printed.")

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()