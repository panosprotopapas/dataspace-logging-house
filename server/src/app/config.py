"""Configuration module"""

from logging import getLogger
from os import getenv

import requests
from dotenv import load_dotenv

REQ_ENV_VARS = [
    "EDC_OAUTH_PROVIDER_JWKS_URL",
    "EDC_OAUTH_PROVIDER_AUDIENCE",
    "DATASPACE_ADMIN_PARTICIPANT_ID",
]

logger = getLogger("app.config")


class Configuration:
    """Represents the configuration settings for the application."""

    def __init__(self):
        self.admin_ids = None
        self.keys = None
        self.iss = None

    def load(self) -> bool:
        """Loads the environment variables to the configuration object"""

        if load_dotenv():
            logger.info("Loading environment variables from .env file")
        assert self.check_environment(), "Missing required environment variables"

        self.admin_ids = getenv("DATASPACE_ADMIN_PARTICIPANT_ID").split(",")
        print("admin_ids in config", self.admin_ids)
        self.iss = getenv("EDC_OAUTH_PROVIDER_AUDIENCE")
        self.keys = self.get_keys()

        return True

    def check_environment(self) -> bool:
        """Check if all required environment variables are set."""
        for env_var in REQ_ENV_VARS:
            if not getenv(env_var):
                logger.error("Missing environment variable: %s", env_var)
                return False

        return True

    def get_keys(self) -> dict:
        """Create a set of the public keys served by the identity management"""
        r = requests.get(url=getenv("EDC_OAUTH_PROVIDER_JWKS_URL"), timeout=30)
        r_json = r.json()
        known_keys = {key["kid"] for key in r_json["keys"]}

        return known_keys


config = Configuration()
config.load()
