
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

print("\n========== AVAILABLE GROQ MODELS ==========")

models = client.models.list()

for model in models.data:
    print(model.id)
