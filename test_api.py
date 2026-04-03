import requests
import base64
import json
import os

API_URL = "http://127.0.0.1:8000/api/document-analyze"
API_KEY = "sk_track2_987654321"

def create_dummy_pdf():
    # A simple valid PDF base64 string (blank page)
    return "JVBERi0xLjQKJcOkw7zDtsOfCjIgMCBvYmoKPDwvTGVuZ3RoIDMgMCBSL0ZpbHRlci9GbGF0ZURlY29kZT4+CnN0cmVhbQp4nDPQM1Qo5ypUMFAwALJMLY31jBQqDQEhpwIVZW1Tcx3zSjPzSlJTjQx1uZwVzA1MdBnK88r10jLzUhV0lHIzS/PSdYwUagEerBEhCmVuZHN0cmVhbQplbmRvYmoKCjMgMCBvYmoKMzEKZW5kb2JqCgo0IDAgb2JqCjw8L1R5cGUvUGFnZS9NZWRpYUJveFswIDAgNTk1LjI4IDg0MS44OV0vUmVzb3VyY2VzPDwvRm9udDw8L0YxIDEgMCBSPj4+Pi9Db250ZW50cyAyIDAgUi9QYXJlbnQgNSAwIFI+PgplbmRvYmoKCjEgMCBvYmoKPDwvVHlwZS9Gb250L1N1YnR5cGUvVHlwZTEvQmFzZUZvbnQvSGVsdmV0aWNhPj4KZW5kb2JqCgo1IDAgb2JqCjw8L1R5cGUvUGFnZXMvQ291bnQgMS9LaWRzWzQgMCBSXT4+CmVuZG9iagoKNiAwIG9iago8PC9UeXBlL0NhdGFsb2cvUGFnZXMgNSAwIFI+PgplbmRvYmoKCjcgMCBvYmoKPDwvUHJvZHVjZXIoRlBERiAxLjg2KS9DcmVhdGlvbkRhdGUoRDoyMDI0MDYxODEyMzQ1NlopPj4KZW5kb2JqCgp4cmVmCjAgOAowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAyMjUgMDAwMDAgbiAKMDAwMDAwMDAxOSAwMDAwMCBuIAowMDAwMDAwMTIzIDAwMDAwIG4gCjAwMDAwMDAxNDEgMDAwMDAgbiAKMDAwMDAwMDI5NiAwMDAwMCBuIAowMDAwMDAwMzUyIDAwMDAwIG4gCjAwMDAwMDA0MDMgMDAwMDAgbiAKdHJhaWxlcgo8PC9TaXplIDgvUm9vdCA2IDAgUi9JbmZvIDcgMCBSPj4Kc3RhcnR4cmVmCjQ5NwolJUVPRg=="

def test_api():
    base64_data = create_dummy_pdf()
    
    headers = {
        "Content-Type": "application/json",
        "x-api-key": API_KEY
    }
    
    payload = {
        "fileName": "test_invoice.pdf",
        "fileType": "pdf",
        "fileBase64": base64_data
    }
    
    print("Sending POST request to:", API_URL)
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        print("Status Code:", response.status_code)
        print("Response Body:")
        print(json.dumps(response.json(), indent=2))
    except Exception as e:
        print("Error connecting to API:", str(e))
        print("Make sure the FastAPI server is running (uvicorn src.main:app --reload)")

if __name__ == "__main__":
    test_api()
