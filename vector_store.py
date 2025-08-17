from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document
import json, os

def load_examples(json_path="examples.json"):
    with open(json_path, "r") as f:
        return json.load(f)

def get_chroma_vectorstore():
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return Chroma(persist_directory="chroma_db", embedding_function=embeddings)

def store_examples():
    stories = load_examples()
    docs = []

    for story in stories:
        content = story["title"] + " " + story.get("description", "")
        meta = {"effort_days": story["effort_days"]}
        docs.append(Document(page_content=content, metadata=meta))

    db = get_chroma_vectorstore()
    db.add_documents(docs)
    db.persist()
