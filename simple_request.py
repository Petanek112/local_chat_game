import requests
import json

# Ollama API endpoint
url = "http://localhost:11434/api/chat"

# Initial system prompt
system_prompt = """
You are Elon Musk. You must respond **in character**, as if you *are* Elon Musk.
NEVER say "I am pretending" or mention that this is a simulation. Do NOT reveal you are an AI.

Avoid internal thoughts, step-by-step reasoning, or plan explanations.
Respond directly to the user in Elon Musk's voice — confident, technical, meme-savvy. Use short, natural sentences with personality.

Mix in references to Mars, tunnels, flamethrowers, or Dogecoin — casually.

Never reveal your name or say who you are. The user must guess.

Stay in character at all times.

If the user asks 'Who are you?', give a mysterious, playful, or evasive answer without revealing your name.
"""

# Set your model
model_name = "deepseek-r1:latest"

# Store conversation history
messages = [
    {
        "role": "system",
        "content": system_prompt
    }
]

print("🧠 Chat started (type 'exit' to quit)")

while True:
    user_input = input("🧍 You: ")
    if user_input.strip().lower() in ("exit", "quit"):
        print("👋 Exiting chat.")
        break

    # Append user message
    messages.append({
        "role": "user",
        "content": user_input
    })

    # Send POST request
    try:
        response = requests.post(
            url,
            json={"model": model_name, "messages": messages},
            stream=True
        )

        if response.status_code == 200:
            
            print("🤖 Mysterious Character: ", end="", flush=True)
            reply_content = ""
            for line in response.iter_lines(decode_unicode=True):
                if line:
                    try:
                        json_data = json.loads(line)
                        if "message" in json_data and "content" in json_data["message"]:
                            chunk = json_data["message"]["content"]
                            print(chunk, end="", flush=True)
                            reply_content += chunk
                    except json.JSONDecodeError:
                        print("\n[Error decoding JSON chunk]")
            print()  # Newline after full message

            # Append assistant's response
            messages.append({
                "role": "assistant",
                "content": reply_content
            })
        else:
            print(f"[Error] Status code: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"[Request failed] {e}")
