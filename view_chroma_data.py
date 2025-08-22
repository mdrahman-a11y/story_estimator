#!/usr/bin/env python3
"""
Script to view and inspect data stored in ChromaDB
"""

import json
from vector_store import get_chroma_vectorstore
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def view_all_data():
    """View all documents stored in ChromaDB"""
    print("=" * 60)
    print("CHROMADB DATA VIEWER")
    print("=" * 60)
    
    try:
        # Get the vectorstore
        db = get_chroma_vectorstore()
        
        # Get the underlying Chroma client
        collection = db._collection
        
        # Get all documents
        results = collection.get()
        
        print(f"\nTotal documents in ChromaDB: {len(results['ids'])}")
        print("-" * 60)
        
        # Display each document
        for i, (doc_id, document, metadata) in enumerate(zip(
            results['ids'], 
            results['documents'], 
            results['metadatas']
        )):
            print(f"\nDocument {i+1}:")
            print(f"ID: {doc_id}")
            print(f"Content: {document}")
            print(f"Metadata: {json.dumps(metadata, indent=2)}")
            print("-" * 40)
            
    except Exception as e:
        print(f"Error accessing ChromaDB: {e}")
        print("Make sure the database exists and has been populated.")

def view_collection_info():
    """View collection information and statistics"""
    print("\n" + "=" * 60)
    print("COLLECTION INFORMATION")
    print("=" * 60)
    
    try:
        db = get_chroma_vectorstore()
        collection = db._collection
        
        # Get collection info
        print(f"Collection Name: {collection.name}")
        print(f"Collection ID: {collection.id}")
        
        # Get count
        count = collection.count()
        print(f"Total Documents: {count}")
        
        # Get a sample to show embedding dimension
        if count > 0:
            sample = collection.get(limit=1, include=['embeddings'])
            if sample['embeddings'] and len(sample['embeddings']) > 0:
                embedding_dim = len(sample['embeddings'][0])
                print(f"Embedding Dimension: {embedding_dim}")
        
    except Exception as e:
        print(f"Error getting collection info: {e}")

def search_similar(query_text, top_k=3):
    """Search for similar documents"""
    print(f"\n" + "=" * 60)
    print(f"SIMILARITY SEARCH: '{query_text}'")
    print("=" * 60)
    
    try:
        db = get_chroma_vectorstore()
        
        # Perform similarity search
        results = db.similarity_search_with_score(query_text, k=top_k)
        
        print(f"\nTop {len(results)} similar documents:")
        print("-" * 40)
        
        for i, (doc, score) in enumerate(results):
            print(f"\nResult {i+1} (Similarity Score: {score:.4f}):")
            print(f"Content: {doc.page_content}")
            print(f"Metadata: {json.dumps(doc.metadata, indent=2)}")
            print("-" * 30)
            
    except Exception as e:
        print(f"Error performing search: {e}")

def main():
    """Main function to run all data viewing operations"""
    
    # View all data
    view_all_data()
    
    # View collection info
    view_collection_info()
    
    # Example searches
    example_queries = [
        "user authentication login",
        "dashboard UI interface",
        "payment integration"
    ]
    
    for query in example_queries:
        search_similar(query, top_k=3)
    
    print("\n" + "=" * 60)
    print("DATA VIEWING COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    main()
