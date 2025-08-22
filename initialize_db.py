#!/usr/bin/env python3
"""
Initialize ChromaDB with examples using the correct embedding model
"""
import os
from dotenv import load_dotenv
from vector_store import store_examples

def main():
    # Load environment variables
    load_dotenv()
    
    print("🚀 Initializing ChromaDB with FuelIX embeddings...")
    print(f"📊 Using embedding model: {os.getenv('FUELIX_EMBEDDING_MODEL', 'text-embedding-ada-002')}")
    
    try:
        # Store examples in the vector database
        store_examples()
        print("✅ Successfully initialized ChromaDB with examples!")
        print("🎉 Database is ready for use.")
        
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        exit(1)
