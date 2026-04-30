from openai import OpenAI
from pydantic import BaseModel

from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file located in the parent directory
load_dotenv(Path(__file__).parent.parent / ".env")

MAX_HTTP_RETRIES = 5

client = OpenAI(max_retries=MAX_HTTP_RETRIES)

# OpenAI client setup
def model_openai(model:str, instructions:str, prompt:str) -> str:
    """Function to interact with OpenAI API and get a response based on the provided model, instructions, and prompt."""

    response = client.responses.create(
        model=model,
        reasoning={"effort": "xhigh"},
        instructions=instructions,
        input=prompt,
    )

    return response.output_text
