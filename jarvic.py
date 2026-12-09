
import os
import json
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

load_dotenv()

groq = Groq(api_key=os.getenv("GROQ_API_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def ask_llama(messages, tokens=180):
    response = groq.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=tokens
    )
    return response.choices[0].message.content


def understand_question(question):

    result = groq.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
                Decide whether the question needs live internet search.

                Search for latest, current, today's, recent,
                live prices, news, events and changing facts.

                Do not search for greetings, basic knowledge,
                explanations or normal conversations.

                Return JSON only:
                {"search": true, "query": "search query"}
                or
                {"search": false, "query": ""}
                """
            },
            {"role": "user", "content": question}
        ],
        response_format={"type": "json_object"},
        temperature=0,
        max_tokens=100
    )

    return json.loads(result.choices[0].message.content)


def web_search(query):

    data = tavily.search(
        query=query,
        search_depth="basic",
        max_results=5,
        topic="general"
    )

    return data.get("results", [])


def generate_response(question, results=None):

    system_prompt = """
    You are JARVIC, a smart personal AI assistant.

    RULES:
    - Give short and direct answers.
    - Prefer 1-3 sentences.
    - Understand the user's actual question.
    - Never invent facts.
    - For searched questions, use only the provided sources.
    - If information is unavailable, say so.
    - Include relevant source URLs when available.
    - Never give unnecessary explanations.
    - Speak naturally and confidently.
    """

    if results is not None:

        context = json.dumps(results, ensure_ascii=False)

        user_message = f"""
        User question: {question}

        Internet search results:
        {context}

        Answer the user's exact question using these sources.
        Keep the answer short and include source links.
        """

    else:
        user_message = question

    return ask_llama([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ])


def jarvic(question):

    try:
        decision = understand_question(question)

        if decision.get("search") is True:

            print("[JARVIC] Searching internet...")

            results = web_search(decision["query"])

            if not results:
                return "I couldn't find reliable information right now."

            return generate_response(question, results)

        return generate_response(question)

    except Exception as error:
        print("[ERROR]", error)
        return "Sorry, I couldn't process that request."


if __name__ == "__main__":

    print("JARVIC AI ONLINE")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            break

        if question:
            print("\nJARVIC:", jarvic(question))
