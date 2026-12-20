import base64
from hashlib import sha256
from typing import List, Tuple

import pymupdf
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama, OllamaEmbeddings

from study_assistant.config import Names, Paths, Prompts

embedding_model = OllamaEmbeddings(model=Names.EMBEDDING_MODEL_NAME)
vector_space = Chroma(
    embedding_function=embedding_model,
    persist_directory=str(Paths.DATA_PATH / "study_chromadb"),
    collection_name=Names.COLLECTION_NAME,
)
llm = ChatOllama(model=Names.CHAT_MODEL_NAME)


def image_to_text(model, extracted_image: dict, prompt: str = Prompts.IMAGE_TO_TEXT_PROMPT) -> str:
    image_base64 = base64.b64encode(extracted_image["image"]).decode("utf-8")
    ext = extracted_image["ext"]
    message = HumanMessage(
        content=[
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/{ext};base64,{image_base64}"}},
        ]
    )
    return model.invoke([message]).content


def create_doc_id(source: str, page_number: int, page_content: str) -> str:
    raw = f"{source}|{page_number}|{page_content}"
    return sha256(raw.encode("utf-8")).hexdigest()


def ingest(vector_space: Chroma, model: ChatOllama, file_path: str) -> None:
    with pymupdf.open(file_path) as pdf:
        for page in pdf:
            page_content = page.get_text()

            for img_info in page.get_image_info(xrefs=True):
                xref = img_info.get("xref", 0)
                if xref == 0:
                    continue
                extracted_img = pdf.extract_image(xref)
                if not extracted_img or min(extracted_img["width"], extracted_img["height"]) < 100:
                    continue  # skip tiny icons
                img_text = image_to_text(model, extracted_img)
                page_content += f"\n{img_text}"

            if not page_content.strip():
                continue

            document = Document(
                page_content=page_content,
                metadata={"source": file_path, "page": page.number + 1},
                id=create_doc_id(file_path, page.number, page_content),
            )
            vector_space.add_documents([document])
            print(f"Added page {page.number + 1} to vector_space.")


def search_documents(vector_space: Chroma, query: str, k: int, user_id=None) -> List[Tuple[Document, float]]:
    filter = {"user_id": user_id} if user_id else None
    return vector_space.similarity_search_with_score(query=query, k=k, filter=filter)