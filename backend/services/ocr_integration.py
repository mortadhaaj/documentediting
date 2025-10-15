"""
OCR Integration Module
Using Tesseract for now - user can replace with their custom OCR model later
"""

from PIL import Image
import pytesseract
import numpy as np

class OCRIntegration:
    """
    OCR wrapper - currently using Tesseract, user can replace with custom model
    """

    def __init__(self, ocr_model=None):
        """
        Initialize OCR

        Args:
            ocr_model: Optional custom OCR model (for future integration)
        """
        self.ocr_model = ocr_model
        self.use_custom = ocr_model is not None

    def extract_text(self, image):
        """
        Extract text from an image crop

        Args:
            image: PIL Image object (cropped region)

        Returns:
            str: Extracted text
        """
        if self.use_custom:
            # User's custom OCR model
            return self._custom_ocr(image)
        else:
            # Use Tesseract
            return self._tesseract_ocr(image)

    def _tesseract_ocr(self, image):
        """Extract text using Tesseract OCR"""
        try:
            # Support both English and Arabic
            text = pytesseract.image_to_string(image, lang='eng+ara')
            return text.strip()
        except Exception as e:
            print(f"Tesseract OCR error: {str(e)}")
            return ""

    def _custom_ocr(self, image):
        """Placeholder for custom OCR model"""
        # TODO: User should implement their OCR model call here
        # Example:
        # image_array = np.array(image)
        # text = self.ocr_model.predict(image_array)
        # return text
        return "[Custom OCR not implemented yet]"

    def set_model(self, ocr_model):
        """
        Set custom OCR model

        Args:
            ocr_model: User's OCR model instance
        """
        self.ocr_model = ocr_model
        self.use_custom = True
