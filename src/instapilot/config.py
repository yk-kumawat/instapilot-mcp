
import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load environment variables from the project root .env file
load_dotenv()


@dataclass(frozen=True)
class Settings:
    meta_app_id: str
    meta_app_secret: str
    meta_unified_login_config_id: str
    meta_redirect_uri: str
    meta_graph_api_version: str
    instagram_access_token: str
    instagram_user_id: str
    worker_api_url: str
    worker_api_secret: str
    app_env: str


def get_settings() -> Settings:
    required_variables = [
        "META_APP_ID",
        "META_APP_SECRET",
        "META_UNIFIED_LOGIN_CONFIG_ID",
        "META_REDIRECT_URI",
        "META_GRAPH_API_VERSION",
        "INSTAGRAM_ACCESS_TOKEN",
        "INSTAGRAM_USER_ID",
        "WORKER_API_URL",
        "WORKER_API_SECRET",
    ]

    missing = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise ValueError(
            f"Missing environment variables: {', '.join(missing)}"
        )

    return Settings(
        meta_app_id=os.environ["META_APP_ID"],
        meta_app_secret=os.environ["META_APP_SECRET"],
        meta_unified_login_config_id=os.environ[
            "META_UNIFIED_LOGIN_CONFIG_ID"
        ],
        meta_redirect_uri=os.environ["META_REDIRECT_URI"],
        meta_graph_api_version=os.getenv(
            "META_GRAPH_API_VERSION", "v27.0"
        ),
        instagram_access_token=os.environ["INSTAGRAM_ACCESS_TOKEN"],
        instagram_user_id=os.environ["INSTAGRAM_USER_ID"],
        worker_api_url=os.environ["WORKER_API_URL"].rstrip("/"),
        worker_api_secret=os.environ["WORKER_API_SECRET"],
        app_env=os.getenv("APP_ENV", "development"),
    )
