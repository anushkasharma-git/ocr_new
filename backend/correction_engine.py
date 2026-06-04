import os
import json
import numpy as np
from backend.column_profiles import COLUMN_PROFILES

CONFUSION_MAP_PATH = os.path.join(os.path.dirname(__file__), "models", "confusion_map.json")

def load_confusion_map():
    os.makedirs(os.path.dirname(CONFUSION_MAP_PATH), exist_ok=True)
    if os.path.exists(CONFUSION_MAP_PATH):
        try:
            with open(CONFUSION_MAP_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading confusion map: {e}")
    return {}

def save_confusion_map(confusion_map):
    os.makedirs(os.path.dirname(CONFUSION_MAP_PATH), exist_ok=True)
    try:
        with open(CONFUSION_MAP_PATH, "w", encoding="utf-8") as f:
            json.dump(confusion_map, f, indent=2)
    except Exception as e:
        print(f"Error saving confusion map: {e}")

def find_character_substitutions(ocr_str, correct_str):
    """
    Finds character substitutions from ocr_str to correct_str.
    Uses Levenshtein backtracking for robust alignment.
    """
    subs = {}
    if len(ocr_str) == len(correct_str):
        for o, c in zip(ocr_str, correct_str):
            if o != c:
                subs[o] = c
    else:
        m, n = len(ocr_str), len(correct_str)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j
            
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if ocr_str[i-1] == correct_str[j-1]:
                    dp[i][j] = dp[i-1][j-1]
                else:
                    dp[i][j] = min(dp[i-1][j] + 1,
                                   dp[i][j-1] + 1,
                                   dp[i-1][j-1] + 1)
        i, j = m, n
        while i > 0 and j > 0:
            if ocr_str[i-1] == correct_str[j-1]:
                i -= 1
                j -= 1
            else:
                if dp[i][j] == dp[i-1][j-1] + 1:
                    subs[ocr_str[i-1]] = correct_str[j-1]
                    i -= 1
                    j -= 1
                elif dp[i][j] == dp[i-1][j] + 1:
                    i -= 1
                else:
                    j -= 1
    return subs

def learn_from_correction(ocr_val, correct_val):
    """
    Learns character confusions and updates models/confusion_map.json.
    """
    ocr_str = str(ocr_val)
    correct_str = str(correct_val)
    
    new_subs = find_character_substitutions(ocr_str, correct_str)
    if new_subs:
        current_map = load_confusion_map()
        current_map.update(new_subs)
        save_confusion_map(current_map)
        print(f"Learned substitutions: {new_subs}")
    return new_subs

def apply_confusion_map_to_string(text, confusion_map=None):
    if confusion_map is None:
        confusion_map = load_confusion_map()
    if not confusion_map or not text:
        return text
    res = []
    for char in str(text):
        res.append(confusion_map.get(char, char))
    return "".join(res)

def parse_numeric(val_str):
    """Utility to parse floats, ratios, etc. into floats or lists of floats"""
    if not val_str:
        return None
    val_clean = val_str.replace(" ", "").replace("-", "")
    if not val_clean:
        return None
        
    if "/" in val_clean:
        parts = val_clean.split("/")
        try:
            return [float(p) for p in parts if p]
        except ValueError:
            return None
    try:
        return float(val_clean)
    except ValueError:
        return None

def validate_profile(value_str, profile):
    """
    Validates a cell value string against its column profile.
    Returns: (is_valid, reason)
    """
    if not value_str or value_str.strip() in ["", "-", "nan", "N/A"]:
        return True, "Empty"
        
    v_type = profile.get("type")
    
    if v_type == "integer":
        try:
            val = int(float(value_str))
            if "min" in profile and val < profile["min"]:
                return False, f"Below min {profile['min']}"
            if "max" in profile and val > profile["max"]:
                return False, f"Above max {profile['max']}"
        except ValueError:
            return False, "Not an integer"
            
    elif v_type == "float":
        try:
            val = float(value_str)
            if "min" in profile and val < profile["min"]:
                return False, f"Below min {profile['min']}"
            if "max" in profile and val > profile["max"]:
                return False, f"Above max {profile['max']}"
        except ValueError:
            return False, "Not a float"
            
    elif v_type == "ratio":
        parsed = parse_numeric(value_str)
        if not parsed or not isinstance(parsed, list) or len(parsed) != 2:
            # Maybe it's a single value? Some logbooks have "170/-" or "200"
            if isinstance(parsed, float):
                val = parsed
                if "min_val" in profile and val < profile["min_val"]:
                    return False, f"Value below min {profile['min_val']}"
                if "max_val" in profile and val > profile["max_val"]:
                    return False, f"Value above max {profile['max_val']}"
                return True, "Single numeric in ratio column"
            return False, "Not a ratio (X/Y)"
        # Check range for both
        num, den = parsed
        if "min_val" in profile and (num < profile["min_val"] or den < profile["min_val"]):
            return False, "Numerator/denominator below min"
        if "max_val" in profile and (num > profile["max_val"] or den > profile["max_val"]):
            return False, "Numerator/denominator above max"
            
    elif v_type == "time":
        # Check time format (HH:MM or HH:MM:SS)
        parts = value_str.split(":")
        if len(parts) < 2:
            return False, "Invalid time format (HH:MM)"
        try:
            h = int(parts[0])
            m = int(parts[1])
            if not (0 <= h <= 24 and 0 <= m < 60):
                return False, "Hours/minutes out of bounds"
        except ValueError:
            return False, "Non-numeric in time"
            
    return True, "Valid"

def calculate_neighbor_outlier_score(row_idx, col_data):
    """
    Computes a score based on how much the cell at row_idx deviates from its neighbors.
    col_data: list of 18 values in the column.
    Returns: outlier_score (0 = similar to neighbors, 1 = huge outlier, None if not numeric).
    """
    # Find numeric equivalents for neighbors
    numeric_vals = []
    indices = []
    for i, val in enumerate(col_data):
        parsed = parse_numeric(val)
        if parsed is not None:
            # If it's a ratio, use the second value (actual) or first, let's take average
            if isinstance(parsed, list):
                parsed = sum(parsed) / len(parsed)
            numeric_vals.append(parsed)
            indices.append(i)
            
    if len(numeric_vals) < 3:
        return 0.0 # Not enough numeric data
        
    target_idx_in_nums = -1
    for idx_num, orig_idx in enumerate(indices):
        if orig_idx == row_idx:
            target_idx_in_nums = idx_num
            break
            
    if target_idx_in_nums == -1:
        return 1.0 # Current cell is non-numeric in a numeric column (suspicious!)
        
    target_val = numeric_vals[target_idx_in_nums]
    
    # Calculate median absolute deviation (MAD) of the column
    median = np.median(numeric_vals)
    mad = np.median([abs(x - median) for x in numeric_vals])
    
    if mad == 0:
        mad = 1.0 # Avoid division by zero
        
    deviation = abs(target_val - median) / mad
    
    # Deviation > 3.0 is typically considered an outlier
    outlier_score = min(deviation / 5.0, 1.0)
    return float(outlier_score)

def evaluate_cell_confidence(row_idx, col_name, cell_val, col_data, ocr_conf):
    """
    Evaluates confidence score for a cell.
    Returns: (confidence, reason, status)
      status: "High Confidence", "Review Required", "Suspicious"
    """
    profile = COLUMN_PROFILES.get(col_name, {})
    
    # Standard rule:
    # 1. Profile range check
    profile_ok, reason = validate_profile(cell_val, profile)
    if not profile_ok:
        return 0.1, f"Profile violation: {reason}", "Review Required"
        
    # If the column is not numeric/time (e.g. string or confidence columns), trust EasyOCR
    v_type = profile.get("type")
    if v_type in ["string", "confidence"] or not cell_val:
        return ocr_conf, "Non-numeric column", "High Confidence" if ocr_conf > 0.8 else "Review Required"
        
    # 2. Neighbor outlier penalty
    outlier_score = calculate_neighbor_outlier_score(row_idx, col_data)
    
    # Calculate combined score
    # Lower confidence if outlier score is high
    base_conf = ocr_conf
    if outlier_score > 0.6:
        base_conf *= (1.0 - (outlier_score - 0.6) * 2.0)
        base_conf = max(base_conf, 0.2)
        
    # Check threshold
    status = "High Confidence" if base_conf > 0.95 else "Review Required"
    
    return float(base_conf), "Evaluated", status

def generate_correction_candidates(cell_val, col_name):
    """
    Uses the persistent confusion map to generate alternative correction candidates for a cell.
    """
    confusion_map = load_confusion_map()
    if not confusion_map or not cell_val:
        return []
        
    # Apply substitutions
    corrected_str = apply_confusion_map_to_string(cell_val, confusion_map)
    
    if corrected_str == cell_val:
        return []
        
    # Validate corrected value against profile
    profile = COLUMN_PROFILES.get(col_name, {})
    profile_ok, _ = validate_profile(corrected_str, profile)
    
    if profile_ok:
        return [{
            "value": corrected_str,
            "confidence": 0.98,  # high confidence because it matches learned rules
            "method": "Confusion Map"
        }]
    return []
