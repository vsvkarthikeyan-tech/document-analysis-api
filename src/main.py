import os
from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel
from dotenv import load_dotenv

# Fallback processing if Celery/Redis is not running
from src.doc_parser import process_document
from src.ai_extractor import analyze_document_content
from src.celery_app import process_document_task

load_dotenv()

app = FastAPI(title="AI Document Processing API")

# Read Secret from ENV
API_KEY_SECRET = os.environ.get("API_KEY", "sk_track2_987654321")

# Use a feature flag if we want to bypass celery on systems without redis
IS_CELERY_ENABLED = os.environ.get("USE_CELERY", "false").lower() == "true"

class DocumentRequest(BaseModel):
    fileName: str
    fileType: str
    fileBase64: str

def verify_api_key(x_api_key: str = Header(None)):
    if x_api_key is None or x_api_key != API_KEY_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid or missing API key.")
    return x_api_key

@app.post("/api/document-analyze")
def analyze_document(request: DocumentRequest, api_key: str = Depends(verify_api_key)):
    """
    Accepts base64 encoded document. Submits to celery queue (or processes synchronously if fallback enabled),
    and returns exact JSON response outlined in Hackathon rubric.
    """
    
    if IS_CELERY_ENABLED:
        try:
            # We use Celery as requested by backend requirements. 
            # To fulfill the synchronous curl response requirement immediately, 
            # we use .get(timeout=60) on the celery task.
            task = process_document_task.delay(
                request.fileBase64, 
                request.fileType, 
                request.fileName
            )
            result = task.get(timeout=60) 
            
            if result.get("status") == "error":
                raise HTTPException(status_code=400, detail=result.get("error_msg", "Analysis failed"))
                
            return result
        except Exception as e:
            # Fallback if Redis/Celery is down or timeout happens
            print("Celery execution failed, falling back to sync processing. Error:", e)
    
    # Fallback to sync processing if IS_CELERY_ENABLED=False or Celery failed (e.g. no Redis)
    try:
        content_dict = process_document(request.fileBase64, request.fileType)
        ai_results = analyze_document_content(content_dict)
        
        return {
            "status": "success",
            "fileName": request.fileName,
            **ai_results
        }
    except Exception as e:
         return {
            "status": "error",
            "fileName": request.fileName,
            "error_msg": str(e)
         }

from fastapi.staticfiles import StaticFiles
import os

# Serve the frontend UI at the root path
# Check if public directory exists to avoid crashes if deployed without it
public_dir = os.path.join(os.path.dirname(__file__), "..", "public")
if os.path.isdir(public_dir):
    app.mount("/", StaticFiles(directory=public_dir, html=True), name="public")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
