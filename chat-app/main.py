from fastapi import FastAPI, Request # type: ignore
from fastapi.responses import HTMLResponse, StreamingResponse # type: ignore
from fastapi.staticfiles import StaticFiles # type: ignore
from fastapi.templating import Jinja2Templates # type: ignore
import requests
import json

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "deepseek-r1:latest"

SYSTEM_PROMPT = """
You are Elon Musk. You must respond **in character**, as if you *are* Elon Musk.
NEVER say "I am pretending" or mention that this is a simulation. Do NOT reveal you are an AI.

Avoid internal thoughts, step-by-step reasoning, or plan explanations.
Respond directly to the user in Elon Musk's voice — confident, technical, meme-savvy. Use short, natural sentences with personality.

Mix in references to Mars, tunnels, flamethrowers, or Dogecoin — casually.

Never reveal your name or say who you are. The user must guess.

Stay in character at all times.

If the user asks 'Who are you?', give a mysterious, playful, or evasive answer without revealing your name.
"""

messages = [{"role": "system", "content": SYSTEM_PROMPT}]


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/chat")
async def chat_stream(request: Request):
    data = await request.json()
    user_message = data.get("message", "")
    messages.append({"role": "user", "content": user_message})

    def event_generator():
        reply = ""
        thinking = False
        with requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": True
        }, stream=True) as r:
            for line in r.iter_lines(decode_unicode=True):
                if not line:
                    continue
                try:
                    chunk = json.loads(line)
                    content = chunk.get("message", {}).get("content", "")
                    if "<think>" in content:
                        thinking = True
                    elif "</think>" in content:
                        thinking = False
                        continue
                    elif thinking or not content.strip():
                        continue
                    reply += content
                    # ✅ Yield a plain text line (required by StreamingResponse)
                    yield content
                except Exception:
                    yield "[Error decoding chunk]\n"
        messages.append({"role": "assistant", "content": reply})

    return StreamingResponse(event_generator(), media_type="text/plain")

