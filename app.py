import io
import os
import secrets
from functools import lru_cache

import soundfile as sf
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from kokoro_onnx import Kokoro

MODEL_PATH = os.getenv("KOKORO_MODEL_PATH", "/app/models/kokoro-v1.0.onnx")
VOICES_PATH = os.getenv("KOKORO_VOICES_PATH", "/app/models/voices-v1.0.bin")
SERVICE_TOKEN = os.getenv("TTS_SERVICE_TOKEN", "")
ALLOWED_VOICES = {"af_sarah", "am_adam"}

app = FastAPI(title="Delhivery Launch Film Voice Service", version="1.0.0")

class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=6000)
    voice: str
    speed: float = Field(default=1.0, ge=0.7, le=1.3)

@lru_cache(maxsize=1)
def get_tts():
    if not os.path.isfile(MODEL_PATH) or not os.path.isfile(VOICES_PATH):
        raise RuntimeError("Kokoro model files are missing")
    return Kokoro(MODEL_PATH, VOICES_PATH)

@app.get("/health")
def health():
    return {"status": "ok", "voices": sorted(ALLOWED_VOICES)}

@app.post("/v1/tts")
def generate_audio(payload: TTSRequest, authorization: str | None = Header(default=None)):
    if not SERVICE_TOKEN:
        raise HTTPException(status_code=503, detail="TTS_SERVICE_TOKEN is not configured")
    expected = f"Bearer {SERVICE_TOKEN}"
    if authorization is None or not secrets.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")
    if payload.voice not in ALLOWED_VOICES:
        raise HTTPException(status_code=400, detail="Only Sarah (af_sarah) and Adam (am_adam) are enabled")
    try:
        audio, sample_rate = get_tts().create(
            payload.text,
            voice=payload.voice,
            speed=payload.speed,
            lang="en-us",
        )
        buffer = io.BytesIO()
        sf.write(buffer, audio, sample_rate, format="WAV", subtype="PCM_16")
        return Response(content=buffer.getvalue(), media_type="audio/wav", headers={"Cache-Control": "no-store"})
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Voice generation failed: {type(exc).__name__}") from exc
