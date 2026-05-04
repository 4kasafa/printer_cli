# Printer CLI

ESC/POS Thermal Printer CLI untuk mencetak receipt, QR code, dan dokumen lainnya langsung dari terminal Windows. Mendukung kertas 58mm dan 80mm, dengan interface interactive menu dan direct CLI commands.

## Fitur

- **Interactive Menu** -- menu interaktif dengan form-based input, preview sebelum print, dan konfirmasi
- **QR Code** -- print QR code dari text atau URL menggunakan native ESC/POS command
- **Print File** -- print file JSON atau TXT dari folder `data/`
- **Print Receipt** -- buat receipt dengan item, harga, qty, dan auto-calculate subtotal
- **Print Template** -- gunakan template bawaan (Cash Close, Receipt, Simple) atau custom template
- **Test Print** -- halaman test untuk verifikasi printer
- **Manage Printers** -- list printer, set default printer, cek status
- **Settings** -- konfigurasi default printer, paper size, dan QR error correction

## Requirements

- **Python 3.8+**
- **Windows** (menggunakan `pywin32` untuk akses printer)
- Printer thermal ESC/POS yang terinstall di Windows

## Dependencies

| Package | Tujuan |
|---------|--------|
| `pywin32` | Akses Windows printer via `win32print` |
| `qrcode[pil]` | Render QR visual preview di terminal |
| `pillow` | Image processing untuk QR code |
| `argparse` | CLI subcommands (built-in) |

### Install Dependencies

```bash
pip install pywin32 qrcode[pil]
```

## Struktur Project

```
printer_cli/
├── cli/
│   ├── __main__.py            # Entry point & CLI subcommands
│   ├── printer.py             # win32print wrapper
│   ├── escpos.py              # ESC/POS builder (bold, align, font, dll)
│   ├── qr.py                  # Native ESC/POS QR generator
│   ├── formatter.py           # Text formatting & sizing
│   ├── templates.py           # Template system
│   ├── terminal_qr.py         # QR visual renderer untuk terminal
│   └── commands/
│       ├── menu.py            # Interactive menu system
│       ├── qr.py              # QR build handler
│       ├── print.py           # File print handler
│       ├── receipt.py         # Receipt build handler
│       ├── template.py        # Template build handler
│       └── printers.py        # Printer list handler
├── data/
│   ├── sample_receipt.json    # Contoh receipt JSON
│   └── sample_text.txt        # Contoh text file
├── config.json                # Settings (auto-created)
├── run.py                     # Direct run entry point
├── PLAN.md                    # Project plan
└── README.md                  # Dokumentasi ini
```

## Cara Menggunakan

### Mode 1: Interactive Menu (Default)

Jalankan tanpa argumen untuk masuk ke interactive menu:

```bash
python run.py
```

atau

```bash
python -m cli
```

Menu utama:

```
P R I N T E R   C L I
ESC/POS Thermal Printer CLI * Print Receipts, QR Codes & More
Supports 58mm/80mm paper * Windows Native
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
[1] Quick QR          Print QR code from text or URL
[2] Print File        Print JSON/TXT from data/ folder
[3] Print Receipt     Build receipt with items & totals
[4] Print Template    Use predefined receipt templates
[5] Test Print        Quick test page to verify printer
[6] Manage Printers   List, set default, check status
[7] Settings          Set default printer & paper size
[q] Exit              Quit the program
```

Setiap fitur akan:
1. Meminta input melalui form (bukan JSON mentah)
2. Menampilkan preview (termasuk visual QR code di terminal)
3. Meminta konfirmasi `y/N` sebelum print

### Mode 2: Direct CLI Commands

Gunakan subcommands langsung dari terminal:

#### QR Code

```bash
# Print QR dari text
python -m cli qr "SESSION-12345"

# Print QR dari URL
python -m cli qr "https://example.com"

# Dengan opsi custom
python -m cli qr "https://example.com" --size 80 --ec H --cell-size 6
```

Opsi QR:

| Argumen | Keterangan | Default |
|---------|------------|---------|
| `text` | Text/URL untuk diencode | (wajib) |
| `--size` | Paper size: `58` atau `80` | `58` |
| `--ec` | Error correction: `L`, `M`, `Q`, `H` | `M` |
| `--cell-size` | Ukuran cell QR (auto jika kosong) | auto |
| `--no-cut` | Jangan potong kertas setelah print | - |
| `--printer` | Nama printer spesifik | default |
| `--preview` | Preview saja tanpa print | - |
| `--copies` | Jumlah copy | `1` |

#### Print File

```bash
# Lihat file yang tersedia
python -m cli print --list

# Print file dari data/ folder
python -m cli print sample_receipt

# Print file dari path spesifik
python -m cli print C:\path\to\file.json

# Dengan paper size 80mm
python -m cli print sample_receipt --size 80
```

Format file JSON (`data/sample_receipt.json`):

```json
{
  "title": "TOKO ABC",
  "size": "58",
  "lines": [
    "Kopi Susu:15000",
    "Nasi Goreng:20000",
    "Es Teh:5000",
    "Subtotal:40000"
  ],
  "qr": "https://example.com"
}
```

Format file TXT:

```
TOKO ABC
------------------------
Kopi Susu       15000
Nasi Goreng     20000
Es Teh           5000
------------------------
Subtotal        40000
```

#### Receipt

```bash
# Receipt sederhana
python -m cli receipt --title "TOKO ABC" --lines "Kopi Susu:15000" "Nasi Goreng:20000" "Subtotal:35000"

# Dengan QR code
python -m cli receipt --title "TOKO ABC" --lines "Total:50000" --qr "https://example.com"

# Paper size 80mm
python -m cli receipt --title "TOKO ABC" --lines "Item:10000" --size 80
```

#### Template

List template tersedia:

| Template | Deskripsi |
|----------|-----------|
| `cash_close` | Laporan kasir (end-of-day report) |
| `receipt` | Struk pembayaran standar |
| `simple` | Minimal text-only receipt |

```bash
# Cash Close template
python -m cli template cash_close --data '{"cashier":"John","date":"05/05/2026","shift":"Pagi","transaction_count":"25","total_sales":"1.500.000","total_cash":"1.200.000","total_non_cash":"300.000","cash_in_drawer":"1.200.000","difference":"0","footer":"Terima kasih"}'

# Receipt template
python -m cli template receipt --data '{"title":"TOKO ABC","address":"Jl. Contoh No.1","invoice":"INV-001","date":"05/05/2026","cashier":"John","total":"50.000","payment":"100.000","change":"50.000","footer":"Terima kasih"}'

# Simple template
python -m cli template simple --data '{"title":"NOTA"}'
```

#### Manage Printers

```bash
# List semua printer yang tersedia
python -m cli printers
```

#### Interactive Menu (via CLI)

```bash
python -m cli menu
```

## Preview System

Semua print action menampilkan preview sebelum mengirim ke printer:

1. **QR codes** -- dirender sebagai Unicode block art yang bisa discan langsung dari terminal
2. **Receipt content** -- ditampilkan line by line
3. **File content** -- preview untuk JSON dan TXT

Setelah preview, akan muncul prompt:

```
Continue print? (y/N):
```

Ketik `y` untuk print, atau apapun untuk batal.

## Settings (config.json)

File `config.json` dibuat otomatis saat pertama kali menyimpan settings:

```json
{
  "default_printer": null,
  "default_paper_size": "58",
  "default_qr_ec": "M"
}
```

| Key | Keterangan |
|-----|------------|
| `default_printer` | Nama printer default (null = system default) |
| `default_paper_size` | Paper size default: `"58"` atau `"80"` |
| `default_qr_ec` | QR error correction: `"L"`, `"M"`, `"Q"`, `"H"` |

Untuk mengubah settings, gunakan menu **[7] Settings** atau edit `config.json` secara manual.

## Custom Templates

Buat file JSON di folder `templates/`:

```json
{
  "title": "CUSTOM TEMPLATE",
  "sections": [
    {"type": "center", "text": "{title}"},
    {"type": "divider"},
    {"type": "line", "left": "Nama", "right": "{name}"},
    {"type": "line", "left": "Tanggal", "right": "{date}"},
    {"type": "divider"},
    {"type": "center", "text": "{footer}"}
  ],
  "qr_field": "qr_data",
  "cut": true
}
```

Section types yang tersedia:

| Type | Keterangan |
|------|------------|
| `center` | Text rata tengah |
| `divider` | Garis pembatas (---) |
| `line` | Key-value pair (kiri:kanan) |
| `items` | List item dengan harga |

## ESC/POS Features

- Init printer
- Text alignment (left/center/right)
- Bold, underline, double-width, double-height
- Font A/B switching
- Native QR code via `GS ( k` command
- Bitmap printing via `GS v 0` command
- Paper cut (full/partial)
- Cash drawer kick

## Troubleshooting

**Printer tidak terdeteksi**
- Pastikan printer thermal sudah terinstall di Windows
- Jalankan `python -m cli printers` untuk melihat daftar printer

**QR code tidak keluar di print**
- Pastikan printer mendukung native ESC/POS QR code
- Cek ukuran QR -- terlalu besar untuk kertas 58mm

**Unicode error di terminal**
- Pastikan terminal menggunakan encoding UTF-8
- Project sudah menghandle `sys.stdout.reconfigure(encoding="utf-8")`

**ModuleNotFoundError: No module named 'cli'**
- Gunakan `python run.py` alih-alih `python -m cli`
- Pastikan dijalankan dari root directory `printer_cli/`
