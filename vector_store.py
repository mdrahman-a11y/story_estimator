from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document
import json, os

def load_examples(json_path="examples.json"):
    with open(json_path, "r") as f:
        return json.load(f)

def get_chroma_vectorstore():
    # Configure FuelIX embeddings
    embeddings = OpenAIEmbeddings(
        api_key=os.getenv("FUELIX_API_KEY"),
        base_url=os.getenv("FUELIX_BASE_URL"),
        model=os.getenv("FUELIX_EMBEDDING_MODEL", "text-embedding-ada-002")
    )
    return Chroma(persist_directory="chroma_db", embedding_function=embeddings)

def store_examples():
    stories = load_examples()
    docs = []

    for story in stories:
        content = story["title"] + " " + story.get("description", "")
        meta = {"effort_days": story["effort_days"]}
        docs.append(Document(page_content=content, metadata=meta))

    db = get_chroma_vectorstore()
    
    # Clear existing documents to prevent duplicates
    try:
        collection = db._collection
        existing_count = collection.count()
        if existing_count > 0:
            print(f"🗑️  Clearing {existing_count} existing documents to prevent duplicates...")
            collection.delete()
            print("✅ Existing documents cleared!")
    except Exception as e:
        print(f"ℹ️  Note: {e}")
    
    # Add new documents
    print(f"📝 Adding {len(docs)} documents to ChromaDB...")
    db.add_documents(docs)
    db.persist()
    print(f"✅ Successfully stored {len(docs)} examples!")
