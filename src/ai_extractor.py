import os
import json
import google.generativeai as genai
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
api_key = os.environ.get("GEMINI_API_KEY", "")
print(f"LOADING API KEY: '{api_key}' from .env!")
genai.configure(api_key=api_key)

# We use the fast flash model for text and multi-modal
MODEL_NAME = "gemini-2.5-flash"

class Entities(BaseModel):
    names: List[str]
    dates: List[str]
    organizations: List[str]
    amounts: List[str]

class DocumentAnalysis(BaseModel):
    summary: str
    entities: Entities
    sentiment: str

def analyze_document_content(content_dict: dict) -> dict:
    """
    Analyzes document text or image using Gemini API to extract summary, entities, and sentiment.
    """
    model = genai.GenerativeModel(
        MODEL_NAME,
        generation_config={
             "response_mime_type": "application/json",
             "response_schema": DocumentAnalysis
        }
    )

    prompt = (
        "You are an expert AI document analyzer. Please analyze the following document content.\n"
        "Extract a concise summary of the content.\n"
        "Extract all relevant entities including names, dates, organizations, and monetary amounts.\n"
        "If an entity type is not found, return an empty array for that type.\n"
        "Analyze the sentiment of the document content and classify it strictly as 'Positive', 'Negative', or 'Neutral'.\n\n"
        "Document Content:\n"
    )

    try:
        # Determine if we are passing text or a multi-modal image
        if "text" in content_dict:
             response = model.generate_content([prompt + content_dict["text"]])
        elif "image" in content_dict:
             response = model.generate_content([prompt, content_dict["image"]])
        else:
             raise ValueError("No valid content provided for analysis.")

        result_text = response.text
        # Safety check: ensure response text is parsed as JSON
        analysis = json.loads(result_text)
        return analysis

    except Exception as e:
        print(f"Error during AI extraction: {e}")
        # Return fallback in case of AI failure to maintain robust API behavior
        return dict(
            summary="Failed to extract summary.",
            entities=dict(names=[], dates=[], organizations=[], amounts=[]),
            sentiment="Neutral"
        )
