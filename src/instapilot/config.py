
import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Load environment variables from the project root .env file
load_dotenv()


@dataclass(frozen=True)
class Settings:
    meta_app_id: str
    meta_app_secret: str
    meta_redirect_uri: str
    meta_graph_api_version: str
    instagram_access_token: str
    instagram_user_id: str
    app_env: str


def get_settings() -> Settings:
    required_variables = [
        "META_APP_ID",
        "META_APP_SECRET",
        "META_REDIRECT_URI",
        "META_GRAPH_API_VERSION",
        "INSTAGRAM_ACCESS_TOKEN",
        "INSTAGRAM_USER_ID",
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
        meta_redirect_uri=os.environ["META_REDIRECT_URI"],
        meta_graph_api_version=os.getenv(
            "META_GRAPH_API_VERSION", "v27.0"
        ),
        instagram_access_token=os.environ["INSTAGRAM_ACCESS_TOKEN"],
        instagram_user_id=os.environ["INSTAGRAM_USER_ID"],
        app_env=os.getenv("APP_ENV", "development"),
    )
