"""
OCR service for extracting text from medical reports and prescriptions.
"""
import os
import logging
import tempfile
from typing import Optional, Dict, Any
from PIL import Image
import pytesseract
from pdf2image import convert_from_path
from PyPDF2 import PdfReader
from django.conf import settings

logger = logging.getLogger(__name__)


class OCRService:
    """Service for OCR text extraction from medical documents."""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Initialize OCR service.
        
        Args:
            tesseract_path: Path to Tesseract executable (if not in PATH)
        """
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        self.supported_image_formats = ['png', 'jpg', 'jpeg', 'tiff', 'bmp', 'gif']
        self.supported_pdf_formats = ['pdf']
    
    def extract_from_image(self, image_path: str) -> Dict[str, Any]:
        """
        Extract text from an image file using Tesseract OCR.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Open image
            image = Image.open(image_path)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(
                image,
                lang='eng',
                config='--psm 6'  # Assume uniform block of text
            )
            
            # Get confidence scores
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            confidence_scores = [float(conf) for conf in data['conf'] if conf != '-1']
            avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
            
            return {
                'success': True,
                'text': text.strip(),
                'confidence': avg_confidence,
                'page_count': 1,
                'method': 'tesseract_ocr'
            }
            
        except Exception as e:
            logger.error(f"OCR extraction failed for image {image_path}: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'text': None
            }
    
    def extract_from_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract text from a PDF file.
        
        First tries direct text extraction, falls back to OCR if needed.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Try direct text extraction first
            text_content = self._extract_pdf_text_direct(pdf_path)
            
            if text_content and len(text_content.strip()) > 100:
                # Sufficient text extracted directly
                return {
                    'success': True,
                    'text': text_content,
                    'confidence': 100.0,
                    'page_count': len(PdfReader(pdf_path).pages),
                    'method': 'direct_extraction'
                }
            
            # Fall back to OCR if direct extraction failed or yielded little text
            logger.info(f"Direct extraction insufficient for {pdf_path}, using OCR")
            return self._extract_pdf_ocr(pdf_path)
            
        except Exception as e:
            logger.error(f"PDF extraction failed for {pdf_path}: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'text': None
            }
    
    def _extract_pdf_text_direct(self, pdf_path: str) -> Optional[str]:
        """
        Extract text directly from PDF using PyPDF2.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            reader = PdfReader(pdf_path)
            text_content = []
            
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_content.append(text)
            
            return '\n\n'.join(text_content)
            
        except Exception as e:
            logger.error(f"Direct PDF text extraction failed: {str(e)}")
            return None
    
    def _extract_pdf_ocr(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract text from PDF using OCR on each page.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Convert PDF to images
            images = convert_from_path(
                pdf_path,
                dpi=300,
                first_page=None,
                last_page=None
            )
            
            text_content = []
            confidence_scores = []
            
            for i, image in enumerate(images):
                # Extract text from each page
                text = pytesseract.image_to_string(
                    image,
                    lang='eng',
                    config='--psm 6'
                )
                
                # Get confidence
                data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
                page_confidences = [float(conf) for conf in data['conf'] if conf != '-1']
                if page_confidences:
                    confidence_scores.append(sum(page_confidences) / len(page_confidences))
                
                text_content.append(f"--- Page {i + 1} ---\n{text}")
            
            avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
            
            return {
                'success': True,
                'text': '\n\n'.join(text_content),
                'confidence': avg_confidence,
                'page_count': len(images),
                'method': 'pdf_ocr'
            }
            
        except Exception as e:
            logger.error(f"PDF OCR extraction failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'text': None
            }
    
    def extract_text(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """
        Extract text from a file based on its type.
        
        Args:
            file_path: Path to the file
            file_type: Type of file ('pdf' or 'image')
            
        Returns:
            Dictionary with extracted text and metadata
        """
        if file_type == 'pdf':
            return self.extract_from_pdf(file_path)
        elif file_type == 'image':
            return self.extract_from_image(file_path)
        else:
            return {
                'success': False,
                'error': f"Unsupported file type: {file_type}",
                'text': None
            }
    
    def preprocess_image(self, image_path: str) -> Image.Image:
        """
        Preprocess image for better OCR results.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Preprocessed PIL Image
        """
        image = Image.open(image_path)
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Enhance contrast
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2.0)
        
        # Resize if too small
        width, height = image.size
        if width < 300 or height < 300:
            scale = max(300 / width, 300 / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return image
