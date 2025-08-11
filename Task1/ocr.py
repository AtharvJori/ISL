import os
import easyocr
import pandas as pd

# Initialize EasyOCR reader
reader = easyocr.Reader(['en'], gpu=False)

def ocr_easyocr(image_path):
    """Perform OCR on an image and return extracted text."""
    result = reader.readtext(image_path, detail=0)
    return "\n".join(result)

def batch_ocr_easyocr(input_root, output_root):
    """Process all images in directory, save OCR results to a CSV with categories."""
    # List to store OCR results
    ocr_results = []
    
    for category in os.listdir(input_root):
        category_path = os.path.join(input_root, category)
        if not os.path.isdir(category_path):
            continue
            
        for file in os.listdir(category_path):
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                image_path = os.path.join(category_path, file)
                try:
                    text = ocr_easyocr(image_path)
                except Exception as e:
                    text = f"Error: {e}"
                
                # Store results with image name, category, and text
                ocr_results.append({
                    'category': category,
                    'image_name': file,  # Just the filename (optional: f"{category}/{file}")
                    'text': text
                })
                print(f"Processed: {category}/{file}")
    
    # Create DataFrame and save as CSV
    df = pd.DataFrame(ocr_results)
    os.makedirs(output_root, exist_ok=True)
    output_csv = os.path.join(output_root, 'easyocr_results.csv')
    df.to_csv(output_csv, index=False)
    print(f"Saved OCR results to: {output_csv}")

if __name__ == "__main__":
    input_dir = "dataset/datasets/"
    output_dir = "output/raw_text"
    batch_ocr_easyocr(input_dir, output_dir)

import os
import pytesseract
from PIL import Image
import pandas as pd
from pathlib import Path

# Set Tesseract path (if not in system PATH)
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Windows example

def ocr_pytesseract(image_path):
    """Perform OCR using PyTesseract."""
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        return text.strip()
    except Exception as e:
        return f"Error: {e}"

def batch_ocr_pytesseract(input_root, output_root):
    """Process images with PyTesseract, skipping already processed ones."""
    # Check for existing results
    output_csv = Path(output_root) / 'pytesseract_results.csv'
    if output_csv.exists():
        df_existing = pd.read_csv(output_csv)
        processed_files = set(df_existing['image_name'].tolist())
    else:
        df_existing = pd.DataFrame(columns=['category', 'image_name', 'text'])
        processed_files = set()
    
    # Process new images
    new_results = []
    for category in os.listdir(input_root):
        category_path = Path(input_root) / category
        if not category_path.is_dir():
            continue
            
        for file in os.listdir(category_path):
            if not file.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
                
            if file in processed_files:
                print(f"Skipping already processed: {category}/{file}")
                continue
                
            image_path = category_path / file
            text = ocr_pytesseract(str(image_path))
            
            new_results.append({
                'category': category,
                'image_name': file,
                'text': text
            })
            print(f"Processed: {category}/{file}")
    
    # Combine and save results
    if new_results:
        df_new = pd.DataFrame(new_results)
        df_final = pd.concat([df_existing, df_new], ignore_index=True)
        os.makedirs(output_root, exist_ok=True)
        df_final.to_csv(output_csv, index=False)
        print(f"Saved {len(new_results)} new results to: {output_csv}")
    else:
        print("No new images to process.")

if __name__ == "__main__":
    input_dir = "dataset/datasets/"
    output_dir = "output/raw_text"
    batch_ocr_pytesseract(input_dir, output_dir)