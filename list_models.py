import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

try:
    print(f"Checking models for key {api_key[:5]}...")
    client = genai.Client(api_key=api_key)
    
    # Just print the object structure or list all
    for model in client.models.list():
        # Print basic info
        print(f"Model ID: {model.name}") 
        # Usually model.name is "models/gemini-1.5-flash"
        
except Exception as e:
    print(f"Error: {e}")
