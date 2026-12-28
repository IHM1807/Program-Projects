import os
import requests
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env file
load_dotenv()

# Create Gemini client using your API key
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def ask_gemini(prompt):
    """
    Sends a prompt to Gemini and returns the response text.
    """
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt
        )
        return response.text

    except Exception as e:
        return f"Gemini error: {str(e)}"


def askollama(prompt, model="llama3"):
    """
    Sends a prompt to a local Ollama model.
    Make sure Ollama is running before using this.
    """
    try:
        print(f"Sending request to Ollama with model: {model}")

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=300
        )

        print("Response received")
        return response.json()["response"]

    except Exception as e:
        return f"Local model error: {str(e)}"


def ask(prompt, api_choice="Gemini", local_model="llama3"):
    """
    Chooses whether to use Gemini or a local Ollama model.
    """
    if api_choice == "Gemini":
        return ask_gemini(prompt)

    elif api_choice == "Local (Ollama)":
        return askollama(prompt, model=local_model)

    return "Invalid AI model selected."