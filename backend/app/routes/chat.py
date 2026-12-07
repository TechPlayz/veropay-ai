from fastapi import APIRouter, Depends, HTTPException, Request

from app.config import request_settings
from app.database import get_db
from app.limits import limit_request
from app.schemas import ChatRequest, ChatResponse
from app.services.ai_service import AIProviderError, generate_chat_response
from app.services.auth_service import get_current_user
from app.services.fairness_engine import PLATFORM_ADJUSTMENTS

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request, current_user: dict = Depends(get_current_user)):
    limit_request(request, "chat", 15, 60, current_user["id"])
    if payload.use_web_search:
        raise HTTPException(422, "Web grounding is unavailable for private chat.")
    if payload.messages[-1].role != "user":
        raise HTTPException(422, "The last message must be from the user.")
    if not request_settings.get().gemini_key:
        raise HTTPException(503, "AI chat is unavailable. Ride analysis and history are still available.")

    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT platform, offered_fare, expected_fare, fairness_score "
            "FROM rides WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT 5",
            (current_user["id"],),
        ).fetchall()
    finally:
        conn.close()

    ride_context = [
        {"platform": row["platform"] if row["platform"] in PLATFORM_ADJUSTMENTS else "Other",
         "offered_fare": row["offered_fare"], "expected_fare": row["expected_fare"],
         "fairness_score": row["fairness_score"]}
        for row in rows
    ]
    try:
        answer = generate_chat_response(
            messages=[message.model_dump() for message in payload.messages],
            ride_context=ride_context,
        )
    except AIProviderError:
        raise HTTPException(502, "The AI service could not answer right now.") from None
    return ChatResponse(response=answer)
