"""
Responsible for communicating with the LLM
"""
import os 
from dotenv import load_dotenv
from groq import Groq
load_dotenv()

class GroqAIModel:

    def __init__(
        self,
        model: str = "llama-3.3-70b-versatile"
    ):
        api_key = os.getenv("GROQ_API_KEY")

        if api_key is None:
            raise ValueError(
                "GROQ_API_KEY not found"
            )

        self.client = Groq(api_key=api_key)
        self.model = model

    def chat(
        self,
        messages,
        tools=None,
        json_mode=False
    ):

        request = {
            "model": self.model,
            "messages": messages,
        }

        if tools:
            request["tools"] = tools

        if json_mode:
            request["response_format"] = {
                "type": "json_object"
            }

        response = self.client.chat.completions.create(
            **request
        )

        return response.choices[0].message