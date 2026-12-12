"""
Display the current account's assigned roles.

Does not change records, indexes, users, or permissions.
Does not print passwords.
"""

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import ConfigurationError, Settings


def main():
    client = None

    try:
        settings = Settings.from_environment()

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

        status = client.admin.command(
            {"connectionStatus": 1}
        )

        roles = status.get("authInfo", {}).get(
            "authenticatedUserRoles", []
        )

        print("Current account's assigned roles:")

        for role in roles:
            print(
                f"  Role: {role['role']} | "
                f"Database: {role['db']}"
            )

        if not roles:
            print("  No assigned roles were reported.")

        print()
        print("No database changes were made.")

    except ConfigurationError:
        print(
            "Set the same environment variables used "
            "to start the dashboard, then retry."
        )

    except PyMongoError:
        print(
            "Could not inspect account roles. "
            "Check the database connection and configuration."
        )

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()