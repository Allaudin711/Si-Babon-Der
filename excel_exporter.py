import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, Reference

THIN_BORDER = Border(
    left=Side(style='thin', color='CBD5E1'),
    right=Side(style='thin', color='CBD5E1'),
    top=Side(style='thin', color='CBD5E1'),
    bottom=Side(style='thin', color='CBD5E1')
)

HEADER_FILL_FA = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
HEADER_FILL_CA = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
ROW_ALT_FILL = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
TOTAL_ROW_FILL = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")

def format_sheet_headers(ws, title_text, standard_code, theme_color="E05638", max_col=7):
    ws.views.sheetView[0].showGridLines = True
    end_col = get_column_letter(max_col)
    
    ws.merge_cells(f"A1:{end_col}1")
    ws["A1"] = "LABORATORIUM REKAYASA STRUKTUR & MATERIAL KONSTRUKSI"
    ws["A1"].font = Font(name="Segoe UI", size=13, bold=True, color="0F172A")
    ws["A1"].alignment = Alignment(horizontal="center")

    ws.merge_cells(f"A2:{end_col}2")
    ws["A2"] = title_text.upper()
    ws["A2"].font = Font(name="Segoe UI", size=11, bold=True, color=theme_color)
    ws["A2"].alignment = Alignment(horizontal="center")

    ws.merge_cells(f"A3:{end_col}3")
    ws["A3"] = f"STANDAR PENGUJIAN: {standard_code}"
    ws["A3"].font = Font(name="Segoe UI", size=9.5, italic=True, color="64748B")
    ws["A3"].alignment = Alignment(horizontal="center")

def export_module_to_excel(sub_module, payload, lang='ID'):
    is_en = (lang == 'EN')
    wb = openpyxl.Workbook()
    ws = wb.active

    if sub_module == 'fa-moisture':
        export_moisture(ws, payload, is_fine=True, is_en=is_en)
    elif sub_module == 'ca-moisture':
        export_moisture(ws, payload, is_fine=False, is_en=is_en)
    elif sub_module == 'fa-silt':
        export_fa_silt(ws, payload, is_en=is_en)
    elif sub_module == 'ca-silt':
        export_ca_silt(ws, payload, is_en=is_en)
    elif sub_module == 'fa-spec-grav':
        export_spec_grav(ws, payload, is_fine=True, is_en=is_en)
    elif sub_module == 'ca-spec-grav':
        export_spec_grav(ws, payload, is_fine=False, is_en=is_en)
    elif sub_module == 'fa-unit-weight':
        export_unit_weight(ws, payload, is_fine=True, is_en=is_en)
    elif sub_module == 'ca-unit-weight':
        export_unit_weight(ws, payload, is_fine=False, is_en=is_en)
    elif sub_module == 'fa-sieve':
        export_fa_sieve(ws, payload, is_en=is_en)
    elif sub_module == 'ca-gradation':
        export_ca_gradation(ws, payload, is_en=is_en)
    elif sub_module == 'ca-abrasion':
        export_ca_abrasion(ws, payload, is_en=is_en)
    elif sub_module == 'fa-organic':
        export_fa_organic(ws, payload, is_en=is_en)
    else:
        ws.title = "Laporan Pengujian"
        ws["A1"] = f"Modul: {sub_module}"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf

# 1. MOISTURE CONTENT (Fine & Coarse)
def export_moisture(ws, payload, is_fine=True, is_en=False):
    title = ("Fine Aggregate Moisture Content Report" if is_en else "Laporan Pengujian Kadar Air Asli Agregat Halus") if is_fine else ("Coarse Aggregate Moisture Content Report" if is_en else "Laporan Pengujian Kadar Air Asli Agregat Kasar")
    std = "ASTM C566 / SNI 03-1971-1990" if is_fine else "ASTM C70 / SNI 03-1971-1990"
    ws.title = "Kadar Air Halus" if is_fine else "Kadar Air Kasar"
    samples = payload.get('samples', [{}])
    num_samples = max(1, len(samples))
    max_col = 4 + num_samples + 1

    format_sheet_headers(ws, title, std, theme_color="F59E0B" if is_fine else "E05638", max_col=max_col)

    # Section A: Raw Measurement Table
    ws.cell(row=5, column=1, value="A. DATA PENGUKURAN LABORATORIUM (RAW LAB MEASUREMENTS)" if not is_en else "A. LABORATORY RAW MEASUREMENT DATA").font = Font(bold=True, size=10.5, color="1E293B")
    
    headers = ["No", "Parameter Pengukuran" if not is_en else "Measurement Parameter", "Notasi" if not is_en else "Notation", "Satuan" if not is_en else "Unit"]
    for i in range(num_samples):
        headers.append(f"Sampel {i+1}" if not is_en else f"Sample {i+1}")
    
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=6, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_FA if is_fine else HEADER_FILL_CA
        cell.alignment = Alignment(horizontal="center")

    w1_key = 'w1_ah' if is_fine else 'w1ak'
    w2_key = 'w2_ah' if is_fine else 'w2ak'
    w4_key = 'w4_ah' if is_fine else 'w4ak'

    params = [
        (1, "Berat Talam" if not is_en else "Tare Pan Weight", "W1", "gram", w1_key),
        (2, "Berat Talam + Benda Uji Basah" if not is_en else "Tare + Wet Specimen Weight", "W2", "gram", w2_key),
        (3, "Berat Talam + Benda Uji Kering Oven" if not is_en else "Tare + Oven-Dry Specimen Weight", "W4", "gram", w4_key)
    ]

    for row_idx, (no, label, sym, unit, key) in enumerate(params, 7):
        ws.cell(row=row_idx, column=1, value=no).alignment = Alignment(horizontal="center")
        ws.cell(row=row_idx, column=2, value=label)
        ws.cell(row=row_idx, column=3, value=sym).alignment = Alignment(horizontal="center")
        ws.cell(row=row_idx, column=4, value=unit).alignment = Alignment(horizontal="center")
        for s_idx, s in enumerate(samples):
            val = float(s.get(key, 0) or 0)
            ws.cell(row=row_idx, column=5 + s_idx, value=val).number_format = '0.00'
        for c in range(1, 5 + num_samples):
            ws.cell(row=row_idx, column=c).border = THIN_BORDER

    # Section B: Calculations with LIVE FORMULAS
    calc_start = 11
    ws.cell(row=calc_start, column=1, value="B. HASIL PERHITUNGAN & FORMULA (CALCULATION & FORMULAS)" if not is_en else "B. CALCULATION RESULTS & FORMULAS").font = Font(bold=True, size=10.5, color="1E293B")
    
    calc_headers = headers + ["Rerata" if not is_en else "Average", "Acuan Standar" if not is_en else "Standard Spec"]
    for c, h in enumerate(calc_headers, 1):
        cell = ws.cell(row=calc_start+1, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_FA if is_fine else HEADER_FILL_CA
        cell.alignment = Alignment(horizontal="center")

    calc_rows = [
        (1, "Berat Benda Uji Basah" if not is_en else "Wet Specimen Weight", "W3 = W2 - W1", "gram", "7", "8"),
        (2, "Berat Benda Uji Kering Oven" if not is_en else "Oven-Dry Specimen Weight", "W5 = W4 - W1", "gram", "7", "9"),
        (3, "Kadar Air Asli (Moisture Content)" if not is_en else "Moisture Content", "w = ((W3 - W5) / W5) * 100", "%", None, None)
    ]

    # Row W3 (Row 13)
    ws.cell(row=13, column=1, value=1).alignment = Alignment(horizontal="center")
    ws.cell(row=13, column=2, value="Berat Benda Uji Basah" if not is_en else "Wet Specimen Weight")
    ws.cell(row=13, column=3, value="W3 = W2 - W1")
    ws.cell(row=13, column=4, value="gram").alignment = Alignment(horizontal="center")
    for s_idx in range(num_samples):
        col_letter = get_column_letter(5 + s_idx)
        ws.cell(row=13, column=5 + s_idx, value=f"={col_letter}8-{col_letter}7").number_format = '0.00'
    avg_col_letter = get_column_letter(5 + num_samples)
    start_c = get_column_letter(5)
    end_c = get_column_letter(4 + num_samples)
    ws.cell(row=13, column=5 + num_samples, value=f"=AVERAGE({start_c}13:{end_c}13)").number_format = '0.00'
    ws.cell(row=13, column=6 + num_samples, value="W2 - W1")
    for c in range(1, 7 + num_samples): ws.cell(row=13, column=c).border = THIN_BORDER

    # Row W5 (Row 14)
    ws.cell(row=14, column=1, value=2).alignment = Alignment(horizontal="center")
    ws.cell(row=14, column=2, value="Berat Benda Uji Kering Oven" if not is_en else "Oven-Dry Specimen Weight")
    ws.cell(row=14, column=3, value="W5 = W4 - W1")
    ws.cell(row=14, column=4, value="gram").alignment = Alignment(horizontal="center")
    for s_idx in range(num_samples):
        col_letter = get_column_letter(5 + s_idx)
        ws.cell(row=14, column=5 + s_idx, value=f"={col_letter}9-{col_letter}7").number_format = '0.00'
    ws.cell(row=14, column=5 + num_samples, value=f"=AVERAGE({start_c}14:{end_c}14)").number_format = '0.00'
    ws.cell(row=14, column=6 + num_samples, value="W4 - W1")
    for c in range(1, 7 + num_samples): ws.cell(row=14, column=c).border = THIN_BORDER

    # Row Kadar Air (Row 15)
    ws.cell(row=15, column=1, value=3).alignment = Alignment(horizontal="center")
    ws.cell(row=15, column=2, value="Kadar Air Asli" if not is_en else "Moisture Content")
    ws.cell(row=15, column=3, value="((W3 - W5) / W5) * 100")
    ws.cell(row=15, column=4, value="%").alignment = Alignment(horizontal="center")
    for s_idx in range(num_samples):
        col_letter = get_column_letter(5 + s_idx)
        ws.cell(row=15, column=5 + s_idx, value=f"=IF({col_letter}14>0, (({col_letter}13-{col_letter}14)/{col_letter}14)*100, 0)").number_format = '0.00'
    ws.cell(row=15, column=5 + num_samples, value=f"=AVERAGE({start_c}15:{end_c}15)").number_format = '0.00'
    ws.cell(row=15, column=5 + num_samples).font = Font(bold=True, color="E05638" if not is_fine else "F59E0B")
    ws.cell(row=15, column=6 + num_samples, value="ASTM C566: 0.5 - 3.0%" if is_fine else "ASTM C70: 0.5 - 2.0%")
    for c in range(1, 7 + num_samples): ws.cell(row=15, column=c).border = THIN_BORDER

    # Auto column widths
    for col in range(1, 7 + num_samples):
        ws.column_dimensions[get_column_letter(col)].width = 22 if col == 2 or col == 3 else 14

# 2. SILT CONTENT (Fine Aggregate - Wash & Settlement)
def export_fa_silt(ws, payload, is_en=False):
    ws.title = "Kandungan Lumpur Pasir"
    format_sheet_headers(ws, "Laporan Pengujian Kandungan Lumpur Agregat Halus" if not is_en else "Fine Aggregate Silt Content Report", "SNI 2816:2014 / ASTM C117", theme_color="F59E0B", max_col=7)

    samples = payload.get('wash_samples', payload.get('samples', [{}]))
    num_samples = max(1, len(samples))

    ws.cell(row=5, column=1, value="METODE CUCIAN (WASH METHOD - ASTM C117)" if not is_en else "WASH METHOD (ASTM C117)").font = Font(bold=True)
    headers = ["No", "Parameter Pengukuran" if not is_en else "Parameter", "Notasi" if not is_en else "Symbol", "Satuan" if not is_en else "Unit"]
    for i in range(num_samples): headers.append(f"Sampel {i+1}")
    headers += ["Rerata" if not is_en else "Average", "Batas Standar" if not is_en else "Standard Limit"]

    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=6, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_FA

    # Row 7: AAH
    ws.cell(row=7, column=1, value=1).alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=2, value="Berat Kering Oven Awal" if not is_en else "Initial Dry Weight")
    ws.cell(row=7, column=3, value="AAH").alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples):
        ws.cell(row=7, column=5+i, value=float(s.get('aah', 0) or 0)).number_format = '0.00'
    start_c = get_column_letter(5)
    end_c = get_column_letter(4 + num_samples)
    ws.cell(row=7, column=5+num_samples, value=f"=AVERAGE({start_c}7:{end_c}7)").number_format = '0.00'
    ws.cell(row=7, column=6+num_samples, value="SNI 2816")
    for c in range(1, 7 + num_samples): ws.cell(row=7, column=c).border = THIN_BORDER

    # Row 8: BAH
    ws.cell(row=8, column=1, value=2).alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=2, value="Berat Kering Setelah Dicuci" if not is_en else "Dry Weight After Wash")
    ws.cell(row=8, column=3, value="BAH").alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples):
        ws.cell(row=8, column=5+i, value=float(s.get('bah', 0) or 0)).number_format = '0.00'
    ws.cell(row=8, column=5+num_samples, value=f"=AVERAGE({start_c}8:{end_c}8)").number_format = '0.00'
    ws.cell(row=8, column=6+num_samples, value="Ayakan #200")
    for c in range(1, 7 + num_samples): ws.cell(row=8, column=c).border = THIN_BORDER

    # Row 9: Silt % = ((AAH - BAH)/AAH)*100
    ws.cell(row=9, column=1, value=3).alignment = Alignment(horizontal="center")
    ws.cell(row=9, column=2, value="Kadar Lumpur Cucian" if not is_en else "Washed Silt Content")
    ws.cell(row=9, column=3, value="((AAH - BAH) / AAH) * 100")
    ws.cell(row=9, column=4, value="%").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=9, column=5+i, value=f"=IF({cl}7>0, (({cl}7-{cl}8)/{cl}7)*100, 0)").number_format = '0.00'
    ws.cell(row=9, column=5+num_samples, value=f"=AVERAGE({start_c}9:{end_c}9)").number_format = '0.00'
    ws.cell(row=9, column=5+num_samples).font = Font(bold=True, color="F59E0B")
    ws.cell(row=9, column=6+num_samples, value="Maks. 5.0%")
    for c in range(1, 7 + num_samples): ws.cell(row=9, column=c).border = THIN_BORDER

    # Auto column widths
    for col in range(1, 7 + num_samples):
        ws.column_dimensions[get_column_letter(col)].width = 24 if col == 2 or col == 3 else 14

# 3. SILT CONTENT (Coarse Aggregate - Silt Content SNI S-04-1989-F)
def export_ca_silt(ws, payload, is_en=False):
    ws.title = "Kandungan Lumpur Kerikil"
    format_sheet_headers(ws, "Laporan Pengujian Kandungan Lumpur Agregat Kasar" if not is_en else "Coarse Aggregate Silt Content Report", "SNI S-04-1989-F / ASTM C117", theme_color="E05638", max_col=7)

    samples = payload.get('samples', [{}])
    num_samples = max(1, len(samples))

    headers = ["No", "Parameter Pengukuran" if not is_en else "Parameter", "Notasi" if not is_en else "Symbol", "Satuan" if not is_en else "Unit"]
    for i in range(num_samples): headers.append(f"Sampel {i+1}")
    headers += ["Rerata" if not is_en else "Average", "Batas Standar" if not is_en else "Standard Limit"]

    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_CA

    # AAK (Row 6)
    ws.cell(row=6, column=1, value=1).alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=2, value="Berat Kering Oven Semula" if not is_en else "Initial Dry Weight")
    ws.cell(row=6, column=3, value="AAK").alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=6, column=5+i, value=float(s.get('aak', 0) or 0)).number_format = '0.00'
    start_c = get_column_letter(5)
    end_c = get_column_letter(4 + num_samples)
    ws.cell(row=6, column=5+num_samples, value=f"=AVERAGE({start_c}6:{end_c}6)").number_format = '0.00'
    ws.cell(row=6, column=6+num_samples, value="≥ 2500 gr")
    for c in range(1, 7 + num_samples): ws.cell(row=6, column=c).border = THIN_BORDER

    # BAK (Row 7)
    ws.cell(row=7, column=1, value=2).alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=2, value="Berat Kering Tertahan Saringan #200" if not is_en else "Retained on Sieve #200")
    ws.cell(row=7, column=3, value="BAK").alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=7, column=5+i, value=float(s.get('bak', 0) or 0)).number_format = '0.00'
    ws.cell(row=7, column=5+num_samples, value=f"=AVERAGE({start_c}7:{end_c}7)").number_format = '0.00'
    ws.cell(row=7, column=6+num_samples, value="Ayakan #200")
    for c in range(1, 7 + num_samples): ws.cell(row=7, column=c).border = THIN_BORDER

    # Silt % (Row 8)
    ws.cell(row=8, column=1, value=3).alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=2, value="Kandungan Lumpur Agregat Kasar" if not is_en else "Coarse Silt Content")
    ws.cell(row=8, column=3, value="((AAK - BAK) / AAK) * 100")
    ws.cell(row=8, column=4, value="%").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=8, column=5+i, value=f"=IF({cl}6>0, (({cl}6-{cl}7)/{cl}6)*100, 0)").number_format = '0.00'
    ws.cell(row=8, column=5+num_samples, value=f"=AVERAGE({start_c}8:{end_c}8)").number_format = '0.00'
    ws.cell(row=8, column=5+num_samples).font = Font(bold=True, color="E05638")
    ws.cell(row=8, column=6+num_samples, value="Maks. 1.0%")
    for c in range(1, 7 + num_samples): ws.cell(row=8, column=c).border = THIN_BORDER

    for col in range(1, 7 + num_samples): ws.column_dimensions[get_column_letter(col)].width = 24 if col in (2, 3) else 14

# 4. SPECIFIC GRAVITY & ABSORPTION
def export_spec_grav(ws, payload, is_fine=True, is_en=False):
    title = ("Fine Aggregate Specific Gravity & Absorption" if is_en else "Laporan Pengujian Berat Jenis & Penyerapan Air Agregat Halus") if is_fine else ("Coarse Aggregate Specific Gravity & Absorption" if is_en else "Laporan Pengujian Berat Jenis & Penyerapan Air Agregat Kasar")
    std = "SNI 1970:2008 / ASTM C128" if is_fine else "SNI 1969:2008 / ASTM C127"
    ws.title = "Berat Jenis Halus" if is_fine else "Berat Jenis Kasar"
    samples = payload.get('samples', [{}])
    num_samples = max(1, len(samples))

    format_sheet_headers(ws, title, std, theme_color="F59E0B" if is_fine else "E05638", max_col=7)

    headers = ["No", "Parameter Pengukuran" if not is_en else "Parameter", "Notasi" if not is_en else "Symbol", "Satuan" if not is_en else "Unit"]
    for i in range(num_samples): headers.append(f"Sampel {i+1}")
    headers += ["Rerata" if not is_en else "Average", "Spesifikasi" if not is_en else "Specification"]

    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_FA if is_fine else HEADER_FILL_CA

    a_key = 'bk' if is_fine else 'aak'
    b_key = 'bssd' if is_fine else 'bak'
    c_key = 'ba' if is_fine else 'cak'

    # Row 6: A
    ws.cell(row=6, column=1, value=1).alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=2, value="Berat Kering Oven" if not is_en else "Oven-Dry Mass")
    ws.cell(row=6, column=3, value="A").alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=6, column=5+i, value=float(s.get(a_key, 0) or 0)).number_format = '0.00'
    start_c = get_column_letter(5)
    end_c = get_column_letter(4 + num_samples)
    ws.cell(row=6, column=5+num_samples, value=f"=AVERAGE({start_c}6:{end_c}6)").number_format = '0.00'
    ws.cell(row=6, column=6+num_samples, value="-")
    for c in range(1, 7 + num_samples): ws.cell(row=6, column=c).border = THIN_BORDER

    # Row 7: B
    ws.cell(row=7, column=1, value=2).alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=2, value="Berat Kondisi SSD" if not is_en else "SSD Mass")
    ws.cell(row=7, column=3, value="B").alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=7, column=5+i, value=float(s.get(b_key, 0) or 0)).number_format = '0.00'
    ws.cell(row=7, column=5+num_samples, value=f"=AVERAGE({start_c}7:{end_c}7)").number_format = '0.00'
    ws.cell(row=7, column=6+num_samples, value="-")
    for c in range(1, 7 + num_samples): ws.cell(row=7, column=c).border = THIN_BORDER

    # Row 8: C
    ws.cell(row=8, column=1, value=3).alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=2, value="Berat Dalam Air (atau Piknometer)" if not is_en else "Mass in Water")
    ws.cell(row=8, column=3, value="C").alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=8, column=5+i, value=float(s.get(c_key, 0) or 0)).number_format = '0.00'
    ws.cell(row=8, column=5+num_samples, value=f"=AVERAGE({start_c}8:{end_c}8)").number_format = '0.00'
    ws.cell(row=8, column=6+num_samples, value="-")
    for c in range(1, 7 + num_samples): ws.cell(row=8, column=c).border = THIN_BORDER

    # Calculations
    # Row 9: Sd = A / (B - C)
    ws.cell(row=9, column=1, value=4).alignment = Alignment(horizontal="center")
    ws.cell(row=9, column=2, value="Berat Jenis Curah Kering (Bulk Specific Gravity)" if not is_en else "Bulk Specific Gravity (Dry)")
    ws.cell(row=9, column=3, value="A / (B - C)")
    ws.cell(row=9, column=4, value="-").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=9, column=5+i, value=f"=IF(({cl}7-{cl}8)>0, {cl}6/({cl}7-{cl}8), 0)").number_format = '0.000'
    ws.cell(row=9, column=5+num_samples, value=f"=AVERAGE({start_c}9:{end_c}9)").number_format = '0.000'
    ws.cell(row=9, column=6+num_samples, value="≥ 2.40" if is_fine else "≥ 2.50")
    for c in range(1, 7 + num_samples): ws.cell(row=9, column=c).border = THIN_BORDER

    # Row 10: Ss = B / (B - C)
    ws.cell(row=10, column=1, value=5).alignment = Alignment(horizontal="center")
    ws.cell(row=10, column=2, value="Berat Jenis SSD (Bulk Specific Gravity SSD)" if not is_en else "Bulk Specific Gravity (SSD)")
    ws.cell(row=10, column=3, value="B / (B - C)")
    ws.cell(row=10, column=4, value="-").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=10, column=5+i, value=f"=IF(({cl}7-{cl}8)>0, {cl}7/({cl}7-{cl}8), 0)").number_format = '0.000'
    ws.cell(row=10, column=5+num_samples, value=f"=AVERAGE({start_c}10:{end_c}10)").number_format = '0.000'
    ws.cell(row=10, column=6+num_samples, value="≥ 2.50")
    for c in range(1, 7 + num_samples): ws.cell(row=10, column=c).border = THIN_BORDER

    # Row 11: Sw = ((B - A) / A) * 100
    ws.cell(row=11, column=1, value=6).alignment = Alignment(horizontal="center")
    ws.cell(row=11, column=2, value="Penyerapan Air (Water Absorption)" if not is_en else "Water Absorption")
    ws.cell(row=11, column=3, value="((B - A) / A) * 100")
    ws.cell(row=11, column=4, value="%").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=11, column=5+i, value=f"=IF({cl}6>0, (({cl}7-{cl}6)/{cl}6)*100, 0)").number_format = '0.00'
    ws.cell(row=11, column=5+num_samples, value=f"=AVERAGE({start_c}11:{end_c}11)").number_format = '0.00'
    ws.cell(row=11, column=5+num_samples).font = Font(bold=True, color="E05638" if not is_fine else "F59E0B")
    ws.cell(row=11, column=6+num_samples, value="≤ 3.0%" if is_fine else "≤ 2.5%")
    for c in range(1, 7 + num_samples): ws.cell(row=11, column=c).border = THIN_BORDER

    for col in range(1, 7 + num_samples): ws.column_dimensions[get_column_letter(col)].width = 24 if col in (2, 3) else 14

# 5. BULK DENSITY & VOIDS (Unit Weight)
def export_unit_weight(ws, payload, is_fine=True, is_en=False):
    title = ("Fine Aggregate Bulk Density & Voids" if is_en else "Laporan Pengujian Bobot Isi & Rongga Udara Agregat Halus") if is_fine else ("Coarse Aggregate Bulk Density & Voids" if is_en else "Laporan Pengujian Bobot Isi & Rongga Udara Agregat Kasar")
    std = "ASTM C29 / SNI 03-4804-1998" if is_fine else "ASTM C29 / SNI 03-1973-2008"
    ws.title = "Bobot Isi Halus" if is_fine else "Bobot Isi Kasar"
    samples = payload.get('samples', [{}])
    num_samples = max(1, len(samples))

    format_sheet_headers(ws, title, std, theme_color="F59E0B" if is_fine else "E05638", max_col=7)

    headers = ["No", "Parameter Pengukuran" if not is_en else "Parameter", "Notasi" if not is_en else "Symbol", "Satuan" if not is_en else "Unit"]
    for i in range(num_samples): headers.append(f"Sampel {i+1}")
    headers += ["Rerata" if not is_en else "Average", "Standar SNI" if not is_en else "Standard Limit"]

    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_FA if is_fine else HEADER_FILL_CA

    v_key = 'vah' if is_fine else 'vak'
    a_key = 'aah' if is_fine else 'aak'
    b_key = 'bah' if is_fine else 'bak'
    c_key = 'cah' if is_fine else 'cak'

    # V (Row 6)
    ws.cell(row=6, column=1, value=1).alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=2, value="Volume Silinder" if not is_en else "Container Volume")
    ws.cell(row=6, column=3, value="V").alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=4, value="m³").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=6, column=5+i, value=float(s.get(v_key, 0) or 0)).number_format = '0.0000'
    start_c = get_column_letter(5)
    end_c = get_column_letter(4 + num_samples)
    ws.cell(row=6, column=5+num_samples, value=f"=AVERAGE({start_c}6:{end_c}6)").number_format = '0.0000'
    ws.cell(row=6, column=6+num_samples, value="-")
    for c in range(1, 7 + num_samples): ws.cell(row=6, column=c).border = THIN_BORDER

    # A: Silinder Kosong (Row 7)
    ws.cell(row=7, column=1, value=2).alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=2, value="Berat Silinder Kosong" if not is_en else "Empty Container Weight")
    ws.cell(row=7, column=3, value="A").alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=4, value="kg").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=7, column=5+i, value=float(s.get(a_key, 0) or 0)).number_format = '0.00'
    ws.cell(row=7, column=5+num_samples, value=f"=AVERAGE({start_c}7:{end_c}7)").number_format = '0.00'
    ws.cell(row=7, column=6+num_samples, value="-")
    for c in range(1, 7 + num_samples): ws.cell(row=7, column=c).border = THIN_BORDER

    # B: Padat + Silinder (Row 8)
    ws.cell(row=8, column=1, value=3).alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=2, value="Berat Agregat Padat + Silinder" if not is_en else "Compacted Specimen + Container")
    ws.cell(row=8, column=3, value="B").alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=4, value="kg").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=8, column=5+i, value=float(s.get(b_key, 0) or 0)).number_format = '0.00'
    ws.cell(row=8, column=5+num_samples, value=f"=AVERAGE({start_c}8:{end_c}8)").number_format = '0.00'
    ws.cell(row=8, column=6+num_samples, value="-")
    for c in range(1, 7 + num_samples): ws.cell(row=8, column=c).border = THIN_BORDER

    # C: Gembur + Silinder (Row 9)
    ws.cell(row=9, column=1, value=4).alignment = Alignment(horizontal="center")
    ws.cell(row=9, column=2, value="Berat Agregat Gembur + Silinder" if not is_en else "Loose Specimen + Container")
    ws.cell(row=9, column=3, value="C").alignment = Alignment(horizontal="center")
    ws.cell(row=9, column=4, value="kg").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=9, column=5+i, value=float(s.get(c_key, 0) or 0)).number_format = '0.00'
    ws.cell(row=9, column=5+num_samples, value=f"=AVERAGE({start_c}9:{end_c}9)").number_format = '0.00'
    ws.cell(row=9, column=6+num_samples, value="-")
    for c in range(1, 7 + num_samples): ws.cell(row=9, column=c).border = THIN_BORDER

    # Row 10: Berat Isi Padat = (B - A) / V
    ws.cell(row=10, column=1, value=5).alignment = Alignment(horizontal="center")
    ws.cell(row=10, column=2, value="Kerapatan / Bobot Isi Padat" if not is_en else "Compacted Bulk Density")
    ws.cell(row=10, column=3, value="(B - A) / V")
    ws.cell(row=10, column=4, value="kg/m³").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=10, column=5+i, value=f"=IF({cl}6>0, ({cl}8-{cl}7)/{cl}6, 0)").number_format = '0.0'
    ws.cell(row=10, column=5+num_samples, value=f"=AVERAGE({start_c}10:{end_c}10)").number_format = '0.0'
    ws.cell(row=10, column=5+num_samples).font = Font(bold=True)
    ws.cell(row=10, column=6+num_samples, value="1400 - 1800 kg/m³")
    for c in range(1, 7 + num_samples): ws.cell(row=10, column=c).border = THIN_BORDER

    # Row 11: Berat Isi Gembur = (C - A) / V
    ws.cell(row=11, column=1, value=6).alignment = Alignment(horizontal="center")
    ws.cell(row=11, column=2, value="Kerapatan / Bobot Isi Gembur" if not is_en else "Loose Bulk Density")
    ws.cell(row=11, column=3, value="(C - A) / V")
    ws.cell(row=11, column=4, value="kg/m³").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=11, column=5+i, value=f"=IF({cl}6>0, ({cl}9-{cl}7)/{cl}6, 0)").number_format = '0.0'
    ws.cell(row=11, column=5+num_samples, value=f"=AVERAGE({start_c}11:{end_c}11)").number_format = '0.0'
    ws.cell(row=11, column=5+num_samples).font = Font(bold=True)
    ws.cell(row=11, column=6+num_samples, value="1200 - 1600 kg/m³")
    for c in range(1, 7 + num_samples): ws.cell(row=11, column=c).border = THIN_BORDER

    for col in range(1, 7 + num_samples): ws.column_dimensions[get_column_letter(col)].width = 24 if col in (2, 3) else 14

# 6. SIEVE ANALYSIS (Fine Aggregate with EMBEDDED CHART)
def export_fa_sieve(ws, payload, is_en=False):
    ws.title = "Gradasi Agregat Halus"
    format_sheet_headers(ws, "Laporan Analisis Gradasi & MHB Agregat Halus" if not is_en else "Fine Aggregate Sieve Analysis & Fineness Modulus Report", "SNI 03-1968-1990 / ASTM C136", theme_color="F59E0B", max_col=7)

    headers = ["No", "Nomor Ayakan" if not is_en else "Sieve No.", "Lubang (mm)" if not is_en else "Opening (mm)", "Berat Tertahan (g)" if not is_en else "Retained (g)", "% Tertahan" if not is_en else "% Retained", "% Kum. Tertahan" if not is_en else "Cum. % Retained", "% Lolos Kumulatif" if not is_en else "Cum. % Passing"]
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_FA
        cell.alignment = Alignment(horizontal="center")

    weights = payload.get('weights', [0.0]*8)
    if len(weights) < 8: weights = [0.0]*8
    sieves = [
        ("3/8\"", 9.5), ("No. 4", 4.75), ("No. 8", 2.36), ("No. 16", 1.18),
        ("No. 30", 0.60), ("No. 50", 0.30), ("No. 100", 0.15), ("Pan", 0.0)
    ]

    start_row = 6
    for i, (name, size) in enumerate(sieves):
        r = start_row + i
        ws.cell(row=r, column=1, value=i+1).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=2, value=name).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=3, value=size).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=4, value=float(weights[i] or 0)).number_format = '0.0'
        ws.cell(row=r, column=5, value=f"=IF($D$14>0, (D{r}/$D$14)*100, 0)").number_format = '0.00'
        if i == 0:
            ws.cell(row=r, column=6, value=f"=E{r}").number_format = '0.00'
        elif i == len(sieves) - 1:
            ws.cell(row=r, column=6, value=f"=F{r-1}").number_format = '0.00'
        else:
            ws.cell(row=r, column=6, value=f"=F{r-1}+E{r}").number_format = '0.00'

        if i == len(sieves) - 1:
            ws.cell(row=r, column=7, value="-").alignment = Alignment(horizontal="center")
        else:
            ws.cell(row=r, column=7, value=f"=100-F{r}").number_format = '0.00'

        for c in range(1, 8): ws.cell(row=r, column=c).border = THIN_BORDER

    tot_row = start_row + len(sieves)
    ws.merge_cells(f"A{tot_row}:C{tot_row}")
    ws.cell(row=tot_row, column=1, value="TOTAL SUM:" if is_en else "JUMLAH TOTAL:").alignment = Alignment(horizontal="center")
    ws.cell(row=tot_row, column=4, value="=SUM(D6:D13)").number_format = '0.0'
    ws.cell(row=tot_row, column=5, value="=SUM(E6:E13)").number_format = '0.00'
    ws.cell(row=tot_row, column=6, value="=SUM(F6:F12)").number_format = '0.00' # excl pan
    ws.cell(row=tot_row, column=7, value="-").alignment = Alignment(horizontal="center")
    for c in range(1, 8):
        ws.cell(row=tot_row, column=c).font = Font(bold=True)
        ws.cell(row=tot_row, column=c).fill = TOTAL_ROW_FILL
        ws.cell(row=tot_row, column=c).border = THIN_BORDER

    # MHB
    mhb_row = tot_row + 1
    ws.merge_cells(f"A{mhb_row}:E{mhb_row}")
    ws.cell(row=mhb_row, column=1, value="Modulus Halus Butir (MHB / FM) = Σ % Kum. Tertahan / 100:").alignment = Alignment(horizontal="right")
    ws.cell(row=mhb_row, column=6, value=f"=F{tot_row}/100").number_format = '0.00'
    ws.cell(row=mhb_row, column=6).font = Font(bold=True, color="F59E0B")
    ws.cell(row=mhb_row, column=7, value=f'=IF(AND(F{mhb_row}>=2.2, F{mhb_row}<=3.1), "MEMENUHI (2.2 - 3.1)", "DI LUAR STANDAR")')
    ws.cell(row=mhb_row, column=7).font = Font(bold=True, color="059669")
    ws.cell(row=mhb_row, column=7).alignment = Alignment(horizontal="center")

    # Embedded Gradation Chart Table & LineChart
    ref_start = 17
    ws.cell(row=ref_start, column=1, value="Ukuran (mm)" if not is_en else "Size (mm)").font = Font(bold=True)
    ws.cell(row=ref_start, column=2, value="% Lolos Sampel" if not is_en else "Sample % Passing").font = Font(bold=True)
    ws.cell(row=ref_start, column=3, value="Batas Bawah (Zona 2)" if not is_en else "Lower Limit (Zone 2)").font = Font(bold=True)
    ws.cell(row=ref_start, column=4, value="Batas Atas (Zona 2)" if not is_en else "Upper Limit (Zone 2)").font = Font(bold=True)

    limits_z2 = [
        (0.15, "=G12", 0, 10),
        (0.30, "=G11", 8, 30),
        (0.60, "=G10", 35, 59),
        (1.18, "=G9", 55, 90),
        (2.36, "=G8", 75, 100),
        (4.75, "=G7", 90, 100),
        (9.5, "=G6", 100, 100)
    ]
    for idx, (sz, ref_cell, b_min, b_max) in enumerate(limits_z2):
        cr = ref_start + 1 + idx
        ws.cell(row=cr, column=1, value=sz)
        ws.cell(row=cr, column=2, value=ref_cell)
        ws.cell(row=cr, column=3, value=b_min)
        ws.cell(row=cr, column=4, value=b_max)

    chart = LineChart()
    chart.title = "Kurva Gradasi Agregat Halus (SNI 03-1968-1990)" if not is_en else "Fine Aggregate Gradation Curve"
    chart.style = 13
    chart.y_axis.title = "% Lolos Kumulatif" if not is_en else "Cumulative % Passing"
    chart.x_axis.title = "Ukuran Saringan (mm)" if not is_en else "Sieve Opening (mm)"
    chart.width = 16
    chart.height = 11

    data = Reference(ws, min_col=2, min_row=ref_start, max_col=4, max_row=ref_start+7)
    cats = Reference(ws, min_col=1, min_row=ref_start+1, max_row=ref_start+7)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, "I5")

    for col in range(1, 8): ws.column_dimensions[get_column_letter(col)].width = 16 if col in (2, 3, 4, 6, 7) else 12

# 7. COARSE GRADATION (with EMBEDDED CHART)
def export_ca_gradation(ws, payload, is_en=False):
    ws.title = "Gradasi Agregat Kasar"
    format_sheet_headers(ws, "Laporan Analisis Gradasi & MHB Agregat Kasar" if not is_en else "Coarse Aggregate Sieve Analysis & Fineness Modulus Report", "SNI 03-1968-1990 / ASTM C136", theme_color="E05638", max_col=7)

    headers = ["No", "Nomor Ayakan" if not is_en else "Sieve No.", "Lubang (mm)" if not is_en else "Opening (mm)", "Berat Tertahan (g)" if not is_en else "Retained (g)", "% Tertahan" if not is_en else "% Retained", "% Kum. Tertahan" if not is_en else "Cum. % Retained", "% Lolos Kumulatif" if not is_en else "Cum. % Passing"]
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_CA
        cell.alignment = Alignment(horizontal="center")

    weights = payload.get('weights', [0.0]*10)
    if len(weights) < 10: weights = [0.0]*10
    sieves = [
        ("1 1/2\"", 38.1), ("3/4\"", 19.1), ("3/8\"", 9.5), ("No. 4", 4.75),
        ("No. 8", 2.36), ("No. 16", 1.18), ("No. 30", 0.60), ("No. 50", 0.30),
        ("No. 100", 0.15), ("Pan", 0.0)
    ]

    start_row = 6
    for i, (name, size) in enumerate(sieves):
        r = start_row + i
        ws.cell(row=r, column=1, value=i+1).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=2, value=name).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=3, value=size).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=4, value=float(weights[i] or 0)).number_format = '0.0'
        ws.cell(row=r, column=5, value=f"=IF($D$16>0, (D{r}/$D$16)*100, 0)").number_format = '0.00'
        if i == 0:
            ws.cell(row=r, column=6, value=f"=E{r}").number_format = '0.00'
        elif i == len(sieves) - 1:
            ws.cell(row=r, column=6, value=f"=F{r-1}").number_format = '0.00'
        else:
            ws.cell(row=r, column=6, value=f"=F{r-1}+E{r}").number_format = '0.00'

        if i == len(sieves) - 1:
            ws.cell(row=r, column=7, value="-").alignment = Alignment(horizontal="center")
        else:
            ws.cell(row=r, column=7, value=f"=100-F{r}").number_format = '0.00'

        for c in range(1, 8): ws.cell(row=r, column=c).border = THIN_BORDER

    tot_row = start_row + len(sieves)
    ws.merge_cells(f"A{tot_row}:C{tot_row}")
    ws.cell(row=tot_row, column=1, value="TOTAL SUM:" if is_en else "JUMLAH TOTAL:").alignment = Alignment(horizontal="center")
    ws.cell(row=tot_row, column=4, value="=SUM(D6:D15)").number_format = '0.0'
    ws.cell(row=tot_row, column=5, value="=SUM(E6:E15)").number_format = '0.00'
    ws.cell(row=tot_row, column=6, value="=SUM(F6:F14)").number_format = '0.00' # excl pan
    ws.cell(row=tot_row, column=7, value="-").alignment = Alignment(horizontal="center")
    for c in range(1, 8):
        ws.cell(row=tot_row, column=c).font = Font(bold=True)
        ws.cell(row=tot_row, column=c).fill = TOTAL_ROW_FILL
        ws.cell(row=tot_row, column=c).border = THIN_BORDER

    mhb_row = tot_row + 1
    ws.merge_cells(f"A{mhb_row}:E{mhb_row}")
    ws.cell(row=mhb_row, column=1, value="Modulus Halus Butir (MHB / FM) = Σ % Kum. Tertahan / 100:").alignment = Alignment(horizontal="right")
    ws.cell(row=mhb_row, column=6, value=f"=F{tot_row}/100").number_format = '0.00'
    ws.cell(row=mhb_row, column=6).font = Font(bold=True, color="E05638")
    ws.cell(row=mhb_row, column=7, value=f'=IF(AND(F{mhb_row}>=5.0, F{mhb_row}<=8.0), "MEMENUHI (5.0 - 8.0)", "DI LUAR STANDAR")')
    ws.cell(row=mhb_row, column=7).font = Font(bold=True, color="059669")
    ws.cell(row=mhb_row, column=7).alignment = Alignment(horizontal="center")

    # Embedded Gradation Chart Table
    ref_start = 19
    ws.cell(row=ref_start, column=1, value="Ukuran (mm)" if not is_en else "Size (mm)").font = Font(bold=True)
    ws.cell(row=ref_start, column=2, value="% Lolos Sampel" if not is_en else "Sample % Passing").font = Font(bold=True)
    ws.cell(row=ref_start, column=3, value="Batas Bawah (40mm)" if not is_en else "Lower Limit (40mm)").font = Font(bold=True)
    ws.cell(row=ref_start, column=4, value="Batas Atas (40mm)" if not is_en else "Upper Limit (40mm)").font = Font(bold=True)

    chart_pts = [
        (4.8, "=G9", 0, 5),
        (10.0, "=G8", 10, 35),
        (20.0, "=G7", 30, 70),
        (40.0, "=G6", 95, 100)
    ]
    for idx, (sz, ref_cell, b_min, b_max) in enumerate(chart_pts):
        cr = ref_start + 1 + idx
        ws.cell(row=cr, column=1, value=sz)
        ws.cell(row=cr, column=2, value=ref_cell)
        ws.cell(row=cr, column=3, value=b_min)
        ws.cell(row=cr, column=4, value=b_max)

    chart = LineChart()
    chart.title = "Kurva Gradasi Agregat Kasar Ukuran Maksimum 40 mm (SNI 03-1968-1990)" if not is_en else "Coarse Aggregate Gradation Curve"
    chart.style = 13
    chart.y_axis.title = "% Lolos Kumulatif" if not is_en else "Cumulative % Passing"
    chart.x_axis.title = "Ukuran Saringan (mm)" if not is_en else "Sieve Opening (mm)"
    chart.width = 16
    chart.height = 11

    data = Reference(ws, min_col=2, min_row=ref_start, max_col=4, max_row=ref_start+4)
    cats = Reference(ws, min_col=1, min_row=ref_start+1, max_row=ref_start+4)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, "I5")

    for col in range(1, 8): ws.column_dimensions[get_column_letter(col)].width = 16 if col in (2, 3, 4, 6, 7) else 12

# 8. LOS ANGELES ABRASION (Coarse Aggregate)
def export_ca_abrasion(ws, payload, is_en=False):
    ws.title = "Keausan LA Kerikil"
    format_sheet_headers(ws, "Laporan Pengujian Keausan Los Angeles Agregat Kasar" if not is_en else "Coarse Aggregate Los Angeles Abrasion Report", "SNI 2417:2008 / ASTM C131", theme_color="E05638", max_col=7)

    samples = payload.get('samples', [{}])
    num_samples = max(1, len(samples))

    headers = ["No", "Parameter Pengukuran" if not is_en else "Parameter", "Notasi" if not is_en else "Symbol", "Satuan" if not is_en else "Unit"]
    for i in range(num_samples): headers.append(f"Sampel {i+1}")
    headers += ["Rerata" if not is_en else "Average", "Batas SNI 2417" if not is_en else "SNI 2417 Limit"]

    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_CA

    # Row 6: AAK
    ws.cell(row=6, column=1, value=1).alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=2, value="Berat Benda Uji Semula" if not is_en else "Initial Specimen Weight")
    ws.cell(row=6, column=3, value="AAK").alignment = Alignment(horizontal="center")
    ws.cell(row=6, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=6, column=5+i, value=float(s.get('aak', 0) or 0)).number_format = '0.0'
    start_c = get_column_letter(5)
    end_c = get_column_letter(4 + num_samples)
    ws.cell(row=6, column=5+num_samples, value=f"=AVERAGE({start_c}6:{end_c}6)").number_format = '0.0'
    ws.cell(row=6, column=6+num_samples, value="5000 gr")
    for c in range(1, 7 + num_samples): ws.cell(row=6, column=c).border = THIN_BORDER

    # Row 7: BAK
    ws.cell(row=7, column=1, value=2).alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=2, value="Berat Tertahan Saringan No. 12" if not is_en else "Retained on Sieve No. 12")
    ws.cell(row=7, column=3, value="BAK").alignment = Alignment(horizontal="center")
    ws.cell(row=7, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i, s in enumerate(samples): ws.cell(row=7, column=5+i, value=float(s.get('bak', 0) or 0)).number_format = '0.0'
    ws.cell(row=7, column=5+num_samples, value=f"=AVERAGE({start_c}7:{end_c}7)").number_format = '0.0'
    ws.cell(row=7, column=6+num_samples, value="Saringan 1.70 mm")
    for c in range(1, 7 + num_samples): ws.cell(row=7, column=c).border = THIN_BORDER

    # Row 8: Loss Weight (AAK - BAK)
    ws.cell(row=8, column=1, value=3).alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=2, value="Berat Butir Aus (Massa Aus)" if not is_en else "Abrasion Mass Loss")
    ws.cell(row=8, column=3, value="AAK - BAK").alignment = Alignment(horizontal="center")
    ws.cell(row=8, column=4, value="gram").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=8, column=5+i, value=f"={cl}6-{cl}7").number_format = '0.0'
    ws.cell(row=8, column=5+num_samples, value=f"=AVERAGE({start_c}8:{end_c}8)").number_format = '0.0'
    ws.cell(row=8, column=6+num_samples, value="Selisih")
    for c in range(1, 7 + num_samples): ws.cell(row=8, column=c).border = THIN_BORDER

    # Row 9: Abrasion Value % = ((AAK - BAK)/AAK)*100
    ws.cell(row=9, column=1, value=4).alignment = Alignment(horizontal="center")
    ws.cell(row=9, column=2, value="Nilai Keausan Los Angeles" if not is_en else "LA Abrasion Value")
    ws.cell(row=9, column=3, value="((AAK - BAK) / AAK) * 100")
    ws.cell(row=9, column=4, value="%").alignment = Alignment(horizontal="center")
    for i in range(num_samples):
        cl = get_column_letter(5 + i)
        ws.cell(row=9, column=5+i, value=f"=IF({cl}6>0, (({cl}6-{cl}7)/{cl}6)*100, 0)").number_format = '0.00'
    ws.cell(row=9, column=5+num_samples, value=f"=AVERAGE({start_c}9:{end_c}9)").number_format = '0.00'
    ws.cell(row=9, column=5+num_samples).font = Font(bold=True, color="E05638")
    ws.cell(row=9, column=6+num_samples, value="Maks. 40.0%")
    for c in range(1, 7 + num_samples): ws.cell(row=9, column=c).border = THIN_BORDER

    # Status Row
    ws.cell(row=10, column=1, value=5).alignment = Alignment(horizontal="center")
    ws.cell(row=10, column=2, value="Evaluasi SNI 2417:2008" if not is_en else "SNI 2417 Evaluation")
    ws.cell(row=10, column=3, value="Kriteria Kelayakan")
    ws.cell(row=10, column=4, value="-").alignment = Alignment(horizontal="center")
    ws.merge_cells(f"E10:{end_c}10")
    avg_col = get_column_letter(5 + num_samples)
    ws.cell(row=10, column=5+num_samples, value=f'=IF({avg_col}9<=40.0, "MEMENUHI SYARAT (<= 40%)", "TIDAK MEMENUHI SYARAT (> 40%)")')
    ws.cell(row=10, column=5+num_samples).font = Font(bold=True, color="059669")
    ws.cell(row=10, column=6+num_samples, value="Beton Struktural")
    for c in range(1, 7 + num_samples): ws.cell(row=10, column=c).border = THIN_BORDER

    for col in range(1, 7 + num_samples): ws.column_dimensions[get_column_letter(col)].width = 24 if col in (2, 3) else 14

# 9. ORGANIC IMPURITIES (Fine Aggregate)
def export_fa_organic(ws, payload, is_en=False):
    ws.title = "Zat Organik Pasir"
    format_sheet_headers(ws, "Laporan Pengujian Kadar Zat Organik Agregat Halus" if not is_en else "Fine Aggregate Organic Impurities Test Report", "SNI 03-2816-1992 / ASTM C40", theme_color="F59E0B", max_col=6)

    samples = payload.get('samples', [{}])
    headers = ["No", "Nama Sampel" if not is_en else "Sample Name", "Skala Warna (Gardner)" if not is_en else "Color Scale", "Perbandingan Standar" if not is_en else "Comparison", "Status Kelayakan" if not is_en else "Evaluation Status", "Keterangan" if not is_en else "Notes"]
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL_FA

    for i, s in enumerate(samples):
        r = 6 + i
        ws.cell(row=r, column=1, value=i+1).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=2, value=s.get('name', f"Sampel {i+1}"))
        lvl = int(s.get('level', 1) or 1)
        ws.cell(row=r, column=3, value=f"Tingkat {lvl}").alignment = Alignment(horizontal="center")
        cmp_str = s.get('standardComparison', 'lighter')
        cmp_label = "Lebih Terang dari Standar" if cmp_str == 'lighter' else ("Setara Standar (No. 3)" if cmp_str == 'match' else "Lebih Gelap dari Standar")
        ws.cell(row=r, column=4, value=cmp_label)
        is_pass = (lvl <= 3 and cmp_str != 'darker')
        ws.cell(row=r, column=5, value="MEMENUHI STANDAR" if is_pass else "TIDAK MEMENUHI (PERLU UJI KUAT)").font = Font(bold=True, color="059669" if is_pass else "DC2626")
        ws.cell(row=r, column=6, value="Larutan NaOH 3%")
        for c in range(1, 7): ws.cell(row=r, column=c).border = THIN_BORDER

    for col in range(1, 7): ws.column_dimensions[get_column_letter(col)].width = 20
