import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


@dataclass(frozen=True)
class Settings:
    verify_token: str
    whatsapp_access_token: str
    whatsapp_phone_number_id: str
    whatsapp_app_secret: str
    openai_api_key: str
    graph_api_version: str = "v21.0"


settings = Settings(
    verify_token=_required("VERIFY_TOKEN"),
    whatsapp_access_token=_required("WHATSAPP_ACCESS_TOKEN"),
    whatsapp_phone_number_id=_required("WHATSAPP_PHONE_NUMBER_ID"),
    whatsapp_app_secret=_required("WHATSAPP_APP_SECRET"),
    openai_api_key=_required("OPENAI_API_KEY"),
    graph_api_version=os.getenv("GRAPH_API_VERSION", "v21.0"),
)
