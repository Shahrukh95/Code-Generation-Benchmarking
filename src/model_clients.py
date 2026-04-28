from openai import OpenAI
from pydantic import BaseModel

from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file located in the parent directory
load_dotenv(Path(__file__).parent.parent / ".env")

MAX_RETRIES = 5

client = OpenAI(max_retries=MAX_RETRIES)

class is_code_only_structure(BaseModel):
    is_code_only: bool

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


def model_is_code_only(model: str, prompt: str) -> bool:    
    response = client.responses.parse(
        model=model,
        input=[
            {"role": "system", "content": "Extract the answer to the question"},
            {
                "role": "user",
                "content": prompt,
            },
        ],
        text_format=is_code_only_structure,
    )
    event = response.output_parsed

    return False