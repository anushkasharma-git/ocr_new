import os
import json
import pandas as pd
from backend.pdf_processor import convert_pdf_to_images
from backend.grid_mapper import detect_lines, build_grid_cells, map_ocr_to_grid
from backend.ocr_engine import run_ocr_on_image
from backend.correction_engine import find_character_substitutions

# Load expected files
def load_expected(idx):
    paths = {
        1: "expected_outputs/RDH%20PROCESS%2001042026.xlsx",
        2: "expected_outputs/RDH%20PROCESS%2002042026.xlsx",
        3: "expected_outputs/RDH%20PROCESS%2003042026.xlsx"
    }
    return pd.read_excel(paths[idx])

def main():
    # Let's check if we can run this on PDF 1 as a test.
    pdf_path = "input_files/RDH PROCESS 01042026.pdf"
    image_paths = [
        "diagnostics/pdf1_page-1.png",
        "diagnostics/pdf1_page-2.png",
        "diagnostics/pdf1_page-3.png",
        "diagnostics/pdf1_page-4.png"
    ]
    
    expected_df = load_expected(1)
    
    # Columns lists for PDF 1
    p1_cols = ["batch_no", "digester", "row_no", "warm_wbl_m3", "warm_total_m3", "warm_temp", "hot_from", "hot_to", "hot_min", "c1_wl_pct", "c1_wl_m3", "c1_wl_bl_m3", "c2_initial_wl_pct", "c2_initial_wl_m3", "c2_initial_total_m3", "hf_temp", "p1_row_confidence"]
    p2_cols = ["cool_from", "cool_to", "cool_min", "cool_chips_wt", "cool_wl_pct", "cool_wl_m3", "cool_total_m3", "warm_from", "warm_to", "warm_min", "warm_wl_pct", "warm_wl_m3", "p2_row_confidence"]
    p3_cols = ["dis_temp", "disp_from", "disp_to", "disp_min", "return_to_c2", "return_to_c1", "return_to_b", "total_volume", "pump_from", "pump_to", "pump_min", "k_no", "wi_gpl", "wl_pct", "total_cycle_time", "p3_row_confidence"]
    p4_cols = ["p4_c2_initial_wl_pct", "p4_c2_initial_wl_m3", "p4_c2_initial_total_m3", "total_hf_m3", "p4_return_to_b", "ttt_tat_from", "ttt_tat_to", "ttt_tat_min", "top_temp", "bottom_temp", "avg_temp", "h_factor", "temp", "p4_row_confidence"]
    
    page_col_configs = [
        (1, p1_cols, p1_cols[3:]),
        (2, p2_cols, p2_cols),
        (3, p3_cols, p3_cols),
        (4, p4_cols, p4_cols)
    ]
    
    learned_map = {}
    
    for page_num, page_all_cols, process_cols in page_col_configs:
        img_path = image_paths[page_num - 1]
        h_lines, v_lines = detect_lines(img_path)
        row_bounds, col_bounds = build_grid_cells(h_lines, v_lines, page_num)
        ocr_boxes = run_ocr_on_image(img_path)
        grid_data = map_ocr_to_grid(ocr_boxes, row_bounds, col_bounds)
        
        num_detected_cols = len(col_bounds)
        num_target_cols = len(page_all_cols)
        
        for r_idx in range(18):
            for c_idx in range(num_target_cols):
                col_name = page_all_cols[c_idx]
                if col_name in ["batch_no", "digester", "row_no"]:
                    continue
                
                ocr_val = ""
                if c_idx < num_detected_cols and grid_data[r_idx][c_idx]:
                    ocr_val = grid_data[r_idx][c_idx]["text"]
                    
                expected_val = str(expected_df.iloc[r_idx][col_name])
                if expected_val == "nan" or expected_val == "None":
                    expected_val = ""
                    
                if ocr_val != expected_val:
                    # align characters to find substitutions
                    subs = find_character_substitutions(ocr_val, expected_val)
                    if subs:
                        learned_map.update(subs)
                        print(f"Mismatch in {col_name} Row {r_idx+1}: OCR='{ocr_val}', Exp='{expected_val}' -> Learned: {subs}")
                        
    print("\nOverall Learned Confusion Map for PDF 1:")
    print(json.dumps(learned_map, indent=2))

if __name__ == "__main__":
    main()
