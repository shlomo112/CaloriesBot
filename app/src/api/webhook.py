import json
import logging
from collections import OrderedDict

from fastapi import (APIRouter, BackgroundTasks, Depends, Query, Request,
                     Response)
from fastapi.responses import PlainTextResponse

from ..config import settings
from ..dependencies import get_calories_service, get_whatsapp_handler
from ..services.calories_service import CaloriesService
from ..services.whatsapp import WhatsAppHandler

logger = logging.getLogger(__name__)

router = APIRouter()

# Meta can deliver the same message more than once. Remember recent message ids
# so each one is processed only once. In-memory: fine for a single worker; move
# to the database later.
_MAX_SEEN_IDS = 1000
_seen_message_ids: "OrderedDict[str, None]" = OrderedDict()


def _already_seen(message_id: str) -> bool:
    if message_id in _seen_message_ids:
        return True
    _seen_message_ids[message_id] = None
    if len(_seen_message_ids) > _MAX_SEEN_IDS:
        _seen_message_ids.popitem(last=False)
    return False


@router.get("/webhook")
async def verify_webhook(hub_mode: str = Query(alias="hub.mode"),
                         hub_verify_token: str = Query(
                             alias="hub.verify_token"),
                         hub_challenge: str = Query(alias="hub.challenge")
                         ):
    """Called by Meta when you click 'Verify and save' in the Meta dashboard."""

    if hub_mode == "subscribe" and hub_verify_token == settings.verify_token:
        return PlainTextResponse(content=hub_challenge)

    return PlainTextResponse(content="Forbidden", status_code=403)


async def handle_message(phone: str, text: str,
                         calories_service: CaloriesService,
                         whatsapp: WhatsAppHandler) -> None:
    """Runs after the 200 has been returned to Meta."""
    try:
        reply = await calories_service.process(phone=phone, text=text)
        await whatsapp.send_message(to=phone, text=reply)
    except Exception:
        logger.exception("Failed to handle incoming message")


@router.post("/webhook")
async def receive_message(
    request: Request,
    background_tasks: BackgroundTasks,
    whatsapp: WhatsAppHandler = Depends(get_whatsapp_handler),
    calories_service: CaloriesService = Depends(get_calories_service),
):
    """Called by Meta whenever a WhatsApp event occurs."""

    raw_body = await request.body()
    if not whatsapp.verify_signature(
            raw_body, request.headers.get("X-Hub-Signature-256")):
        logger.warning("Rejected webhook call with invalid signature")
        return Response(status_code=403)

    try:
        payload = json.loads(raw_body)
    except ValueError:
        return Response(status_code=400)

    message = whatsapp.extract_message(payload)

    if message and not _already_seen(message["id"]):
        background_tasks.add_task(
            handle_message,
            phone=message["phone_number"],
            text=message["message"],
            calories_service=calories_service,
            whatsapp=whatsapp,
        )

    # Always answer fast so Meta doesn't retry the delivery
    return Response(status_code=200)
