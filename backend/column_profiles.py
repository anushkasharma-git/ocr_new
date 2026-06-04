# Column profile definitions to validate values and format output
# Each column profile dictates the expected type, range, and display formatting.

COLUMN_PROFILES = {
    # Page 1 Columns
    "batch_no": {"type": "integer", "min": 1, "max": 1000},
    "digester": {"type": "string", "allowed": ["I", "II", "III", "IV"]},
    "row_no": {"type": "integer", "min": 1, "max": 18},
    "warm_wbl_m3": {"type": "ratio", "min_val": 0, "max_val": 300},
    "warm_total_m3": {"type": "ratio", "min_val": 0, "max_val": 300},
    "warm_temp": {"type": "integer", "min": 0, "max": 200},
    "hot_from": {"type": "time"},
    "hot_to": {"type": "time"},
    "hot_min": {"type": "integer", "min": 0, "max": 200},
    "c1_wl_pct": {"type": "float", "min": 0.0, "max": 10.0, "precision": 1},
    "c1_wl_m3": {"type": "ratio", "min_val": 0, "max_val": 50},
    "c1_wl_bl_m3": {"type": "ratio", "min_val": 0, "max_val": 100},
    "c2_initial_wl_pct": {"type": "float", "min": 0.0, "max": 10.0, "precision": 2},
    "c2_initial_wl_m3": {"type": "ratio", "min_val": 0, "max_val": 50},
    "c2_initial_total_m3": {"type": "ratio", "min_val": 0, "max_val": 200},
    "hf_temp": {"type": "integer", "min": 0, "max": 200},
    "p1_row_confidence": {"type": "confidence"},

    # Page 2 Columns
    "cool_from": {"type": "time"},
    "cool_to": {"type": "time"},
    "cool_min": {"type": "integer", "min": 0, "max": 200},
    "cool_chips_wt": {"type": "string"},
    "cool_wl_pct": {"type": "float", "min": 0.0, "max": 10.0, "precision": 1},
    "cool_wl_m3": {"type": "ratio", "min_val": 0, "max_val": 50},
    "cool_total_m3": {"type": "ratio", "min_val": 0, "max_val": 200},
    "warm_from": {"type": "time"},
    "warm_to": {"type": "time"},
    "warm_min": {"type": "integer", "min": 0, "max": 200},
    "warm_wl_pct": {"type": "float", "min": 0.0, "max": 50.0, "precision": 1},
    "warm_wl_m3": {"type": "ratio", "min_val": 0, "max_val": 50},
    "p2_row_confidence": {"type": "confidence"},

    # Page 3 Columns
    "dis_temp": {"type": "ratio", "min_val": 0, "max_val": 250},
    "t_b": {"type": "string"},  # Optional, usually blank
    "disp_from": {"type": "time"},
    "disp_to": {"type": "time"},
    "disp_min": {"type": "integer", "min": 0, "max": 200},
    "return_to_c2": {"type": "ratio", "min_val": 0, "max_val": 200},
    "return_to_c1": {"type": "ratio", "min_val": 0, "max_val": 200},
    "return_to_b": {"type": "ratio", "min_val": 0, "max_val": 200},
    "total_volume": {"type": "ratio", "min_val": 0, "max_val": 400},
    "pump_from": {"type": "time"},
    "pump_to": {"type": "time"},
    "pump_min": {"type": "integer", "min": 0, "max": 200},
    "k_no": {"type": "float", "min": 0.0, "max": 50.0, "precision": 1},
    "wi_gpl": {"type": "float", "min": 0.0, "max": 200.0, "precision": 1},
    "wl_pct": {"type": "float", "min": 0.0, "max": 50.0, "precision": 1},
    "total_cycle_time": {"type": "ratio", "min_val": 0, "max_val": 500},
    "p3_row_confidence": {"type": "confidence"},

    # Page 4 Columns
    "p4_c2_initial_wl_pct": {"type": "float", "min": 0.0, "max": 50.0, "precision": 2},
    "p4_c2_initial_wl_m3": {"type": "ratio", "min_val": 0, "max_val": 150},
    "p4_c2_initial_total_m3": {"type": "ratio", "min_val": 0, "max_val": 300},
    "total_hf_m3": {"type": "ratio", "min_val": 0, "max_val": 300},
    "p4_return_to_b": {"type": "ratio", "min_val": 0, "max_val": 300},
    "ttt_tat_from": {"type": "time"},
    "ttt_tat_to": {"type": "time"},
    "ttt_tat_min": {"type": "integer", "min": 0, "max": 300},
    "top_temp": {"type": "integer", "min": 0, "max": 250},
    "bottom_temp": {"type": "ratio", "min_val": 0, "max_val": 250},
    "avg_temp": {"type": "integer", "min": 0, "max": 250},
    "h_factor": {"type": "ratio", "min_val": 0, "max_val": 1500},
    "temp": {"type": "integer", "min": 0, "max": 250},
    "p4_row_confidence": {"type": "confidence"}
}
