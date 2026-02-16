#!/usr/bin/env python3
"""
Enhanced Vector Store Setup Script
Optimized for accuracy and performance
"""

import json
import logging
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def initialize_vector_store():
    """Initialize optimized vector store with progress tracking"""
    
    logger.info("=" * 60)
    logger.info("🚀 Initializing Optimized Vector Store")
    logger.info("=" * 60)
    
    # Load knowledge base
    logger.info("📚 Loading knowledge base...")
    kb_path = Path('knowledge_base.json')
    if not kb_path.exists():
        logger.error("❌ knowledge_base.json not found!")
        return False
    
    with open(kb_path, 'r', encoding='utf-8') as f:
        kb_data = json.load(f)
    
    intents = kb_data.get('intents', [])
    logger.info(f"✅ Loaded {len(intents)} intents")
    
    # Initialize ChromaDB
    logger.info("🗄️  Initializing ChromaDB...")
    try:
        client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Delete existing collection if it exists
        try:
            client.delete_collection("knowledge_base")
            logger.info("🗑️  Removed existing collection")
        except:
            pass
        
        # Create new collection
        collection = client.create_collection(
            name="knowledge_base",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("✅ Created new collection")
        
    except Exception as e:
        logger.error(f"❌ ChromaDB initialization failed: {e}")
        return False
    
    # Load embedding model
    logger.info("🤖 Loading embedding model (this may take a moment)...")
    try:
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("✅ Embedding model loaded")
    except Exception as e:
        logger.error(f"❌ Failed to load embedding model: {e}")
        return False
    
    # Process intents with progress bar
    logger.info("⚙️  Processing and embedding intents...")
    
    documents = []
    metadatas = []
    ids = []
    
    for idx, intent in enumerate(tqdm(intents, desc="Processing intents")):
        try:
            # Combine patterns and responses for rich context
            patterns_text = " ".join(intent.get('patterns', []))
            responses_text = " ".join(intent.get('responses', []))
            combined_text = f"{patterns_text} {responses_text}"
            
            # Skip empty intents
            if not combined_text.strip():
                continue
            
            documents.append(combined_text)
            metadatas.append({
                "tag": intent.get('tag', f'unknown_{idx}'),
                "patterns": json.dumps(intent.get('patterns', []), ensure_ascii=False),
                "responses": json.dumps(intent.get('responses', []), ensure_ascii=False),
                "context_set": intent.get('context_set', '')
            })
            ids.append(f"intent_{idx}")
            
        except Exception as e:
            logger.warning(f"⚠️  Skipped intent {idx}: {e}")
            continue
    
    if not documents:
        logger.error("❌ No valid documents to process!")
        return False
    
    logger.info(f"✅ Processed {len(documents)} valid intents")
    
    # Generate embeddings in batches
    logger.info("🧮 Generating embeddings...")
    batch_size = 32
    all_embeddings = []
    
    for i in tqdm(range(0, len(documents), batch_size), desc="Embedding batches"):
        batch = documents[i:i + batch_size]
        try:
            embeddings = embedding_model.encode(
                batch,
                show_progress_bar=False,
                convert_to_numpy=True
            )
            all_embeddings.extend(embeddings.tolist())
        except Exception as e:
            logger.error(f"❌ Embedding batch {i} failed: {e}")
            return False
    
    logger.info("✅ Embeddings generated")
    
    # Add to ChromaDB
    logger.info("💾 Storing in vector database...")
    try:
        collection.add(
            embeddings=all_embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        logger.info("✅ Data stored successfully")
    except Exception as e:
        logger.error(f"❌ Failed to store data: {e}")
        return False
    
    # Verify
    count = collection.count()
    logger.info("=" * 60)
    logger.info(f"✅ SETUP COMPLETE!")
    logger.info(f"   - Total intents: {len(intents)}")
    logger.info(f"   - Successfully stored: {count}")
    logger.info(f"   - Database location: ./chroma_db/")
    logger.info("=" * 60)
    
    # Test query
    logger.info("\n🧪 Running test query...")
    test_query = "admission requirements"
    test_embedding = embedding_model.encode([test_query]).tolist()
    results = collection.query(
        query_embeddings=test_embedding,
        n_results=3
    )
    
    if results and results['ids']:
        logger.info(f"✅ Test successful! Found {len(results['ids'][0])} matches")
        for i, (id, distance) in enumerate(zip(results['ids'][0], results['distances'][0])):
            similarity = 1 - distance
            logger.info(f"   {i+1}. {id} (similarity: {similarity:.3f})")
    else:
        logger.warning("⚠️  Test query returned no results")
    
    logger.info("\n🎉 Vector store is ready to use!")
    return True


if __name__ == "__main__":
    success = initialize_vector_store()
    exit(0 if success else 1)
