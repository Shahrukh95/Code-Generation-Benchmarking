# local imports
from src import model_clients


response = model_clients.model_openai(model="gpt-5.4", instructions="", prompt="Hi there")
print(response)