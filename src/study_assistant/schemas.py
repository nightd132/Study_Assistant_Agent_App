from pydantic import BaseModel

class ConversationRequest(BaseModel):
    title: str = "New chat"

class ChatRequest(BaseModel):
    message: str