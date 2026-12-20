from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status, UploadFile, File

from src.study_assistant import database
from src.study_assistant.rag import ingest, vector_space
from src.study_assistant.agent import build_agent
from src.study_assistant.schemas import ChatRequest, ConversationRequest
from src.study_assistant.config import Paths, Path, Names
from langchain_ollama import ChatOllama

@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    app.state.agent = build_agent()
    app.state.llm = ChatOllama(model=Names.CHAT_MODEL_NAME)
    yield

app = FastAPI(lifespan=lifespan)

def _config(conv_id: str) -> dict:
    return {"configurable": {"thread_id": conv_id}}

def _require(conv_id: str) -> dict:
    conv = database.get_conversation(conv_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv

UPLOAD_DIR = Paths.DATA_PATH / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@app.post("/documents", status_code=status.HTTP_201_CREATED)
def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    save_path = UPLOAD_DIR / Path(file.filename).name   # .name blocks path tricks like ../../x
    with open(save_path, "wb") as f:
        f.write(file.file.read())

    ingest(vector_space, app.state.llm, str(save_path))
    return {"filename": save_path.name, "status": "ingested"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/conversations", status_code=status.HTTP_201_CREATED)
def create_conversation(body: ConversationRequest):
    return database.create_conversation(body.title)

@app.get("/conversations")
def list_conversations():
    return database.list_conversations()

@app.get("/conversations/{conv_id}/messages")
def get_messages(conv_id: str):
    _require(conv_id)
    state = app.state.agent.get_state(_config(conv_id))
    messages = state.values.get("messages", [])
    return [
        {"role": "user" if m.type == "human" else "assistant", "content": m.content}
        for m in messages
        if m.type in ("human", "ai") and m.content
    ]

@app.post("/conversations/{conv_id}/chat")
def chat(conv_id: str, body: ChatRequest):
    conv = _require(conv_id)
    result = app.state.agent.invoke(
        {"messages": [("user", body.message)]}, _config(conv_id)
    )
    if conv["title"] == "New chat":
        database.rename_conversation(conv_id, body.message[:40])
    return {"answer": result["messages"][-1].content}