
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)

response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "system",
            "content": "You are a crypto news analysis assistant."
        },
        {
            "role": "user",
            "content": "Explain in two sentences why Bitcoin ETF inflows matter."
        }
    ],
    temperature=0.2,
    max_completion_tokens=200
)

print("\n========== GROQ API TEST ==========")
print(response.choices[0].message.content)
print("\nModel:", response.model)
