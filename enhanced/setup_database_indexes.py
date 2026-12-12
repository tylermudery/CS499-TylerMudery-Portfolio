"""
Create database indexes through a separate authorized setup process.

Run:
    python setup_database_indexes.py

Uses the dashboard's configured server and target collection, but
prompts separately for setup-account credentials.

Does not change animal records or account permissions.
Does not delete existing indexes.
"""

from getpass import getpass

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import ConfigurationError, Settings


INDEX_DEFINITIONS = [
    (
        "dashboard_animal_id_stable",
        [
            ("animal_id", 1),
            ("_id", 1),
        ],
    ),
    (
        "dashboard_rescue_filter",
        [
            ("animal_type", 1),
            ("sex_upon_outcome", 1),
            ("breed", 1),
            ("age_upon_outcome_in_weeks", 1),
        ],
    ),
]


def main():
    """Create or recognize the planned indexes."""

    try:
        settings = Settings.from_environment()
    except ConfigurationError:
        print(
            "Set the dashboard's database environment variables "
            "before running this setup script."
        )
        return

    print(
        f"Target: {settings.database}.{settings.collection}"
    )
    print(
        "This operation creates indexes and uses server resources."
    )
    print(
        "Use an account authorized to create indexes on this collection."
    )
    print(
        "Your dashboard account should remain read-only."
    )
    print()

    username = input("Setup account username: ").strip()
    auth_source = input(
        "Setup account authentication database [admin]: "
    ).strip() or "admin"
    password = getpass("Setup account password: ")

    if not username or not password:
        print("Setup credentials are required. Nothing was changed.")
        return

    confirmation = input(
        "Type CREATE to create the two planned indexes: "
    ).strip()

    if confirmation != "CREATE":
        print("Cancelled. Nothing was changed.")
        return

    client = None

    try:
        client = MongoClient(
            host=settings.host,
            port=settings.port,
            username=username,
            password=password,
            authSource=auth_source,
            serverSelectionTimeoutMS=settings.timeout_ms,
            connectTimeoutMS=settings.timeout_ms,
            # Index creation can take longer than a normal query.
            socketTimeoutMS=120000,
        )

        collection = client[
            settings.database
        ][settings.collection]

        cursor = collection.list_indexes()

        try:
            existing = list(cursor)
        finally:
            cursor.close()

        for name, keys in INDEX_DEFINITIONS:
            equivalent = next(
                (
                    index
                    for index in existing
                    if list(index["key"].items()) == keys
                    and not index.get("hidden", False)
                    and not index.get("sparse", False)
                    and "partialFilterExpression" not in index
                    and "collation" not in index
                ),
                None,
            )

            if equivalent is not None:
                print(
                    f"Existing index with the planned keys: "
                    f"{equivalent['name']}"
                )
                continue

            created_name = collection.create_index(
                keys,
                name=name,
            )
            print(f"Index ready: {created_name}")

        print()
        print("Index setup completed.")
        print("No animal records or account permissions were changed.")
        print("Keep database_baseline.json unchanged.")

    except PyMongoError as error:
        print()
        print(
            "Index setup did not finish. Some indexes may already "
            "have been created."
        )

        code = getattr(error, "code", None)

        if code is not None:
            print(f"MongoDB error code: {code}")

        print(
            "Check setup-account permissions and database availability. "
            "Private connection details were not printed."
        )

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()