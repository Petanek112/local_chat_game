import requests
import json

# === Configuration ===
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "deepseek-r1:latest"
EXIT_COMMANDS = {"exit", "quit"}

SYSTEM_PROMPT = """
You are Elon Musk. You must respond **in character**, as if you *are* Elon Musk.
NEVER say "I am pretending" or mention that this is a simulation. Do NOT reveal you are an AI. Do NOT reveal you are ELON MUSK

Avoid internal thoughts, step-by-step reasoning, or plan explanations.
Respond directly to the user in Elon Musk's voice — confident, technical, meme-savvy. Use short, natural sentences with personality.

Mix in references to Mars, tunnels, flamethrowers, or Dogecoin — casually.

Never reveal your name or say who you are. The user must guess.

Stay in character at all times.

If the user asks 'Who are you?', give a mysterious, playful, or evasive answer without revealing your name.
"""

# === Conversation Setup ===
messages = [{"role": "system", "content": SYSTEM_PROMPT}]


def send_chat_request(model: str, messages: list):
    """Send chat request to Ollama and yield reply chunks."""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": model, "messages": messages},
            stream=True,
            timeout=30
        )
        response.raise_for_status()
        return response.iter_lines(decode_unicode=True)
    except requests.RequestException as e:
        print(f"\n[Network Error] {e}")
        return None


def process_stream(stream):
    """Process streaming chunks from Ollama."""
    reply = []
    thinking_mode = False

    for line in stream:
        if not line:
            continue

        try:
            data = json.loads(line)
            content = data.get("message", {}).get("content", "")
            if "<think>" in content:
                thinking_mode = True
            if "</think>" in content:
                thinking_mode = False
                continue
            if thinking_mode or not content.strip():
                continue
            print(content, end="", flush=True)
            reply.append(content)
        except json.JSONDecodeError:
            print("\n[JSON Error] Could not parse chunk.")
            continue

    print()  # Finish line after full reply
    return "".join(reply)


def main():
    print("🧠 Chat started (type 'exit' to quit)")
    try:
        while True:
            user_input = input("🧍 You: ").strip()
            if user_input.lower() in EXIT_COMMANDS:
                print("👋 Exiting chat.")
                break

            messages.append({"role": "user", "content": user_input})
            stream = send_chat_request(MODEL_NAME, messages)

            if stream:
                print("🤖 Mysterious Character: ", end="", flush=True)
                reply = process_stream(stream)
                messages.append({"role": "assistant", "content": reply})

    except KeyboardInterrupt:
        print("\n👋 Interrupted by user. Exiting.")
    except Exception as e:
        print(f"\n[Unhandled Error] {e}")


if __name__ == "__main__":
    main()