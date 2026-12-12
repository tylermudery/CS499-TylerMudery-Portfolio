"""
Standalone entry point for the Grazioso Salvare Rescue Dashboard.

Run from the enhanced directory:
    python app.py
"""

import logging

from dash import Dash

from callbacks import register_callbacks
from config import ConfigurationError, Settings
from layout import build_layout
from repository import AnimalRepository, DatabaseAccessError
from service import RescueService


logger = logging.getLogger(__name__)


def create_app(
    settings: Settings,
    service: RescueService,
) -> Dash:
    """
    Assemble the dashboard without creating a database connection.

    Supplying the service explicitly also allows tests to use a
    simulated repository.
    """

    app = Dash(__name__)
    app.title = "Grazioso Salvare Rescue Dashboard"

    app.layout = build_layout(settings)
    register_callbacks(app, service)

    return app


def main() -> int:
    """Load configuration, check MongoDB, and run the dashboard."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s:%(name)s:%(message)s",
    )

    try:
        settings = Settings.from_environment()

    except ConfigurationError as error:
        logger.error("Configuration error: %s", error)
        return 1

    repository = None

    try:
        repository = AnimalRepository(settings)
        repository.check_connection()

        service = RescueService(repository)
        app = create_app(settings, service)

        logger.info(
            "Dashboard available at http://127.0.0.1:%s",
            settings.dashboard_port,
        )

        # Bind locally and disable the development debugger.
        app.run(
            host="127.0.0.1",
            port=settings.dashboard_port,
            debug=False,
        )

    except DatabaseAccessError as error:
        logger.error("%s", error)
        return 1

    except KeyboardInterrupt:
        logger.info("Dashboard stopped.")

    finally:
        if repository is not None:
            repository.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())