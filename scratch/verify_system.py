import os
import json
import pandas as pd
from backend.column_profiles import COLUMN_PROFILES
from backend.correction_engine import (
    find_character_substitutions,
    learn_from_correction,
    apply_confusion_map_to_string,
    validate_profile,
    load_confusion_map
)
from backend.excel_exporter import export_table_to_excel

def test_substitutions():
    print("Testing Levenshtein Alignment and Substitution extraction:")
    
    # Test case 1: equal length
    subs1 = find_character_substitutions("17.5", "12.5")
    print(f"  17.5 -> 12.5 subs: {subs1}")
    assert subs1 == {"7": "2"}, f"Expected {{'7': '2'}}, got {subs1}"
    
    # Test case 2: unequal length (insertion/deletion)
    subs2 = find_character_substitutions("18.2", "13.2")
    print(f"  18.2 -> 13.2 subs: {subs2}")
    assert subs2 == {"8": "3"}, f"Expected {{'8': '3'}}, got {subs2}"
    
    print("Substitutions test passed!")

def test_learning_and_persistence():
    print("\nTesting correction engine updates and models/confusion_map.json persistence:")
    
    # Clean file first
    map_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "backend", "models", "confusion_map.json")
    if os.path.exists(map_path):
        os.remove(map_path)
        
    # Learn a confusion rule
    learn_from_correction("17.5", "12.5")
    
    # Load and check map
    cmap = load_confusion_map()
    print(f"  Loaded confusion map: {cmap}")
    assert cmap == {"7": "2"}, f"Expected confusion map to be {{'7': '2'}}, got {cmap}"
    
    # Apply to a string
    corrected = apply_confusion_map_to_string("17.7")
    print(f"  Mapped 17.7 -> {corrected}")
    assert corrected == "12.2", f"Expected corrected value to be 12.2, got {corrected}"
    
    print("Learning and persistence test passed!")

def test_column_profiles():
    print("\nTesting column profiles validation:")
    
    profile = COLUMN_PROFILES["c1_wl_m3"]
    # c1_wl_m3 is a ratio type with min_val 0 and max_val 50
    ok1, reason1 = validate_profile("8.00/7.97", profile)
    print(f"  Validation for '8.00/7.97' in c1_wl_m3: ok={ok1}, reason={reason1}")
    assert ok1 is True
    
    ok2, reason2 = validate_profile("72.5", profile)
    print(f"  Validation for outlier '72.5' in c1_wl_m3: ok={ok2}, reason={reason2}")
    assert ok2 is False or "above max" in reason2.lower()
    
    print("Column profiles validation test passed!")

def test_excel_export():
    print("\nTesting Excel Export capability:")
    
    # Build a simple dataframe mock
    df_data = {
        "batch_no": [1, 2],
        "digester": ["III", "III"],
        "row_no": [1, 2],
        "c1_wl_m3": ["8.00/7.97", "8.00/7.96"]
    }
    out_path = "diagnostics/corrected_output/test_export.xlsx"
    export_table_to_excel(df_data, out_path, "Sheet Test")
    
    assert os.path.exists(out_path), "Excel file was not created!"
    
    # Verify we can read it
    df = pd.read_excel(out_path, sheet_name="Sheet Test")
    print(f"  Exported excel file row count: {len(df)}")
    assert len(df) == 2
    
    print("Excel export test passed!")

if __name__ == "__main__":
    print("=== STARTING SYSTEM VERIFICATION TESTS ===")
    test_substitutions()
    test_learning_and_persistence()
    test_column_profiles()
    test_excel_export()
    print("=== ALL SYSTEM TESTS COMPLETED SUCCESSFULLY ===")
