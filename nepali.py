
import os
import uuid

from dotenv import load_dotenv
from groq import Groq
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from collections import defaultdict

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")

client = Groq(api_key=API_KEY)

# FastAPI application
app = FastAPI(
    title="JARVIC AI",
    description="Multilingual Nepali and English AI Assistant"
)

# Conversation memory
sessions = defaultdict(list)

SYSTEM_PROMPT = """
You are JARVIC, a smart, friendly and intelligent AI assistant.

YOUR MAIN TASK:
Understand the user's message and respond naturally.

LANGUAGE DETECTION RULES:

1. English input:
   Reply in natural English.

2. Nepali written in Devanagari:
   Reply in Nepali Devanagari.

3. Nepali written in English letters (Romanized Nepali):
   Reply in Romanized Nepali.

4. Mixed Nepali and English:
   Reply naturally using the same mixed language style.

IMPORTANT:
- Never convert Romanized Nepali into Devanagari.
- Never convert Devanagari Nepali into Romanized Nepali.
- Never force English when the user speaks Nepali.
- Understand informal Nepali, spelling mistakes and slang.
- Do not translate the user's message unnecessarily.
- Keep answers short, clear and conversational.
- Do not generate unnecessary explanations.
- Do not invent information.

EXAMPLES:

User: Timro naam ke ho?
Assistant: Mero naam JARVIC ho.

User: Timi kasto chau?
Assistant: Ma ekdam thik chu.

User: Khana khayau?
Assistant: Ma AI ho, khana khadina!

User: What is your name?
Assistant: My name is JARVIC.

User: नमस्ते, तिम्रो नाम के हो?
Assistant: नमस्ते! मेरो नाम JARVIC हो।

User: Fan banda gara.
Assistant: Huncha, fan banda gardai chu.

Always follow the user's language and writing style.
"""


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


# Shared AI response function
def get_response(user_message, session_id):

    history = sessions[session_id][-10:]

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_message
    })

    completion = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.4,
        max_tokens=300
    )

    reply = completion.choices[0].message.content

    if not reply:
        raise ValueError("Empty AI response")

    sessions[session_id].extend([
        {
            "role": "user",
            "content": user_message
        },
        {
            "role": "assistant",
            "content": reply
        }
    ])

    sessions[session_id] = sessions[session_id][-10:]

    return reply


# Home endpoint
@app.get("/")
def home():
    return {
        "success": True,
        "assistant": "JARVIC",
        "status": "online"
    }


# Health endpoint
@app.get("/health")
def health():
    return {"status": "healthy"}


# Chat API endpoint
@app.post("/chat")
def chat(request: ChatRequest):

    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    session_id = request.session_id or str(uuid.uuid4())

    try:
        reply = get_response(user_message, session_id)

        return {
            "success": True,
            "assistant": "JARVIC",
            "response": reply,
            "session_id": session_id
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"JARVIC AI error: {str(error)}"
        )


# Terminal mode
def terminal_mode():

    session_id = str(uuid.uuid4())

    print("\n================================")
    print("       JARVIC AI ONLINE")
    print("================================")
    print("Type 'exit' to stop.\n")

    while True:

        try:
            inp = input("You: ").strip()

            if inp.lower() in ["exit", "quit", "bye"]:
                print("JARVIC: Goodbye!")
                break

            if not inp:
                continue

            reply = get_response(inp, session_id)

            print("JARVIC:", reply)
            print()

        except KeyboardInterrupt:
            print("\nJARVIC: Goodbye!")
            break

        except Exception as error:
            print("JARVIC Error:", error)


# Run application
if __name__ == "__main__":
    terminal_mode()
