"""
bot/services/gemini_service.py
Updated: compatibility fix — added generate_response(...) method so existing
handlers that call `gemini_service.generate_response(chat_session, text)`
work without changes.

Usage examples (compatible with existing code):

    chat = await gemini_service.start_chat()
    # option A: use chat directly
    await chat.send_message_async("Привет")

    # option B: use compatibility helper used by your code
    response = await gemini_service.generate_response(chat, "Привет")

This file reads GOOGLE_API_KEY from environment/.env and falls back to the
hardcoded key if missing.
"""

import os
import logging
from dotenv import load_dotenv

import google.generativeai as genai

# load .env
load_dotenv()

logger = logging.getLogger(__name__)

# Prefer env var; fallback to provided key
API_KEY = os.getenv("GOOGLE_API_KEY") or "AIzaSyB1oBSenHECEsnwml2u90fMlA9FvSiPdos"

# Configure SDK
try:
    genai.configure(api_key=API_KEY)
except Exception:
    logger.exception("[GEMINI] genai.configure failed")

# Preferred models order
PREFERRED_MODELS = [
    "gemini-2.5-flash",
    "gemini-flash-latest",
    "gemini-2.5-pro",
    "gemini-pro-latest",
    "gemini-2.0-flash",
]


def _safe_list_models():
    try:
        return genai.list_models()
    except Exception:
        logger.exception("[GEMINI] list_models() failed")
        return []


def get_available_model():
    models = _safe_list_models()
    names = [getattr(m, "name", str(m)) for m in models]

    for pref in PREFERRED_MODELS:
        if pref in names or f"models/{pref}" in names:
            logger.info(f"[GEMINI] selected model: {pref}")
            return pref

    for n in names:
        if "gemini" in n:
            logger.info(f"[GEMINI] fallback selected model: {n}")
            return n

    logger.warning("[GEMINI] no gemini model found; using default 'gemini-flash-latest'")
    return "gemini-flash-latest"


MODEL_NAME = get_available_model()
logger.info(f"[GEMINI] using model: {MODEL_NAME}")

# Create model instance (wrapped to avoid raising at import time)
try:
    _model = genai.GenerativeModel(MODEL_NAME)
except Exception:
    logger.exception("[GEMINI] failed to create GenerativeModel; falling back to 'gemini-flash-latest'")
    try:
        _model = genai.GenerativeModel("gemini-flash-latest")
    except Exception:
        logger.exception("[GEMINI] fallback model creation also failed; _model will be None")
        _model = None


class ChatSession:
    """Light wrapper that exposes send_message_async(...) like original code expects."""

    def __init__(self, model):
        self.model = model

    async def send_message_async(self, message: str, **kwargs) -> str:
        """Send a single message and return text. Raises on errors so caller can handle/log."""
        if not self.model:
            raise RuntimeError("Gemini model is not initialized")

        try:
            response = await self.model.generate_content_async(message)

            # Common shapes: response.text
            if hasattr(response, "text") and response.text:
                return response.text

            # response.candidates
            candidates = getattr(response, "candidates", None)
            if candidates:
                cand = candidates[0]
                if hasattr(cand, "text") and cand.text:
                    return cand.text
                if hasattr(cand, "content") and cand.content:
                    return str(cand.content)
                return str(cand)

            # Some SDKs put content under .output or other fields
            for attr in ("output", "content", "result"):
                val = getattr(response, attr, None)
                if val:
                    return str(val)

            return str(response)
        except Exception:
            logger.exception("[GEMINI] send_message_async failed")
            raise


class GeminiService:
    """Singleton-like service providing start_chat(), ask(), and generate_response().

    Compatibility:
      - start_chat() -> ChatSession
      - ask(prompt) -> str
      - generate_response(chat_session, question) -> str  # matches your existing handlers
    """

    def __init__(self, model):
        self._model = model
        self.model_name = MODEL_NAME

    async def start_chat(self) -> ChatSession:
        """Return a ChatSession (async) compatible with existing code."""
        return ChatSession(self._model)

    async def ask(self, prompt: str) -> str:
        """Convenience helper: create session, send prompt, return text."""
        session = await self.start_chat()
        return await session.send_message_async(prompt)

    async def generate_response(self, chat_session, question: str) -> str:
        """Compatibility wrapper used by your handlers.

        Parameters
        ----------
        chat_session: ChatSession | any
            If ChatSession-like object with send_message_async -> it will be used.
            If None, will create a new session.
        question: str
            The user message to send.
        """
        try:
            if chat_session is None:
                # create new session
                chat_session = await self.start_chat()

            # If passed a ChatSession object, use its send_message_async
            send = getattr(chat_session, "send_message_async", None)
            if callable(send):
                return await send(question)

            # If chat_session is actually the model object, try to call generate_content_async on it
            gen = getattr(chat_session, "generate_content_async", None)
            if callable(gen):
                resp = await gen(question)
                # try to extract text
                if hasattr(resp, "text") and resp.text:
                    return resp.text
                candidates = getattr(resp, "candidates", None)
                if candidates:
                    cand = candidates[0]
                    return getattr(cand, "text", str(cand))
                return str(resp)

            # Last resort: call self.ask()
            return await self.ask(question)
        except Exception:
            logger.exception("[GEMINI] generate_response failed")
            raise


# Export singleton
gemini_service = GeminiService(_model)
