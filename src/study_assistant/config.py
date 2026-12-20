from pathlib import Path

class Paths:
    ROOT = Path(__file__).parent.parent.parent
    DATA_PATH = ROOT / "data"
    MOCK_PDF_FILE_PATH  = DATA_PATH / "MLfPS_lecture42.pdf"
    PERSISTENCE_CHECKPOINTER_PATH = DATA_PATH / "student_assistant_langgraph_checkpoint.sqlite"

class Names:
    EMBEDDING_MODEL_NAME = "nomic-embed-text-v2-moe"
    COLLECTION_NAME = "Study"
    CHAT_MODEL_NAME = "qwen3.5:2B"

class Prompts:
    IMAGE_TO_TEXT_PROMPT = """
    Describe the image clearly into text.
    If it's just icon or background image IGNORE it and return EMPTY STRING instead.
    """