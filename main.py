from fastapi import FastAPI, UploadFile, File, HTTPException
import os, requests, tempfile
from typing import Optional

app = FastAPI(title="Rabar AI Core Engine")

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
SARVAM_URL = "https://api.sarvam.ai/v1/speech-to-text"  # example endpoint

# Lazy load local model only when needed
local_model = None

def load_qwen3():
    global local_model
    if local_model is None:
        from transformers import pipeline
        # Qwen3-ASR 0.6B Bangla - 4bit quantized for low memory
        local_model = pipeline(
            "automatic-speech-recognition",
            model="SayedShaun/Qwen3-ASR-0.6B-Bengali",
            device_map="auto"
        )
    return local_model

def transcribe_sarvam(audio_path: str) -> Optional[str]:
    if not SARVAM_API_KEY:
        return None
    try:
        with open(audio_path, "rb") as f:
            resp = requests.post(
                SARVAM_URL,
                headers={"Authorization": f"Bearer {SARVAM_API_KEY}"},
                files={"file": f},
                data={"model": "saarika:v2.5", "language": "bn-IN"},
                timeout=10
            )
        resp.raise_for_status()
        return resp.json().get("transcript")
    except Exception as e:
        print("Sarvam failed:", e)
        return None

def transcribe_local(audio_path: str) -> str:
    model = load_qwen3()
    result = model(audio_path)
    return result["text"]

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    # save temp
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    
    # try cloud first
    text = transcribe_sarvam(tmp_path)
    source = "sarvam"
    
    if not text:
        text = transcribe_local(tmp_path)
        source = "qwen3-local"
    
    os.unlink(tmp_path)
    return {"text": text, "engine": source}

@app.get("/")
def health():
    return {"status": "Rabar AI core running"}
