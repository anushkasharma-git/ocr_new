import easyocr
import os
import json
import time

# Share a single reader instance to conserve memory and initialization time
_READER = None

def get_ocr_reader():
    global _READER
    if _READER is None:
        print("Initializing EasyOCR Reader...")
        _READER = easyocr.Reader(['en'], gpu=False)
    return _READER

def run_ocr_on_image(img_path, diagnostics_dir="diagnostics"):
    """
    Runs EasyOCR on an image.
    Saves raw OCR results to diagnostics/ocr_output/ as JSON.
    Returns:
      ocr_results: list of dicts: {'text': str, 'conf': float, 'bbox': [[x,y], [x,y]...]}
    """
    reader = get_ocr_reader()
    
    print(f"Running OCR on: {img_path}")
    start_time = time.time()
    raw_results = reader.readtext(img_path)
    print(f"OCR completed in {time.time() - start_time:.2f} seconds.")
    
    ocr_results = []
    for bbox, text, conf in raw_results:
        # Convert np types to standard python types for JSON serialization
        converted_bbox = [[int(coord[0]), int(coord[1])] for coord in bbox]
        ocr_results.append({
            "text": str(text),
            "conf": float(conf),
            "bbox": converted_bbox
        })
        
    # Save to diagnostics/ocr_output
    base_name = os.path.splitext(os.path.basename(img_path))[0]
    out_dir = os.path.join(diagnostics_dir, "ocr_output")
    os.makedirs(out_dir, exist_ok=True)
    
    out_path = os.path.join(out_dir, f"{base_name}_ocr.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(ocr_results, f, indent=2)
    print(f"Saved raw OCR JSON to {out_path}")
    
    return ocr_results
