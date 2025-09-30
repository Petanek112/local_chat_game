from fastapi import FastAPI, Request # type: ignore
from fastapi.responses import HTMLResponse, StreamingResponse # type: ignore
from fastapi.staticfiles import StaticFiles # type: ignore
from fastapi.templating import Jinja2Templates # type: ignore
from starlette.middleware.sessions import SessionMiddleware # type: ignore
import random
import requests
import json
import yaml

with open("character_prompts.yaml", "r", encoding="utf-8") as f:
    CHARACTER_PROMPT_DICT = yaml.safe_load(f)

NUMBER_OF_CHARACTERS = len(CHARACTER_PROMPT_DICT)
YOUR_SECRET_COOKIE_KEY = "14725836978945612359" # I knowingly have this hardcoded

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma3:latest"

app = FastAPI()

# Serve static files and enable sessions
app.mount("/static", StaticFiles(directory="static"), name="static")
app.add_middleware(SessionMiddleware, secret_key=YOUR_SECRET_COOKIE_KEY)
templates = Jinja2Templates(directory="templates")


# --- Character helpers ---
def get_active_character(session):
    return session.get("character_key")

def set_active_character(session):
    """Pick a new random character and reset messages with its system prompt"""
    key = random.choice(list(CHARACTER_PROMPT_DICT.keys()))
    session["character_key"] = key
    session["messages"] = [
        {"role": "system", "content": CHARACTER_PROMPT_DICT[key]["prompt"]}
    ]
    return key


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/chat")
async def chat_stream(request: Request) -> StreamingResponse:
    data = await request.json()
    user_message = data.get("message", "")

    session = request.session
    
    # Initialize if new
    if "messages" not in session or "character_key" not in session:
        set_active_character(session)

    # Add user message
    session["messages"].append({"role": "user", "content": user_message})

    # Build conversation with tagging
    messages = build_tagged_messages(session["messages"])
    print(messages)
    print("-------------------------------\n")
    def stream_response():
        reply = ""

        with requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": 0.7,  # Randomnes
                "num_predict": 128,  # ~100 words
                "top_p": 0.5
            }
        }, stream=True) as r: # Open a streamed HTTP request
            for line in r.iter_lines(decode_unicode=True):
                if not line:
                    continue
                chunk = json.loads(line)
                content = chunk.get("message", {}).get("content", "")
                if content:
                    reply += content
                    yield content # Generator syntax Send chunk to client immediately
            # I Cannot Append anything here to session["messages"]
    return StreamingResponse(stream_response(), media_type="text/plain")

@app.post("/reset")
async def reset_chat(request: Request):
    key = set_active_character(request.session)
    return {"message": f"Chat reset. New character is {CHARACTER_PROMPT_DICT[key]['name']}"}


@app.post("/guess")
async def guess_chat(request: Request):
    data = await request.json()
    user_guess = data.get("guess", "").strip()

    key = get_active_character(request.session)
    answer = CHARACTER_PROMPT_DICT[key]["name"]

    if user_guess.lower() == answer.lower():
        return {"message": "✅ Correct!"}
    else:
        return {"message": "❌ False, try again!"}


# --- Conversation builder ---
def build_tagged_messages(session_messages):
    messages = []

    for i, msg in enumerate(session_messages):
        if msg["role"] == "system":
            # always include system prompt
            messages.append(msg)
        elif msg["role"] == "user":
            if i == len(session_messages) - 1:
                tagged = "[current-question] " + msg["content"]
            else:
                tagged = "[previous-topic] " + msg["content"]
            messages.append({"role": "user", "content": tagged})
        elif msg["role"] == "assistant":
            print("Leaving Assistant unchanged")
            # keep assistant replies unmodified
            messages.append(msg)

    return messages
