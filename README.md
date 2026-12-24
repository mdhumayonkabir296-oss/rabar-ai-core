# Rabar AI Core Engine

FastAPI server with automatic fallback:
- Online: Sarvam AI saarika:v2.5 (set SARVAM_API_KEY)
- Offline: Qwen3-ASR-0.6B-Bengali (local)

Includes Voice-to-Action for Tuya smart lights.

## Run
```bash
pip install -r requirements.txt
export SARVAM_API_KEY=your_key  # optional
export TUYA_ACCESS_ID=xxx
export TUYA_ACCESS_SECRET=yyy
export TUYA_DEVICE_ID=zzz
uvicorn main:app --reload --port 8000
```

## Test
```bash
curl -F "file=@sample.wav" http://localhost:8000/transcribe
```
Response includes text, engine, intent, action_executed.
