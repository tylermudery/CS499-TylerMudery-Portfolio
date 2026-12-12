"""
Inspect running MongoDB security settings without credentials.

Does not modify configuration, accounts, indexes, or records.
Prints only selected settings, not the full startup configuration.
"""

from pymongo import MongoClient
from pymongo.errors import OperationFailure, PyMongoError


def main():
    client = MongoClient(
        host="127.0.0.1",
        port=27017,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
        socketTimeoutMS=5000,
    )

    try:
        result = client.admin.command("getCmdLineOpts")
        parsed = result.get("parsed", {})
        security = parsed.get("security", {})
        network = parsed.get("net", {})

        print("Running MongoDB settings:")
        print(
            "Authorization:",
            security.get("authorization", "disabled (default)"),
        )
        print(
            "Transition to auth:",
            security.get("transitionToAuth", False),
        )
        print(
            "Bind IP:",
            network.get("bindIp", "not explicitly reported"),
        )
        print(
            "Bind all interfaces:",
            network.get("bindIpAll", False),
        )
        print()
        print(
            "The inspection command succeeded without credentials."
        )
        print("No changes were made.")

    except OperationFailure as error:
        print(
            "The server refused the inspection command."
        )
        print(f"MongoDB error code: {error.code}")
        print("No changes were made.")

    except PyMongoError:
        print("Could not connect to the local MongoDB server.")
        print("No changes were made.")

    finally:
        client.close()


if __name__ == "__main__":
    main()