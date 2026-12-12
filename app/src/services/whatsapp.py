import hashlib
import hmac
import logging
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

# WhatsApp rejects text bodies longer than this
MAX_TEXT_LENGTH = 4096


class WhatsAppHandler:

    def __init__(self, access_token: str, phone_number_id: str,
                 app_secret: str, api_version: str = "v21.0") -> None:
        self.app_secret = app_secret
        self.url = (f"https://graph.facebook.com/{api_version}/"
                    f"{phone_number_id}/messages")
        self.client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10.0,
        )

    async def close(self) -> None:
        await self.client.aclose()

    def verify_signature(self, raw_body: bytes,
                         signature_header: Optional[str]) -> bool:
        """Check Meta's X-Hub-Signature-256 header (HMAC-SHA256 of the raw body)."""
        if not signature_header or not signature_header.startswith("sha256="):
            return False

        expected = hmac.new(self.app_secret.encode(), raw_body,
                            hashlib.sha256).hexdigest()
        received = signature_header[len("sha256="):]
        return hmac.compare_digest(expected, received)

    def extract_message(self, payload: dict) -> Optional[dict]:
        try:
            data = payload["entry"][0]["changes"][0]["value"]
            messages = data.get("messages")

            if not messages:
                return None

            message = messages[0]
            if message["type"] != "text":
                return None

            return {
                "id": message["id"],
                "phone_number": message["from"],
                "message": message["text"]["body"]
            }

        except (KeyError, IndexError, TypeError):
            return None

    async def send_message(self, to: str, text: str) -> None:
        body = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text[:MAX_TEXT_LENGTH]},
        }
        response = await self.client.post(self.url, json=body)
        if response.is_error:
            logger.error("WhatsApp send failed: %s %s",
                         response.status_code, response.text)
            response.raise_for_status()
