from app import retrieve_relevant_context, app

# Necessary to run inside app context if needed, though retrieve_relevant_context uses standalone chroma client
# But let's be safe and organized.

if __name__ == "__main__":
    test_query = "What are the hostel fees?"
    print(f"--- Verifying Context Retrieval for query: '{test_query}' ---")
    
    try:
        # The function retrieves context from ChromaDB
        result = retrieve_relevant_context(test_query)
        
        print("\n[Retrieved Context Loop Result]:")
        print(f"Score: {result.get('score')}")
        print(f"Exact Answer Candidate: {result.get('exact_answer')}")
        print(f"Context String Length: {len(result.get('context_str', ''))}")
        
        print("\n--- Context Content ---")
        print(result.get('context_str', "No context found."))
        
    except Exception as e:
        print(f"Error verifies context: {e}")
