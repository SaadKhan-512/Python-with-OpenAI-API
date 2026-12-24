# Import necessary libraries
import os
from urllib import response
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from database import Base, engine
import models, schemas, database


"""
** This is Funtion Calling API for OpenAI. It is used to get all conversations belonging to the authenticated user. **
tools = [
    {
        "type": "function",
        "name": "get_conversations",
        "description": "Get all conversations belonging to the authenticated user.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    }
]
"""



load_dotenv()
Base.metadata.create_all(bind=engine)

api_key = os.getenv("OPENAI_API_KEY")

client = OpenAI()
app = FastAPI()


# Creating a route to create a new conversation
@app.post("/conversations")
def create_conversation(db: Session = Depends(database.get_db)):

    conversation = models.Conversation()

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return {
        "message": "Conversation created successfully",
        "conversation_id": conversation.id,
        "created_at": conversation.created_at
    }




# Define a route for question answering
@app.post("/question_answer")
def question_answer(data: schemas.ChatRequest, db: Session = Depends(database.get_db)):
    # Get all messages for the given conversation_id
    conversation = db.query(models.Conversation).filter(
        models.Conversation.id == data.conversation_id
    ).all()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Get the last 10 messages for the given conversation_id
    history = db.query(models.Message).filter(
        models.Message.conversation_id == data.conversation_id
    ).order_by(
        models.Message.created_at, 
        models.Message.created_at
    ).limit(10).all()


    # Save all the messages to dictionary
    messages = [{
        "role": message.role, "content": message.content} 
        for message in history
    ]

    # Add user new question
    messages.append({"role": "user", "content": data.question})

    # Send conversation to OpenAI
    response = client.responses.create(
        model="gpt-6-luna",
        input=messages
    )

    answer = response.output_text

    # Save user question
    user_message = models.Message(
        conversation_id=data.conversation_id,
        role="user",
        content=data.question
    )

    # Save AI response
    ai_message = models.Message(
        conversation_id=data.conversation_id,
        role="assistant",
        content=answer
    )

    db.add_all([user_message, ai_message])
    db.commit()

    return {
        "conversation_id": data.conversation_id,
        "question": data.question,
        "answer": answer
    }
