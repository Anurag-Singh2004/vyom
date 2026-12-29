"""Sends a chat request to the Groq API and returns the answer text."""

import os

import requests
from dotenv import load_dotenv

from vyom.config import GROQ_MODEL, PROJECT_FOLDER

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

def get_api_key():
    """Read the Groq API key from the .env file, or stop with a clear message."""
    load_dotenv(PROJECT_FOLDER / ".env")
    api_key = os.getenv("GROQ_API_KEY","")

    if api_key == "" or api_key == "your-groq-key-here":
        raise RuntimeError("Set GROQ_API_KEY in the .env file first.")
    return api_key


def ask_llm(system_message, user_message):
    """Send one question to the model and return its answer as text.

    The system message sets the rules the model must follow. The user message
    holds the actual question and the passages the model may use.
    """

    body = {
        "model": GROQ_MODEL,
        "messages" : [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},

        ],
        # Temperature 0 makes the answer as repeatable as possible
        "temperature": 0,
        "max_completion_tokens": 1000,
        # These models think before they answer. Low effort keeps that short.
        "reasoning_effort": "low",
        
    }

    headers = {"Authorization": "Bearer " + get_api_key()}

    response = requests.post(GROQ_URL, json=body, headers=headers, timeout=60)
    if response.status_code != 200:
        raise RuntimeError("Groq returned status " + str(response.status_code) + ": " + response.text)

    answer = response.json()
    return answer["choices"][0]["message"]["content"]

    