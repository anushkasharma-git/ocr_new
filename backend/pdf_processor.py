import os
import shutil
import subprocess
from pdf2image import convert_from_path

def convert_pdf_to_images(pdf_path, diagnostics_dir="diagnostics"):
    """
    Converts PDF pages to PNG images and saves them in diagnostics/pages/ folder.
    Returns a list of absolute paths to the saved images.
    """
    pages_dir = os.path.join(diagnostics_dir, "pages")
    os.makedirs(pages_dir, exist_ok=True)
    
    # We clean the pages directory for a fresh run
    for f in os.listdir(pages_dir):
        file_path = os.path.join(pages_dir, f)
        try:
            if os.path.isfile(file_path):
                os.unlink(file_path)
        except Exception as e:
            print(f"Error cleaning {file_path}: {e}")
            
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    print(f"Converting PDF: {pdf_path} (Base: {base_name})")
    
    # Use pdf2image to convert all pages of the PDF
    # Since pdftoppm (poppler) is pre-installed in the path, it should run directly.
    try:
        images = convert_from_path(pdf_path, dpi=150)
    except Exception as e:
        print(f"Error converting using convert_from_path: {e}. Attempting direct pdftoppm CLI execution...")
        # Fallback to direct pdftoppm subprocess execution if python library has issues
        temp_prefix = os.path.join(pages_dir, f"{base_name}_page")
        subprocess.run(["pdftoppm", "-png", "-r", "150", pdf_path, temp_prefix], check=True)
        # Find generated files
        image_files = sorted([
            os.path.join(pages_dir, f) for f in os.listdir(pages_dir)
            if f.startswith(f"{base_name}_page") and f.endswith(".png")
        ])
        return [os.path.abspath(f) for f in image_files]
        
    image_paths = []
    for idx, img in enumerate(images):
        page_num = idx + 1
        img_name = f"{base_name}_page-{page_num}.png"
        img_path = os.path.join(pages_dir, img_name)
        img.save(img_path, "PNG")
        image_paths.append(os.path.abspath(img_path))
        print(f"Saved PDF page {page_num} to {img_path}")
        
    return image_paths
