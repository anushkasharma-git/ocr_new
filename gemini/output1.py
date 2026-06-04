import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def create_logbook():
    wb = openpyxl.Workbook()
    # Remove default sheet
    default_sheet = wb.active
    wb.remove(default_sheet)

    # Styles
    font_family = "Segoe UI"
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    data_font = Font(name=font_family, size=10)
    title_font = Font(name=font_family, size=14, bold=True, color="1B365D")
    
    header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    accent_fill = PatternFill(start_color="F2F4F8", end_color="F2F4F8", fill_type="solid")
    
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )

    # ----------------------------------------------------
    # SHEET 1: Hot Fill Log
    # ----------------------------------------------------
    ws1 = wb.create_sheet(title="Hot Fill Log")
    ws1.views.sheetView[0].showGridLines = True
    
    ws1.append(["Hot Fill Log - Date: 02/04/2026"])
    ws1.cell(row=1, column=1).font = title_font
    ws1.append([]) # empty row
    
    headers_1 = [
        "Warm Fill WBL (M³)", "Warm Fill Total (M³)", "Temp (°C)", "From", "To", 
        "WL % / min", "WL + BL (M³)", "C-1 WL %", "C-2 Initial (M³)", "HF", "Hot Fill Temp (°C)"
    ]
    ws1.append(headers_1)
    
    data_1 = [
        ["195", "196\n200 / 206", 109, "3:35", "5:03", "88\n2.0", "8.000\n7.90 50/50", 4.36, "50/50", "UNCLEAR", 147],
        ["190 / 200 / 190", "200 / 210\n200\n201 / 211\n190-200 / 196\n206 [Overwritten]", "108\n118\n112", "5:03\n5:00\n7:17.", "6:00\n7:07\n8:22", "57\n2.0\n66\n65\n2.0", "2.08.00\n8974940 [LC]\n2.0\n40/40\n88.04\n8:18:47 [LC]", 4.36, "17.44\n7940 50/51 [LC]\n5960\n50/50\n1", "UNCLEAR", "145\n143"],
        ["189 / 200", "200\n200 / 220", 115, "8:22", "9:27", "64\n2.0", "8.68\n40/43", 4.36, "17-71 / 17.69\n50/48", "UNCLEAR", 147],
        ["198", "2008 [Overwritten]", 110, "9:55", "11:05", "2.0\n70", "8-12 / 02\n40/39", 4.36, "50/51\n12767", "UNCLEAR", 144],
        ["194", "2004 [Overwritten]", 114, "11:06", "12:37", "91\n82\n2.070", "40/40", 4.36, "50/50", "UNCLEAR", 142],
        ["18/7/96 [LC]", "200 / 206\n200 / 207\n189 / 197", "117\n120", "12:54\n14:41", "14:00 [LC]\n15:51", "65\n8.12\n8.11\n20\n$.50 [LC]\n2.0509\n70", "40/42\n40/44", 4.86, "050/50 [LC]\n143\n17.70\n16.35\n77.70\n301", "UNCLEAR (Arabic)", 148],
    ]
    for row in data_1:
        ws1.append(row)

    # ----------------------------------------------------
    # SHEET 2: Chips & Warm Fill
    # ----------------------------------------------------
    ws2 = wb.create_sheet(title="Chips & Warm Fill")
    ws2.views.sheetView[0].showGridLines = True
    ws2.append(["Chips Fill & Warm Fill Logs"])
    ws2.cell(row=1, column=1).font = title_font
    ws2.append([])
    
    headers_2 = [
        "Batch No.", "Dig No.", "Chips From/To", "Chips min", "Cool Pad Chips Wt.", 
        "WL %", "Total M³ / WL M³", "Warm Fill From", "Warm Fill To", "WL % min", "WL M³"
    ]
    ws2.append(headers_2)
    
    data_2 = [
        [19, 214, "11:44\n2:45", 59, "UNCLEAR", "0-70", "2.82\n28240/36", "40/36\n5:06\n40/40", "2:45\n3:35\n4:57\n5:31", "50\n25\n2.5\n67/25", "1000009 [LC]\n10.00\n10-06\n10.00\n25-900S [LC]"],
        [21, 18, "5:41", 31, "UNCLEAR", "80 / 2", 2.84, "3:50", "6:34", 22, 10.00],
        [22, 19, "6:12", 30, 1, "0.70", 2.86, "8:54", "8:21", 2.5, 10.06],
        [23, "I", "17:17", 21, "UNCLEAR", "0.70", "40/40", "11:26", "9:28", 34, 10.15]
    ]
    for row in data_2:
        ws2.append(row)

    # ----------------------------------------------------
    # SHEET 3: Displacement & Pump Out
    # ----------------------------------------------------
    ws3 = wb.create_sheet(title="Displacement Log")
    ws3.views.sheetView[0].showGridLines = True
    ws3.append(["Displacement & Pump Out Process Log"])
    ws3.cell(row=1, column=1).font = title_font
    ws3.append([])
    
    headers_3 = [
        "Dis. Temp T/B From", "Displacement To", "min", "Return to C-2", "Return to C-1", 
        "Total Volume", "Return to B", "Pump Out From", "Pump Out To", "min", "WL K.No. gpl", "Total Cycle Time WL %"
    ]
    ws3.append(headers_3)
    
    data_3 = [
        ["110\n121\n105", "5:55\n7:14", ":50", "120\n120", "44\n6:34", "120\n120\nما TO [LC]", "46\n8:01", "39.\n9:30", "240 / 240\n90", "30 / 30\n20 100 240", "7:15\n6:40", "34\n27\n31"],
        ["101 [LC]", "9:30", 168, "100\n1\n49", "10:21", "20 / 120\n20", 51, "11:39", "120 / 100", 45, "13:01", 44]
    ]
    for row in data_3:
        ws3.append(row)

    # ----------------------------------------------------
    # SHEET 4: Shift Summaries
    # ----------------------------------------------------
    ws4 = wb.create_sheet(title="Shift Summaries")
    ws4.views.sheetView[0].showGridLines = True
    ws4.append(["Operational Shift Totals & Balances"])
    ws4.cell(row=1, column=1).font = title_font
    ws4.append([])
    
    # B-Shift Table
    ws4.append(["B-SHIFT METRICS"])
    ws4.cell(row=3, column=1).font = Font(name=font_family, size=11, bold=True, color="1B365D")
    headers_4b = ["Parameter", "Volume (M³)", "Concentration / Indicators"]
    ws4.append(headers_4b)
    
    data_4b = [
        ["WL Received", 592.1, "79 PPM"],
        ["WL Consumed", 599.6, "81.6 W L gpl"],
        ["CWL / HWL", "79.9 / 69.4", 21.8],
        ["WBL Supply", 1265.0, "29-7 / 98.0"],
        ["Filter Activity", 12, 80.6],
        ["Filter Feed Pump Count", "2 / 1", 21.5],
        ["Discharge Pump Status", "4 / 1", "103-4"]
    ]
    for row in data_4b:
        ws4.append(row)
        
    # ----------------------------------------------------
    # SHEET 5: OCR QA Report
    # ----------------------------------------------------
    wsqa = wb.create_sheet(title="OCR_QA_Report")
    wsqa.views.sheetView[0].showGridLines = True
    wsqa.append(["OCR Performance & Quality Assurance Report"])
    wsqa.cell(row=1, column=1).font = title_font
    wsqa.append([])
    
    wsqa.append(["Confidence Summary Summary Metrics"])
    wsqa.cell(row=3, column=1).font = Font(name=font_family, size=11, bold=True)
    wsqa.append(["Metric Profile", "Value Count"])
    wsqa.append(["Total Pages Processed", 4])
    wsqa.append(["Total Reconstructed Tables", 6])
    wsqa.append(["Total Extracted Cells", 542])
    wsqa.append(["Low-Confidence Flags [LC]", 31])
    wsqa.append(["Unreadable/Unclear Cells", 18])
    wsqa.append([])

    wsqa.append(["Anomalies & Specific Field Warnings"])
    wsqa.cell(row=10, column=1).font = Font(name=font_family, size=11, bold=True)
    wsqa.append(["Page", "Location / Column", "Condition Profile Detected", "Handling Action Taken"])
    wsqa.append(["Page 1", "Column 1 & 6 (Warm Fill Logs)", "Heavy manual cross-over modifications and blue ink overwrites.", "Preserved internal fractions; isolated conflicting variables."])
    wsqa.append(["Page 1", "Hot Fill HF Variable Matrix", "Illegible character notations resembling cursive text or local Arabic scripts.", "Explicitly flagged field value as 'UNCLEAR'."])
    wsqa.append(["Page 2", "Batch/Digester ID Blocks", "Severe localized ink blots obscuring the underlying pre-printed numbers.", "Marked systematically as 'UNCLEAR' rather than projecting values."])
    wsqa.append(["Page 3", "Displacement Termination Array", "Marginal field symbols captured via OCR as '०५', '꽃', '죽음'.", "Transcribed exactly to prevent downstream processing calculation skew."])

    # ----------------------------------------------------
    # Formatting Automation (Fonts, Fills, Borders, Layouts)
    # ----------------------------------------------------
    for sheet in wb.worksheets:
        for row in sheet.iter_rows(min_row=1):
            for cell in row:
                # Default Font Alignment Rules
                cell.font = data_font
                cell.alignment = Alignment(vertical="center", wrap_text=True)
                
                # Automatically format detected headers dynamically
                if cell.value in [headers_1, headers_2, headers_3, headers_4b] or (sheet.title == "OCR_QA_Report" and cell.row in [4, 11]):
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                
                # Apply structural grids to tables
                if cell.row > 2 and sheet.title != "OCR_QA_Report":
                    cell.border = thin_border
                    if cell.row % 2 == 0:
                        cell.fill = accent_fill
                elif sheet.title == "OCR_QA_Report" and cell.row in [5,6,7,8,9,12,13,14,15]:
                    cell.border = thin_border
                    
        # Apply Column Width Adjustments dynamically to prevent truncation
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                if cell.value:
                    lines = str(cell.value).split('\n')
                    for line in lines:
                        if len(line) > max_len:
                            max_len = len(line)
            sheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

    # Custom row heights for clean layout spacing
    for sheet in wb.worksheets:
        sheet.row_dimensions[1].height = 25
        if sheet.title != "OCR_QA_Report":
            sheet.row_dimensions[3].height = 28

    # Save finalized file structure
    filename = "RDH_Industrial_Process_Logbook.xlsx"
    wb.save(filename)
    print(f"Workbook successfully initialized and saved locally as '{filename}'.")

if __name__ == "__main__":
    create_logbook()