"""
Configuration for the Grazioso Salvare Rescue Dashboard.

Settings are loaded from environment variables rather than embedding
database credentials in source code.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Optional


class ConfigurationError(ValueError):
    """Raised when application settings are missing or invalid."""


@dataclass(frozen=True)
class Settings:
    """Validated settings used by the application."""

    username: str
    password: str = field(repr=False)

    host: str = "localhost"
    port: int = 27017

    database: str = "aac"
    collection: str = "animals"
    auth_source: str = "admin"

    timeout_ms: int = 5000

    dashboard_port: int = 8050
    page_size: int = 6

    logo_path: Path = (
        Path(__file__).resolve().parent / "GraziosoSalvareLogo.png"
    )

    @classmethod
    def from_environment(
        cls,
        environment: Optional[Mapping[str, str]] = None,
    ) -> "Settings":
        """
        Load and validate settings.

        The optional environment argument allows tests to supply
        configuration without changing the operating system environment.
        """

        source = os.environ if environment is None else environment

        username = source.get("AAC_USERNAME", "").strip()
        password = source.get("AAC_PASSWORD", "")

        if not username or not password:
            raise ConfigurationError(
                "AAC_USERNAME and AAC_PASSWORD must be configured."
            )

        def read_text(name: str, default: str) -> str:
            """Read a required, nonempty text setting."""

            value = source.get(name, default).strip()

            if not value:
                raise ConfigurationError(
                    f"{name} must not be empty."
                )

            return value

        def read_positive_integer(
            name: str,
            default: int,
            maximum: Optional[int] = None,
        ) -> int:
            """Read an integer and enforce its supported range."""

            raw_value = source.get(name, str(default))

            try:
                value = int(raw_value)
            except (TypeError, ValueError) as error:
                raise ConfigurationError(
                    f"{name} must be an integer."
                ) from error

            if value < 1:
                raise ConfigurationError(
                    f"{name} must be greater than zero."
                )

            if maximum is not None and value > maximum:
                raise ConfigurationError(
                    f"{name} must not exceed {maximum}."
                )

            return value

        default_logo = (
            Path(__file__).resolve().parent
            / "GraziosoSalvareLogo.png"
        )

        configured_logo = source.get(
            "DASH_LOGO_PATH",
            str(default_logo),
        ).strip()

        if not configured_logo:
            raise ConfigurationError(
                "DASH_LOGO_PATH must not be empty."
            )

        return cls(
            username=username,
            password=password,
            host=read_text("AAC_HOST", "localhost"),
            port=read_positive_integer(
                "AAC_PORT",
                27017,
                maximum=65535,
            ),
            database=read_text("AAC_DATABASE", "aac"),
            collection=read_text("AAC_COLLECTION", "animals"),
            auth_source=read_text("AAC_AUTH_SOURCE", "admin"),
            timeout_ms=read_positive_integer(
                "AAC_TIMEOUT_MS",
                5000,
            ),
            dashboard_port=read_positive_integer(
                "DASH_PORT",
                8050,
                maximum=65535,
            ),
            page_size=read_positive_integer(
                "DASH_PAGE_SIZE",
                6,
                maximum=100,
            ),
            logo_path=Path(configured_logo),
        )