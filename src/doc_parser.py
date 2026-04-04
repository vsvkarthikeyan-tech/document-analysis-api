import base64
import io
import fitz  # PyMuPDF
from docx import Document
from PIL import Image, ImageOps

def decode_base64(base64_string: str) -> bytes:
    """Decodes a base64 string to bytes."""
    # Sometimes base64 strings have data:image/png;base64, prefix. Clean it if present.
    if "," in base64_string:
        base64_string = base64_string.split(",", 1)[1]
    return base64_string.encode("utf-8") if isinstance(base64_string, str) else base64_string

def parse_pdf(file_bytes: bytes) -> str:
    """Extracts text from a PDF file."""
    text = ""
    try:
        # Load PDF from bytes
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            text += page.get_text()
        return text.strip()
    except Exception as e:
        raise Exception(f"Failed to parse PDF: {str(e)}")

def parse_docx(file_bytes: bytes) -> str:
    """Extracts text from a DOCX file."""
    try:
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join([para.text for para in doc.paragraphs]).strip()
    except Exception as e:
        raise Exception(f"Failed to parse DOCX: {str(e)}")

def parse_image(file_bytes: bytes) -> Image.Image:
    """Loads an image from bytes for OCR processing."""
    try:
        image = Image.open(io.BytesIO(file_bytes))
        # Ensure image is upright (fixes phone orientation)
        image = ImageOps.exif_transpose(image)
        # Convert to RGB to ensure no transparency/alpha issues trip up the AI
        if image.mode != 'RGB':
            image = image.convert('RGB')
        # Ensure image is in a compatible format mapping if needed
        image.load()
        return image
    except Exception as e:
        raise Exception(f"Failed to parse Image: {str(e)}")

def process_document(file_base64: str, file_type: str):
    """
    Decodes the base64 document and extracts text/image based on file_type.
    Returns:
        dict: {"text": str} OR {"image": PIL.Image}
    """
    try:
        raw_bytes = base64.b64decode(decode_base64(file_base64))
    except Exception as e:
         raise Exception("Invalid Base64 string provided.")

    file_type = file_type.lower()
    
    if file_type == "pdf":
        text = parse_pdf(raw_bytes)
        return {"text": text}
    elif file_type == "docx":
        text = parse_docx(raw_bytes)
        return {"text": text}
    elif file_type in ["image", "png", "jpeg", "jpg"]:
        image = parse_image(raw_bytes)
        return {"image": image}
    else:
        raise Exception(f"Unsupported file type: {file_type}")
