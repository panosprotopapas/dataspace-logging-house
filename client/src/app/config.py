"""Configuration module"""

from logging import getLogger
from os import getenv

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
from dotenv import load_dotenv

REQ_ENV_VARS = [
    "EDC_KEYSTORE",
    "EDC_KEYSTORE_PASSWORD",
    "MY_EDC_PARTICIPANT_ID",
    "EDC_OAUTH_TOKEN_URL",
    "LOGGING_HOUSE_SERVER_HOSTNAME",
]

logger = getLogger("app.config")


class Configuration:
    """Represents the configuration settings for the application."""

    def __init__(self):
        self.private_key = None
        self.connector_client_id = None
        self.token_url = None
        self.lhs_hostname = None

    def load(self) -> bool:
        """Loads the environment variables to the configuration object"""

        if load_dotenv():
            logger.info("Loading environment variables from .env file")

        assert self.check_environment(), "Missing required environment variables"

        self.load_envs_and_properties()

        return True

    def check_environment(self) -> bool:
        """Check if all required environment variables are set."""
        for env_var in REQ_ENV_VARS:
            if not getenv(env_var):
                logger.error("Missing environment variable: %s", env_var)
                return False

        return True

    def load_envs_and_properties(self) -> bool:
        """Load the key and cert from the keystore.p12"""

        self.connector_client_id = getenv("MY_EDC_PARTICIPANT_ID")
        self.token_url = getenv("EDC_OAUTH_TOKEN_URL")
        self.lhs_hostname = getenv("LOGGING_HOUSE_SERVER_HOSTNAME")

        keystore_path = getenv("EDC_KEYSTORE")
        keystore_pass = getenv("EDC_KEYSTORE_PASSWORD")
        with open(keystore_path, "rb") as f:
            pkcs12_data = f.read()
        private_key_obj, _, _ = pkcs12.load_key_and_certificates(
            pkcs12_data, keystore_pass.encode()
        )

        # Serialize to PEM format for PyJWT
        self.private_key = private_key_obj.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )


config = Configuration()
config.load()
