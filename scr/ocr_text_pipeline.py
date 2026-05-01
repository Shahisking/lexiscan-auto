

import re
import os
from pathlib import Path
import cv2
import pytesseract
from PIL import Image
import pdfplumber
from pdf2image import convert_from_path


def extract_text_pdf(file_path):

    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += str(extracted) + "\n"
    return text


def detect_pdf_type(file_path):

    extracted_text = extract_text_pdf(file_path)
    
    # If extracted text is minimal/empty, it's likely scanned
    if not extracted_text or len(extracted_text.strip()) < 50:
        return 'scanned'
    else:
        return 'text-based'


def pdf_to_images(file_path, output_dir='pdf_images'):

    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    images = convert_from_path(file_path)
    saved_paths = []
    
    for i, img in enumerate(images):
        output_path = os.path.join(output_dir, f"page_{i}.png")
        img.save(output_path)
        saved_paths.append(output_path)
        print(f"✓ Saved: {output_path}")
    
    return saved_paths


def ocr_image(image_path):

    # Read image
    img = cv2.imread(image_path)
    
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply OCR
    text = pytesseract.image_to_string(gray)
    return text


def clean_text(text):

    # Remove multiple newlines and replace with space
    text = re.sub(r'\n+', ' ', text)
    
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def process_pdf(file_path, output_dir='pdf_output', use_ocr=None):

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Auto-detect PDF type if not specified
    if use_ocr is None:
        pdf_type = detect_pdf_type(file_path)
        use_ocr = (pdf_type == 'scanned')
    else:
        pdf_type = 'scanned' if use_ocr else 'text-based'
    
    print(f"📄 Processing: {file_path}")
    print(f"📊 PDF Type: {pdf_type}")
    
    # Extract text
    if use_ocr:
        print("🔄 Converting PDF to images...")
        image_paths = pdf_to_images(file_path, os.path.join(output_dir, 'images'))
        
        print("🧠 Running OCR on images...")
        raw_text = ""
        for img_path in image_paths:
            page_text = ocr_image(img_path)
            raw_text += page_text + "\n"
        method_used = 'OCR (Tesseract)'
    else:
        print("📖 Extracting text from PDF...")
        raw_text = extract_text_pdf(file_path)
        method_used = 'pdfplumber'
    
    # Clean text
    print("✨ Cleaning text...")
    cleaned_text = clean_text(raw_text)
    
    # Save results
    output_file = os.path.join(output_dir, 'extracted_text.txt')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(cleaned_text)
    
    print(f"✅ Saved cleaned text to: {output_file}")
    
    return {
        'pdf_type': pdf_type,
        'raw_text': raw_text,
        'cleaned_text': cleaned_text,
        'method_used': method_used,
        'output_file': output_file
    }


if __name__ == "__main__":
    # Example usage
    pdf_file = "Contract_1.pdf"
    
    if os.path.exists(pdf_file):
        result = process_pdf(pdf_file)
        print(f"\n📋 Results Summary:")
        print(f"Method: {result['method_used']}")
        print(f"Text Length: {len(result['cleaned_text'])} characters")
        print(f"\nFirst 500 characters of cleaned text:\n{result['cleaned_text'][:500]}")
    else:
        print(f"PDF file not found: {pdf_file}")
