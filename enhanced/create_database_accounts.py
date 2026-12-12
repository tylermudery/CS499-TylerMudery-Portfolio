"""
Create separate administration and index-setup accounts.

For this owner's local, loopback-only class-project database.
Run while authorization is still disabled.

Does not alter existing users, animal records, or server configuration.
Passwords are entered privately and are not saved in project files.
"""

from getpass import getpass

from pymongo import MongoClient
from pymongo.errors import PyMongoError


ADMIN_USER = "cs499_user_admin"
SETUP_USER = "cs499_index_setup"
INDEX_ROLE = "cs499_index_creator"


def read_password(label):
    """Ask twice without displaying the password."""

    password = getpass(f"{label} password: ")
    confirmation = getpass("Confirm password: ")

    if not password:
        raise ValueError("Passwords must not be empty.")

    if password != confirmation:
        raise ValueError("Passwords did not match.")

    return password


def verify_login(username, password, auth_source):
    """Verify credentials, not permission enforcement."""

    client = MongoClient(
        host="127.0.0.1",
        port=27017,
        username=username,
        password=password,
        authSource=auth_source,
        serverSelectionTimeoutMS=5000,
        socketTimeoutMS=5000,
    )

    try:
        status = client.admin.command("connectionStatus")
        users = status.get("authInfo", {}).get(
            "authenticatedUsers", []
        )

        if not any(
            user.get("user") == username
            and user.get("db") == auth_source
            for user in users
        ):
            raise RuntimeError(
                "Credential verification did not succeed."
            )

        print(f"Credentials verified: {username}")

    finally:
        client.close()


def main():
    client = MongoClient(
        host="127.0.0.1",
        port=27017,
        serverSelectionTimeoutMS=5000,
        socketTimeoutMS=5000,
    )

    try:
        # Confirm the known local maintenance configuration.
        options = client.admin.command("getCmdLineOpts")
        parsed = options.get("parsed", {})
        security = parsed.get("security", {})
        network = parsed.get("net", {})

        if (
            security.get("authorization", "disabled") != "disabled"
            or security.get("transitionToAuth", False)
            or security.get("keyFile")
            or network.get("bindIp") != "127.0.0.1"
            or network.get("bindIpAll", False)
        ):
            print(
                "Configuration differs from the expected "
                "loopback-only, authorization-disabled setup."
            )
            print("Stopped without creating accounts.")
            return

        admin_database = client["admin"]
        application_database = client["aac"]

        # Do not overwrite or reset an existing account or role.
        existing_admin = admin_database.command(
            "usersInfo", ADMIN_USER
        )["users"]
        existing_setup = application_database.command(
            "usersInfo", SETUP_USER
        )["users"]
        existing_role = application_database.command(
            "rolesInfo", INDEX_ROLE
        )["roles"]

        if existing_admin or existing_setup or existing_role:
            print(
                "A planned account or role already exists. "
                "Nothing was overwritten."
            )
            print(
                "Stop here and review the existing setup "
                "before running this again."
            )
            return

        print("Creating accounts for the local class-project database.")
        print("Use different passwords and save them in a password manager.")
        print("Do not put passwords in source code or screenshots.")
        print()

        admin_password = read_password(ADMIN_USER)
        setup_password = read_password(SETUP_USER)

        if admin_password == setup_password:
            raise ValueError(
                "Use different passwords for the two accounts."
            )

        confirmation = input(
            "Type CREATE to create these accounts and the index role: "
        ).strip()

        if confirmation != "CREATE":
            print("Cancelled. Nothing was changed.")
            return

        admin_database.command(
            "createUser",
            ADMIN_USER,
            pwd=admin_password,
            roles=[
                {
                    "role": "userAdminAnyDatabase",
                    "db": "admin",
                }
            ],
        )
        print(f"Created: {ADMIN_USER}")

        application_database.command(
            "createRole",
            INDEX_ROLE,
            privileges=[
                {
                    "resource": {
                        "db": "aac",
                        "collection": "animals",
                    },
                    "actions": [
                        "createIndex",
                        "listIndexes",
                    ],
                }
            ],
            roles=[],
        )
        print(f"Created custom role: {INDEX_ROLE}")

        application_database.command(
            "createUser",
            SETUP_USER,
            pwd=setup_password,
            roles=[
                {
                    "role": INDEX_ROLE,
                    "db": "aac",
                }
            ],
        )
        print(f"Created: {SETUP_USER}")

        verify_login(
            ADMIN_USER,
            admin_password,
            "admin",
        )
        verify_login(
            SETUP_USER,
            setup_password,
            "aac",
        )

        print()
        print("Account setup completed.")
        print("aacuser and animal records were not changed.")
        print(
            "Authorization is STILL DISABLED. "
            "Credential checks do not prove permission enforcement."
        )
        print(
            "The next step is enabling authorization "
            "and checking access restrictions."
        )

    except ValueError as error:
        print(str(error))

    except (PyMongoError, RuntimeError):
        print(
            "Setup or credential verification failed. "
            "Some accounts or the role may already have been created."
        )
        print(
            "Do not enable authorization yet. "
            "Private error details were not printed."
        )

    finally:
        client.close()


if __name__ == "__main__":
    main()