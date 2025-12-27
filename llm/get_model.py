from autogen_ext.models.openai import OpenAIChatCompletionClient
import os
from dotenv import load_dotenv
from custom_dataclasses import AdjudicationResponse

def get_groq_model():
    """Create Groq model client"""

    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")
    
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable not set")
    
    model_client = OpenAIChatCompletionClient(
        model="llama-3.3-70b-versatile",
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        model_info={
            "vision": False,
            "function_calling": True,
            "json_output": True,
            "family": "unknown",
            "structured_output": True,
        },
        response_format=AdjudicationResponse
    )
    
    return model_client