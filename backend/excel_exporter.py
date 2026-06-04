import pandas as pd
import openpyxl
import os

def export_table_to_excel(df_data, output_path, sheet_name="Logbook Data"):
    """
    Exports the table dataframe to an .xlsx file.
    Preserves column types, orders, and formats.
    """
    df = pd.DataFrame(df_data)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # We write to excel using openpyxl writer
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
        
    print(f"Exported Excel file successfully to {output_path}")
    return output_path
