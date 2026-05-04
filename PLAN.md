# PAPER PUNCH - POS Printer CLI

## Overview
ESC/POS Thermal Printer CLI dengan interactive menu, visual QR preview, dan form-based input.

## Structure
```
printer_cli/
├── cli/
│   ├── __init__.py
│   ├── __main__.py            # Entry point (auto-launches menu)
│   ├── printer.py             # win32print wrapper + error handling
│   ├── escpos.py              # ESC/POS builder (bold, underline, fonts, etc)
│   ├── qr.py                  # Native ESC/POS QR generator + validation
│   ├── formatter.py           # Text formatting & sizing
│   ├── templates.py           # Template system + file loading
│   ├── terminal_qr.py         # QR visual renderer for terminal
│   └── commands/
│       ├── __init__.py
│       ├── menu.py            # Interactive menu system
│       ├── qr.py              # QR build handler
│       ├── print.py           # File print handler
│       ├── receipt.py         # Receipt build handler
│       ├── template.py        # Template build handler
│       └── printers.py        # Printer list handler
├── data/
│   ├── sample_receipt.json    # Sample JSON receipt with QR
│   └── sample_text.txt        # Sample plain text
├── config.json                # Auto-created settings
├── run.py                     # Direct run entry point
└── PLAN.md
```

## Dependencies
| Package | Purpose | Status |
|---------|---------|--------|
| pywin32 | win32print API | Required |
| qrcode[pil] | QR visual preview | Required |
| pillow | Image processing for QR | Required |
| argparse | CLI subcommands | Built-in |

## Features

### 1. Quick QR
- Single flow: text → settings → preview → print
- Visual QR preview in terminal (scannable!)
- Auto cell-size based on paper width
- Error correction: L/M/Q/H

### 2. Print File
- Unified flow: select from data/ OR enter custom path
- Supports .json (structured receipt) and .txt (plain text)
- Auto-resolves file paths
- Preview with QR visual if applicable

### 3. Print Receipt
- Form-based item input (name, price, qty)
- Auto-calculates subtotals
- Optional QR code at bottom
- Paper size selection

### 4. Print Template
- Form-based input (no JSON required)
- 3 built-in templates: Cash Close, Receipt, Simple
- File-based template loading from `templates/` dir

### 5. Test Print
- Quick "PAPER PUNCH ✓" test page
- Verifies printer is online
- Shows timestamp

### 6. Manage Printers
- List available printers with status
- Set default printer (saved to config)
- Show offline/online status

### 7. Settings
- Set default printer
- Set default paper size (58/80mm)
- Set default QR error correction
- Reset to defaults
- Saved to `config.json`

## Preview System
All print actions show a preview before printing:
- QR codes rendered as scannable Unicode art
- Receipt content shown line by line
- File content preview for both JSON and TXT
- `Continue print? (y/N)` prompt before actual print

## Usage

### Interactive Menu (default)
```
python run.py
# or
python -m cli
```

### Direct Commands
```
python -m cli qr "SESSION-123"
python -m cli print sample_receipt
python -m cli receipt --title "TOKO" --lines "K:John"
python -m cli template cash_close --data '{"cashier":"John"}'
python -m cli printers
```

## Config File (config.json)
```json
{
  "default_printer": null,
  "default_paper_size": "58",
  "default_qr_ec": "M"
}
```

## ESC/POS Features
- Init, align (left/center/right)
- Text with bold, underline, double-width, double-height
- Font A/B switching
- Native QR code (GS k)
- Bitmap printing (GS v 0)
- Paper cut (full/partial)
- Cash drawer kick
