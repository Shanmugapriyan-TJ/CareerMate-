# backend/resume_reader.py
"""
Hardened resume reader:
- Attempts pdfminer -> PyPDF2 -> OCR (pytesseract) in a safe way
- Returns clear [WARNING] messages if extraction fails or is too short
"""

import io
import logging
import re
import unicodedata
import os
import shutil
from PIL import Image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ResumeReader")

try:
    from pdfminer.high_level import extract_text as pdfminer_extract
    HAS_PDFMINER = True
except Exception:
    HAS_PDFMINER = False
    logger.warning("pdfminer.six not available.")

try:
    import PyPDF2
    HAS_PYPDF2 = True
except Exception:
    HAS_PYPDF2 = False
    logger.warning("PyPDF2 not available.")

try:
    import pytesseract
    HAS_OCR = True
except Exception:
    HAS_OCR = False
    logger.warning("pytesseract not available (OCR disabled).")

def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = unicodedata.normalize('NFKD', text)
    text = text.replace(u'\xa0', u' ')
    text = re.sub(r'\s+', ' ', text)
    text = text.replace('\u200b', '')
    return text.strip()

def extract_text_with_pdfminer(pdf_bytes: bytes) -> str:
    if not HAS_PDFMINER:
        return ""
    try:
        from pdfminer.layout import LAParams
        with io.BytesIO(pdf_bytes) as f:
            return pdfminer_extract(f, laparams=LAParams(all_texts=True))
    except Exception as e:
        logger.debug(f"pdfminer extraction failed: {e}")
        return ""

def extract_text_with_pypdf2(pdf_bytes: bytes) -> str:
    if not HAS_PYPDF2:
        return ""
    text_content = []
    try:
        with io.BytesIO(pdf_bytes) as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                try:
                    ptxt = page.extract_text() or ""
                except Exception:
                    ptxt = ""
                if ptxt:
                    text_content.append(ptxt)
        return "\n".join(text_content)
    except Exception as e:
        logger.debug(f"PyPDF2 extraction failed: {e}")
        return ""

def extract_text_with_ocr(pdf_bytes: bytes) -> str:
    if not HAS_PYPDF2 or not HAS_OCR:
        return ""

    logger.info("Attempting OCR...")
    ocr_text = []

    # Attempt to set common windows tesseract path if available
    if HAS_OCR and os.name == 'nt':
        possible_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            r"C:\Users\LENOVO\AppData\Local\Tesseract-OCR\tesseract.exe"
        ]
        for p in possible_paths:
            if os.path.exists(p):
                pytesseract.pytesseract.tesseract_cmd = p
                logger.info(f"Set Tesseract path to: {p}")
                break

    try:
        with io.BytesIO(pdf_bytes) as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                resources = {}
                try:
                    resources = page.get("/Resources", {}) or {}
                except Exception:
                    try:
                        resources = getattr(page, "resources", {}) or {}
                    except Exception:
                        resources = {}

                xobj = resources.get("/XObject") or resources.get("XObject") or None
                if not xobj:
                    # No XObject on this page; try rasterizing fallback? skip for now.
                    continue

                try:
                    xObject = xobj.get_object() if hasattr(xobj, "get_object") else xobj
                except Exception:
                    xObject = xobj

                for obj in list(xObject):
                    try:
                        sub = xObject[obj]
                        if not isinstance(sub, dict) and not hasattr(sub, "get"):
                            continue
                        subtype = sub.get("/Subtype") if isinstance(sub, dict) else sub.get("Subtype", None)
                        if subtype != "/Image":
                            continue

                        data = None
                        if hasattr(sub, "get_data"):
                            data = sub.get_data()
                        else:
                            data = sub.get("data") or sub.get(b"Data") or None
                        if not data:
                            continue

                        filt = sub.get("/Filter") or sub.get("Filter", None)
                        # Try to open image bytes generically
                        try:
                            img = Image.open(io.BytesIO(data))
                            text = pytesseract.image_to_string(img)
                            if text:
                                ocr_text.append(text)
                        except Exception as e:
                            logger.debug(f"OCR image decode failed: {e}")
                            continue
                    except Exception as inner:
                        logger.debug(f"Skipping XObject item: {inner}")
                        continue

        if not ocr_text:
            return "[WARNING] OCR ran but found no text. The PDF might be image-only or low quality."

        return "\n".join(ocr_text)

    except Exception as e:
        logger.error(f"OCR failed: {e}")
        if "tesseract" in str(e).lower():
            return "[WARNING] Tesseract-OCR not available or not in PATH."
        return f"[WARNING] OCR failed: {e}"

def read_resume_file(file_bytes: bytes, filename: str) -> str:
    filename = (filename or "").lower()
    raw_text = ""
    method_used = "none"

    if filename.endswith(".pdf"):
        logger.info(f"Processing PDF: {filename}")
        raw_text = extract_text_with_pdfminer(file_bytes)
        if raw_text and len(raw_text.strip()) > 50:
            method_used = "pdfminer.six"
        else:
            logger.info("pdfminer result short or empty — trying PyPDF2")
            raw_text = extract_text_with_pypdf2(file_bytes)
            if raw_text and len(raw_text.strip()) > 20:
                method_used = "PyPDF2"
            else:
                logger.info("PyPDF2 text short/empty — attempting OCR")
                ocr_result = extract_text_with_ocr(file_bytes)
                if isinstance(ocr_result, str) and "[WARNING]" in ocr_result:
                    return ocr_result
                if ocr_result and len(ocr_result.strip()) > 20:
                    raw_text = ocr_result
                    method_used = "OCR (Tesseract)"
                else:
                    return "[WARNING] PDF appears scanned/empty and OCR found no text. (Ensure Tesseract is installed or paste text directly.)"

    elif filename.endswith((".txt", ".md")):
        try:
            raw_text = file_bytes.decode("utf-8", errors="ignore")
            method_used = "utf-8"
        except Exception:
            return "[WARNING] Could not decode text file."

    else:
        try:
            raw_text = file_bytes.decode("utf-8", errors="ignore")
            method_used = "fallback"
        except Exception:
            return "[WARNING] Unsupported file type or encoding."

    cleaned = normalize_text(raw_text)
    if not cleaned or len(cleaned) < 10:
        return "[WARNING] Extracted text too short."

    logger.info(f"Extraction success: {method_used} ({len(cleaned)} chars)")
    return cleaned
