"""Private chat adapter. Vehicle OCR is local and does not use this service."""

from app.config import request_settings


def chat_with_system(system_instruction, history, message) -> str:
    import google.generativeai as genai

    settings = request_settings.get()
    genai.configure(api_key=settings.gemini_key)
    model = genai.GenerativeModel(
        model_name=settings.gemini_model,
        system_instruction=system_instruction,
        generation_config={"max_output_tokens": 1024},
    )
    response = model.start_chat(history=history).send_message(
        message, request_options={"timeout": settings.provider_timeout, "retry": None},
    )
    return (response.text or "").strip()
