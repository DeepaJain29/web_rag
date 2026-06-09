import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from config.settings import GEMINI_MODEL

load_dotenv()

def get_llm():
    api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None

    # Retrieve from environment first, then config setting, and fall back to a standard model
    model_name = os.environ.get("GEMINI_MODEL") or GEMINI_MODEL or "gemini-1.5-flash"
    return ChatGoogleGenerativeAI(model=model_name, api_key=api_key)

def generate(context, query, datapoints):
    prompt = f"""
You are a company intelligence assistant.

Based ONLY on the provided context, perform the following two tasks:
1. Answer the user's custom REQUEST.
2. Extract the requested DATAPOINTS. If a datapoint cannot be found in the context, output "Not Found" for that field.

CONTEXT:
{context}

REQUEST:
{query}

DATAPOINTS:
{datapoints}

Return a clean, valid JSON object in the following format:
{{
  "query_answer": "Your direct, clear answer to the REQUEST based only on the context. If the request cannot be answered from the context, write 'Not mentioned in the crawled context.'",
  "datapoints": {{
    "Datapoint Name": "Extracted value or 'Not Found'"
  }}
}}
"""

    llm = get_llm()
    if llm is None:
        return json.dumps({
            "error": "Google Gemini API key is missing or not configured. Please set GOOGLE_API_KEY or GEMINI_API_KEY in your .env file."
        })

    try:
        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        return json.dumps({
            "error": f"Failed to invoke Gemini LLM: {str(e)}"
        })