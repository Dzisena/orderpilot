import logging
from logging.config import dictConfig


def setup_logging(level: str = "INFO") -> None:
    log_level = level.upper()

    if log_level not in logging.getLevelNamesMapping():
        raise ValueError(f"Unsupported log level: {level}")

    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": (
                        "%(asctime)s | %(levelname)s | "
                        "%(name)s | %(message)s"
                    )
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                    "level": log_level,
                }
            },
            "root": {
                "handlers": ["console"],
                "level": log_level,
            },
        }
    )
