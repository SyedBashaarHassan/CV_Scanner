import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io

class CVScanner:
    def __init__(self, file_path):
        self.file_path = file_path
        self.text = self.extract_text()

    def extract_text(self):
        """
        Extracts text from PDF.
        Falls back to OCR if PDF is image-based.
        """
        try:
            doc = fitz.open(self.file_path)
            text = ""
            for page in doc:
                page_text = page.get_text()
                if not page_text.strip():
                    # OCR fallback
                    pix = page.get_pixmap()
                    img = Image.open(io.BytesIO(pix.tobytes("png")))
                    page_text = pytesseract.image_to_string(img)
                text += page_text + "\n"
            return text.lower()
        except Exception as e:
            print("Error reading PDF:", e)
            return ""
