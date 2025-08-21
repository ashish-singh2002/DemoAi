import os
from dotenv import load_dotenv
from db import insert_sample_data, search_kb
from speech_utils import listen_speech, speak
from tools import get_weather, get_location
from langchain.llms import OpenAI
from langchain.prompts import PromptTemplate

load_dotenv()

def safe_llm_response(prompt_text):
    """
    Uses LangChain OpenAI wrapper to get a response. Falls back to None if no key.
    """
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    if not OPENAI_API_KEY:
        return None
    try:
        llm = OpenAI(temperature=0, openai_api_key=OPENAI_API_KEY)
        # simple call
        resp = llm(prompt_text)
        if isinstance(resp, str):
            return resp
        # sometimes returns LLMResult-like object; convert gracefully
        return str(resp)
    except Exception as e:
        print("LLM error:", e)
        return None

def main():
    print("Starting voice assistant...")
    # ensure sample data present
    insert_sample_data()

    speak("Hello! I am your voice assistant. How can I help you today?")

    while True:
        query = listen_speech()
        if not query:
            # if empty input, prompt again
            continue
        q_lower = query.strip().lower()
        if q_lower in ["exit", "quit", "bye", "goodbye"]:
            speak("Goodbye! Have a nice day.")
            break

        # 1) Check KB
        kb_answer = search_kb(query)
        if kb_answer:
            print("Answer from KB:")
            print(kb_answer)
            speak(kb_answer)
            continue

        # 2) Tools: location / weather
        if "location" in q_lower or "where am i" in q_lower or "my location" in q_lower:
            loc = get_location()
            speak(f"You are currently in {loc}")
            continue

        if "weather" in q_lower:
            # attempt to extract city name e.g. "weather in mumbai"
            city = None
            tokens = q_lower.split()
            if "in" in tokens:
                try:
                    idx = tokens.index("in")
                    if idx + 1 < len(tokens):
                        city = tokens[idx + 1].capitalize()
                except Exception:
                    city = None
            weather_text = get_weather(city)
            speak(weather_text)
            continue

        # 3) Else ask LLM via LangChain
        template = """You are a helpful assistant. Answer concisely.
Question: {query}"""
        prompt = PromptTemplate(template=template, input_variables=["query"])
        prompt_text = prompt.format(query=query)

        llm_resp = safe_llm_response(prompt_text)
        if llm_resp:
            print("LLM says:", llm_resp)
            speak(llm_resp)
        else:
            # fallback: tell user we couldn't contact LLM, and give a helpful tip
            fallback = "Sorry, I can't access the language model right now. Try asking a simpler question or check OPENAI_API_KEY."
            print(fallback)
            speak(fallback)

if __name__ == "__main__":
    main()
