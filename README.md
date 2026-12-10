# Delhivery Launch Film Voice Service

Central voice-generation API for the Delhivery Launch Film plugin. The API intentionally permits only two Kokoro voices:

- Sarah (US English female): `af_sarah`
- Adam (US English male): `am_adam`

## API

- `GET /health` — basic health check (no audio generation).
- `POST /v1/tts` — authenticated WAV generation.

Request JSON:

```json
{
  "text": "Your approved narration goes here.",
  "voice": "af_sarah",
  "speed": 1.0
}
```

Send `Authorization: Bearer <TTS_SERVICE_TOKEN>`. The endpoint returns `audio/wav`.

## Run with Docker

1. Copy `.env.example` to `.env` and set a long random `TTS_SERVICE_TOKEN`.
2. Run `docker compose up --build`.
3. Check `http://localhost:8000/health`.

Do not commit `.env` or expose the service publicly without HTTPS and authentication. In Azure, store the token as a Container Apps secret and inject it as `TTS_SERVICE_TOKEN`.

## Deployment notes

The Docker build downloads the Kokoro ONNX model and voice pack from the upstream `thewh1teagle/kokoro-onnx` model release. First build may take time and the image is large. Test CPU and memory requirements in a non-production Azure environment before sharing with the team. Pin and verify upstream model artifact checksums before production use.

## Licences

The upstream `kokoro-onnx` project states that its code is MIT-licensed and the Kokoro model is Apache-2.0. Verify the current upstream model/voice asset terms and company approval before commercial/public use.
