# Import necessary libraries
import os
from urllib import response
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

# Load environment variables
load_dotenv()

# Get the API key from environment variables
api_key = os.getenv("OPENAI_API_KEY")

# Check if the API key is loaded successfully
if api_key:
    print("API key loaded successfully!")
else:
    print("API key not found!")
    exit()

# Initialize the OpenAI client with the API key
client = OpenAI()

# Create a FastAPI app
app = FastAPI()


# Define a route for question answering
@app.post("/question_answer")
def question_answer(question: str):
    # Generate a response using the OpenAI API
    response = client.responses.create(
        model="gpt-6-luna",
        input=question
    )

    # Return the generated answer as a JSON response
    return PlainTextResponse(content=response.output_text)
