"""PDF text extraction service using PyMuPDF"""
import logging
import fitz

logger = logging.getLogger(__name__)


class PDFExtractionError(Exception):
    """Custom exception for PDF extraction errors"""
    pass


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from PDF file using PyMuPDF (fitz)
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Extracted text from the PDF
        
    Raises:
        PDFExtractionError: If extraction fails
    """
    if not pdf_path.lower().endswith('.pdf'):
        raise PDFExtractionError('Unsupported file type. Please upload a PDF.')

    try:
        # Open PDF document
        document = fitz.open(pdf_path)
        logger.info(f'Successfully opened PDF: {pdf_path}')
    except fitz.FileError as exc:
        logger.error(f'Failed to open PDF file: {pdf_path}', exc_info=True)
        raise PDFExtractionError('Unable to open PDF. The file may be corrupted or unsupported.') from exc
    except Exception as exc:
        logger.error(f'Unexpected error opening PDF: {pdf_path}', exc_info=True)
        raise PDFExtractionError('An unexpected error occurred while opening the PDF.') from exc

    # Extract text from all pages
    text_pages = []
    try:
        page_count = document.page_count
        
        if page_count == 0:
            raise PDFExtractionError('The PDF file contains no pages.')
        
        for page_num in range(page_count):
            try:
                page = document[page_num]
                page_text = page.get_text()
                if page_text:
                    text_pages.append(page_text)
            except Exception as exc:
                logger.warning(f'Error extracting text from page {page_num + 1}: {str(exc)}')
                continue
        
        document.close()
        
    except Exception as exc:
        document.close()
        logger.error(f'Error extracting text from PDF: {pdf_path}', exc_info=True)
        raise PDFExtractionError('An error occurred while extracting text from the PDF.') from exc

    # Combine all text
    content = '\n'.join(text_pages).strip()
    
    if not content:
        raise PDFExtractionError('The uploaded PDF contains no readable text.')
    
    logger.info(f'Successfully extracted {len(content)} characters from PDF')
    return content

