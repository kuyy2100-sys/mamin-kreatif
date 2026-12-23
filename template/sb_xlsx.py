# Ekstrak potongan sheet Excel SIBOLAKU jadi JSON untuk mockup jendela file (adegan sb_file).
# Pakai: python3 template/sb_xlsx.py "<file.xlsx>" "<sheet>" <baris_header> <jumlah_baris> <kolom_awal> <kolom_akhir> out.json
# Menyimpan: judul (A1), sub (A2), header, baris (nilai tampil + warna isi + warna/tebal font), lebar kolom.
import sys, json, openpyxl, datetime
from openpyxl.utils import get_column_letter
f, sh, hr, n, c0, c1, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
wb = openpyxl.load_workbook(f, data_only=True); ws = wb[sh]
def rgb(c):
    try:
        v = c.rgb if c is not None and c.type == 'rgb' else None
        return '#' + v[-6:] if isinstance(v, str) and v not in ('00000000',) else None
    except Exception: return None
def show(cell):
    v = cell.value
    if v is None: return ''
    if isinstance(v, (datetime.date, datetime.datetime)): return v.strftime('%d-%b-%Y')
    fmt = cell.number_format or ''
    if isinstance(v, (int, float)):
        if '%' in fmt: return f"{round(v*100)}%"
        if 'Rp' in fmt or (isinstance(v, (int, float)) and abs(v) >= 1000 and '#,##' in fmt):
            s = f"{v:,.0f}".replace(',', '.'); return ('Rp' + s) if 'Rp' in fmt else s
        if isinstance(v, float) and v.is_integer(): return str(int(v))
        return str(round(v, 2)) if isinstance(v, float) else str(v)
    return str(v)
def cell(c):
    fill = rgb(c.fill.fgColor) if c.fill and c.fill.fill_type == 'solid' else None
    return {'v': show(c), 'bg': fill, 'fc': rgb(c.font.color) if c.font and c.font.color else None, 'b': bool(c.font and c.font.b),
            'al': (c.alignment.horizontal if c.alignment else None) or ('right' if isinstance(c.value, (int, float)) else None)}
cols = list(range(c0, c1 + 1))
d = {'judul': show(ws.cell(1, 1)), 'sub': show(ws.cell(2, 1)),
     'lebar': [round((ws.column_dimensions[get_column_letter(c)].width or 9) * 7.2) for c in cols],
     'header': [cell(ws.cell(hr, c)) for c in cols],
     'baris': [[cell(ws.cell(r, c)) for c in cols] for r in range(hr + 1, hr + 1 + n)]}
json.dump(d, open(out, 'w'), ensure_ascii=False)
print(out, d['judul'], '|', [h['v'] for h in d['header']])
