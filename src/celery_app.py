import os
from celery import Celery
from src.doc_parser import process_document
from src.ai_extractor import analyze_document_content

REDIS_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")

# Initialize Celery app
celery_app = Celery(
    "document_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL
)

# Optional configuration to allow running on Windows more smoothly without a specialized pool,
# though it's still recommended to run with --pool=solo on Windows
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],  
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
)

@celery_app.task(bind=True, name="process_document_task")
def process_document_task(self, base64_file: str, file_type: str, file_name: str):
    """
    Celery task to handle async processing of documents.
    """
    try:
        # Step 1: Parse and extract content
        content_dict = process_document(base64_file, file_type)
        
        # Step 2: Extract AI properties
        ai_results = analyze_document_content(content_dict)
        
        # Merge info for response
        response = {
            "status": "success",
            "fileName": file_name,
            **ai_results
        }
        return response
        
    except Exception as e:
        return {
            "status": "error",
            "fileName": file_name,
            "error_msg": str(e)
        }
