
import os
import json
import requests

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# Initialize Llama through Groq
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

SERPAPI_KEY = os.getenv("SERPAPI_KEY")


def llama(messages):
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3
    )

    return response.choices[0].message.content


# Step 1: Let Llama understand the question
def analyze_question(user_input):

    prompt = f"""
    Analyze the user's question.

    Decide whether internet search is required.

    Return ONLY valid JSON:
    {{
        "search_required": true,
        "search_query": "optimized search query"
    }}

    If the question does not require current information,
    set search_required to false and search_query to "".

    User question: {user_input}
    """

    result = llama([
        {"role": "user", "content": prompt}
    ])

    return json.loads(result)


# Step 2: Search Google using SerpAPI
def google_search(query):

    url = "https://serpapi.com/search.json"

    params = {
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": 5
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    results = []

    for item in data.get("organic_results", []):
        results.append({
            "title": item.get("title", ""),
            "snippet": item.get("snippet", ""),
            "link": item.get("link", "")
        })

    return results


# Step 3: Generate final answer
def jarvic(user_input):

    print("\nJARVIC is analyzing...")

    analysis = analyze_question(user_input)

    if analysis["search_required"]:
        query = analysis["search_query"]

        print("Searching Google:", query)

        results = google_search(query)

        if not results:
            return "I couldn't find useful search results."

        context = json.dumps(results, ensure_ascii=False)

        messages = [
            {
                "role": "system",
                "content": """
                You are JARVIC, an intelligent AI assistant.

                Answer naturally and clearly.
                Use the provided search results for current facts.
                Do not invent information.
                If sources disagree, explain the uncertainty.
                Include relevant source links in your answer.
                """
            },
            {
                "role": "user",
                "content": f"""
                User question:
                {user_input}

                Google search results:
                {context}

                Analyze these results and answer the question.
                """
            }
        ]

        return llama(messages)

    else:
        return llama([
            {
                "role": "system",
                "content": "You are JARVIC, a helpful and conversational AI assistant."
            },
            {
                "role": "user",
                "content": user_input
            }
        ])


# Step 4: Run JARVIC
if __name__ == "__main__":

    print("JARVIC AI ONLINE")
    print("Type 'exit' to stop.")

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("JARVIC: Goodbye!")
            break

        if not user_input:
            continue

        try:
            answer = jarvic(user_input)
            print("\nJARVIC:", answer)

        except Exception as error:
            print("JARVIC ERROR:", error)
