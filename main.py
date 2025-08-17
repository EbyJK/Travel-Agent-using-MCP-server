import os
from fastapi import FastAPI, Request
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
from fastapi.middleware.cors import CORSMiddleware
# Load environment variables
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # you can restrict to ["http://127.0.0.1:5500"] etc. later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Example travel dataset (Phase 1: Hardcoded)
DESTINATIONS = {
    "paris": {
        "best_time": "April to June or October to early November",
        "things_to_do": ["Eiffel Tower", "Louvre Museum", "Seine River Cruise"],
        "food": ["Croissants", "Escargot", "Macarons"]
    },
    "tokyo": {
        "best_time": "March to May or September to November",
        "things_to_do": ["Shinjuku Gyoen Park", "Tokyo Tower", "Akihabara"],
        "food": ["Sushi", "Ramen", "Takoyaki"]
    },
    "goa": {
        "best_time": "November to February",
        "things_to_do": ["Baga Beach", "Fort Aguada", "Night Markets"],
        "food": ["Seafood", "Bebinca", "Vindaloo"]
    }
}

class UserQuery(BaseModel):
    question: str

@app.post("/chat")
async def chat(query: UserQuery):
    user_input = query.question.lower()

    # Simple rule-based lookup first
    for city, info in DESTINATIONS.items():
        if city in user_input:
            return {
                "reply": f"Here’s some info about {city.title()}:\n"
                         f"- Best time: {info['best_time']}\n"
                         f"- Things to do: {', '.join(info['things_to_do'])}\n"
                         f"- Must-try food: {', '.join(info['food'])}"
            }

    # If no hardcoded match, ask OpenAI
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a travel assistant."},
            {"role": "user", "content": user_input}
        ]
    )

    return {"reply": response.choices[0].message.content}
