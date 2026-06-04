import cv2
import numpy as np
import os
import json

def detect_lines(img_path, diagnostics_dir="diagnostics"):
    """
    Loads image, applies thresholding, and finds horizontal & vertical lines.
    Saves diagnostic line images.
    Returns horizontal and vertical line masks.
    """
    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Could not load image: {img_path}")
        
    # Thresholding
    _, thresh = cv2.threshold(img, 150, 255, cv2.THRESH_BINARY_INV)
    
    # Kernel sizes
    horizontal_size = img.shape[1] // 40
    vertical_size = img.shape[0] // 40
    
    h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (horizontal_size, 1))
    v_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, vertical_size))
    
    # Detect lines
    h_lines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, h_kernel)
    v_lines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, v_kernel)
    
    # Save line images for debugging
    base_name = os.path.splitext(os.path.basename(img_path))[0]
    gd_dir = os.path.join(diagnostics_dir, "grid_detection")
    os.makedirs(gd_dir, exist_ok=True)
    
    cv2.imwrite(os.path.join(gd_dir, f"{base_name}_lines_h.png"), h_lines)
    cv2.imwrite(os.path.join(gd_dir, f"{base_name}_lines_v.png"), v_lines)
    
    return h_lines, v_lines

def find_peaks(proj, min_dist=15, threshold_factor=0.15):
    """
    Finds peaks in projection profile.
    """
    max_val = np.max(proj)
    if max_val == 0:
        return []
    threshold = max_val * threshold_factor
    coords = []
    i = 0
    while i < len(proj):
        if proj[i] > threshold:
            peak_val = proj[i]
            peak_idx = i
            j = i + 1
            while j < len(proj) and proj[j] > threshold:
                if proj[j] > peak_val:
                    peak_val = proj[j]
                    peak_idx = j
                j += 1
            coords.append(peak_idx)
            i = j + min_dist
        else:
            i += 1
    return coords

def build_grid_cells(h_lines, v_lines, page_num):
    """
    Extracts row (Y) and column (X) bounds for the 18 data rows.
    Returns:
      row_bounds: list of tuples (y_top, y_bottom) for the 18 data rows.
      col_bounds: list of tuples (x_left, x_right) for columns.
    """
    h_proj = np.sum(h_lines, axis=1)
    v_proj = np.sum(v_lines, axis=0)
    
    y_coords = find_peaks(h_proj, min_dist=20, threshold_factor=0.15)
    x_coords = find_peaks(v_proj, min_dist=15, threshold_factor=0.15)
    
    # We filter row coordinate coordinates.
    # Typically, the 18 rows lie in the upper half/two-thirds of the page (from y~330 to y~1200)
    # Let's locate the row region.
    # The header boundaries end around y=330.
    # Let's find the first data row start.
    data_y_coords = [y for y in y_coords if 280 < y < 1300]
    
    # We expect 19 horizontal lines defining 18 rows of data
    if len(data_y_coords) >= 19:
        # We take the first 19 peaks in the range
        row_y = sorted(data_y_coords)[:19]
    else:
        # Interpolate if some lines are missing
        y_start = min(data_y_coords) if data_y_coords else 336
        y_end = max(data_y_coords) if len(data_y_coords) > 1 else 1152
        if y_end - y_start < 400: # invalid range fallback
            y_start, y_end = 336, 1152
        row_height = (y_end - y_start) / 18.0
        row_y = [int(y_start + i * row_height) for i in range(19)]
        
    row_bounds = [(row_y[i], row_y[i+1]) for i in range(18)]
    
    # We clean vertical coordinates to get the column boundaries.
    # Typically, the table starts around x=60 and ends around x=1420
    table_x_coords = sorted([x for x in x_coords if x > 5])
    
    # Filter very close lines
    filtered_x = []
    for x in table_x_coords:
        if not filtered_x or x - filtered_x[-1] > 15:
            filtered_x.append(x)
            
    col_bounds = [(filtered_x[i], filtered_x[i+1]) for i in range(len(filtered_x)-1)]
    
    return row_bounds, col_bounds

def map_ocr_to_grid(ocr_boxes, row_bounds, col_bounds):
    """
    ocr_boxes: list of dictionaries: {'text': str, 'conf': float, 'bbox': [[x,y], [x,y]...]}
    row_bounds: list of (y_top, y_bottom) for the 18 rows
    col_bounds: list of (x_left, x_right) for columns
    
    Returns:
      grid_data: 2D list of shape (18, num_columns) containing list of OCR matches:
                 {'text': str, 'conf': float} or None
    """
    num_rows = len(row_bounds)
    num_cols = len(col_bounds)
    
    # Initialize grid
    grid = [[[] for _ in range(num_cols)] for _ in range(num_rows)]
    
    for box in ocr_boxes:
        bbox = box['bbox']
        # Centroid
        cx = sum(p[0] for p in bbox) / 4.0
        cy = sum(p[1] for p in bbox) / 4.0
        
        # Find which row and column this centroid fits in
        matched_row = -1
        for r_idx, (y_top, y_bottom) in enumerate(row_bounds):
            # Allow slight padding
            if y_top - 5 <= cy <= y_bottom + 5:
                matched_row = r_idx
                break
                
        matched_col = -1
        for c_idx, (x_left, x_right) in enumerate(col_bounds):
            if x_left - 5 <= cx <= x_right + 5:
                matched_col = c_idx
                break
                
        if matched_row != -1 and matched_col != -1:
            grid[matched_row][matched_col].append(box)
            
    # Resolve multiple matches inside a single cell (merge text left-to-right)
    resolved_grid = [[None for _ in range(num_cols)] for _ in range(num_rows)]
    for r in range(num_rows):
        for c in range(num_cols):
            cell_boxes = grid[r][c]
            if cell_boxes:
                # Sort left to right
                cell_boxes.sort(key=lambda b: sum(p[0] for p in b['bbox']))
                merged_text = " ".join(b['text'] for b in cell_boxes)
                avg_conf = sum(b['conf'] for b in cell_boxes) / len(cell_boxes)
                resolved_grid[r][c] = {"text": merged_text, "conf": avg_conf}
                
    return resolved_grid
