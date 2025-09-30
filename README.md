# AI Character Chatbot

This is a **FastAPI-based AI chatbot** that runs on top of **Ollama** with a local LLM model (e.g., `deepseek-r1` or `gemma3`).  
The chatbot allows users to talk to different **characters** defined in a YAML file. Each character has its own **system prompt**, so the model takes on a unique personality during the conversation.

The app supports **session-based memory**, so each user can hold a contextual conversation with their character, and messages are streamed in real-time to the frontend for a natural chat-like feel.

---

## ✨ Features

- 🧑‍🎭 **Character system**
    
    - Characters and their prompts are defined in `character_prompts.yaml`.
        
    - On reset, a random new character is assigned.
        
- 💬 **Chat with memory**
    
    - Conversation history is stored in the session (`request.session`) via `SessionMiddleware`.
        
    - Messages are tagged (`[previous-topic]` vs `[current-question]`) to help the model focus.
        
- ⚡ **Streaming responses**
    
    - Uses `StreamingResponse` to send model output as it’s generated.
        
    - Feels like a live typing chatbot.
        
- 🎨 **Frontend with Jinja2**
    
    - Simple HTML/CSS frontend served with Jinja2 templates.
        
    - Modal window for guessing the character’s identity.
        
- 🔄 **Reset & Guess**
    
    - `/reset` → start a new chat with a random character.
        
    - `/guess` → guess which character you’re chatting with.
        

---

## 🛠️ Tech Stack

- **FastAPI** → main API framework
    
- **Uvicorn** → ASGI server
    
- **Jinja2** → HTML templating
    
- **Requests** → calls Ollama API
    
- **YAML** → defines character prompts
    
- **Ollama** → local LLM backend
    

---

## 🚀 Getting Started

### 1. Install Dependencies

`pip install fastapi uvicorn jinja2 requests pyyaml`

### 2. Run Ollama

Install Ollama, then pull and run your model:

`ollama pull deepseek-r1:latest ollama run deepseek-r1:latest`

Ollama exposes its API on:

`http://127.0.0.1:11434`

### 3. Run FastAPI

Start the app with:

`uvicorn main:app --reload`

Visit [http://localhost:8000](http://localhost:8000) in your browser.
