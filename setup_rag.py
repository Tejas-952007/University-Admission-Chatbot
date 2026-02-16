import json
import os
import chromadb
from chromadb.utils import embedding_functions

# Config
CHROMA_DB_DIR = "./chroma_db"
COLLECTION_NAME = "knowledge_base"

def setup_rag():
    print("Initializing ChromaDB...")
    
    # Initialize Chroma
    client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
    
    # Use Sentence Transformers
    # Note: efficient and runs locally
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

    # Reset/Delete existing if needed, or just get_or_create
    try:
        client.delete_collection(COLLECTION_NAME)
        print("Deleted existing collection.")
    except Exception:
        pass

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"}
    )

    # Load Data
    kb_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")
    if not os.path.exists(kb_path):
        print(f"Error: {kb_path} not found.")
        return

    with open(kb_path, "r") as f:
        data = json.load(f)

    intents = data.get("intents", [])
    print(f"Processing {len(intents)} intents...")

    documents = []
    metadatas = []
    ids = []

    for idx, intent in enumerate(intents):
        tag = intent.get("tag", "unknown")
        patterns = intent.get("patterns", [])
        responses = intent.get("responses", [])
        
        # WE WANT TO MATCH USER QUERIES.
        # So we embed the 'patterns' (questions user might ask).
        # We also include the 'tag' for context.
        query_representation = f"Intent: {tag}. Questions: {', '.join(patterns)}"
        
        # Checks
        if not patterns:
            continue
            
        # Store responses in metadata so we can retrieve them without looking up the JSON again
        response_json = json.dumps(responses)
        
        documents.append(query_representation)
        metadatas.append({"tag": tag, "responses": response_json})
        ids.append(f"intent_{idx}")

    # Add to Chroma
    if documents:
        # Batch add is better, but for small KB (100 items), one shot is fine.
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"Successfully indexed {len(documents)} intents into ChromaDB.")
    else:
        print("No documents found to index.")

if __name__ == "__main__":
    setup_rag()
