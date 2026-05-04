import sys
import os

sys.stdout.reconfigure(encoding="utf-8")

BANNER = """
 P R I N T E R   C L I
  ESC/POS Thermal Printer CLI * Print Receipts, QR Codes & More
  Supports 58mm/80mm paper * Windows Native
"""

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "config.json")

MENU_ITEMS = [
    {"key": "1", "label": "Quick QR", "desc": "Print QR code from text or URL"},
    {"key": "2", "label": "Print File", "desc": "Print JSON/TXT from data/ folder"},
    {"key": "3", "label": "Print Receipt", "desc": "Build receipt with items & totals"},
    {"key": "4", "label": "Print Template", "desc": "Use predefined receipt templates"},
    {"key": "5", "label": "Test Print", "desc": "Quick test page to verify printer"},
    {"key": "6", "label": "Manage Printers", "desc": "List, set default, check status"},
    {"key": "7", "label": "Settings", "desc": "Set default printer & paper size"},
    {"key": "q", "label": "Exit", "desc": "Quit the program"},
]

PRINT_MENU = [
    {"key": "1", "label": "Browse Files", "desc": "Select from data/ folder"},
    {"key": "2", "label": "Custom Path", "desc": "Enter file path manually"},
    {"key": "b", "label": "Back", "desc": "Return to main menu"},
]

TEMPLATE_MENU = [
    {"key": "1", "label": "Cash Close", "desc": "End-of-day cash report"},
    {"key": "2", "label": "Receipt", "desc": "Standard payment receipt"},
    {"key": "3", "label": "Simple", "desc": "Minimal text-only receipt"},
    {"key": "b", "label": "Back", "desc": "Return to main menu"},
]

SETTINGS_MENU = [
    {"key": "1", "label": "Set Printer", "desc": "Choose default printer"},
    {"key": "2", "label": "Paper Size", "desc": "Set default paper size"},
    {"key": "3", "label": "QR Error Corr.", "desc": "Set QR error correction level"},
    {"key": "4", "label": "Reset", "desc": "Reset all settings to defaults"},
    {"key": "b", "label": "Back", "desc": "Return to main menu"},
]

import json


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "default_printer": None,
        "default_paper_size": "58",
        "default_qr_ec": "M",
    }


def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_config():
    return load_config()

def clear_screen():
    if os.name == "nt":
        os.system("cls")
        # cls consumes the first char of next output; print a blank line to absorb it
        print("", end="")
    else:
        os.system("clear")

def print_banner():
    clear_screen()
    print("")  # extra line to survive cls first-char loss on Windows
    print(BANNER)
    print(f"  {'~' * 55}")
    print()


def print_boxed(title):
    width = 43
    print()
    print(f"  +{'-' * width}+")
    print(f"  | {title:^{width}} |")
    print(f"  +{'-' * width}+")
    print()


def print_menu(items, title="MAIN MENU"):
    if title == "MAIN MENU":
        print_banner()
    else:
        print_boxed(title)
    for item in items:
        print(f"  [{item['key']}] {item['label']:<25} {item['desc']}")
    print()


def prompt(msg, default=None):
    if default is not None:
        val = input(f"  {msg} [{default}]: ").strip()
        return val if val else default
    return input(f"  {msg}: ").strip()


def confirm(msg):
    val = input(f"  {msg} (y/N): ").strip().lower()
    return val in ("y", "yes")


def get_choice(items):
    valid = [item["key"] for item in items]
    while True:
        choice = input("  > ").strip().lower()
        if choice in valid:
            return choice
        print(f"  Invalid choice. Options: {', '.join(valid)}")


def strip_escpos(data_bytes):
    result = bytearray()
    i = 0
    while i < len(data_bytes):
        b = data_bytes[i]
        if b == 0x1B:
            if i + 1 < len(data_bytes) and data_bytes[i + 1] == 0x40:
                i += 2
            elif i + 1 < len(data_bytes) and data_bytes[i + 1] == 0x21:
                i += 3
            elif i + 2 < len(data_bytes) and data_bytes[i + 1] == 0x61:
                i += 3
            elif i + 2 < len(data_bytes) and data_bytes[i + 1] == 0x4D:
                i += 3
            elif i + 3 < len(data_bytes) and data_bytes[i + 1] == 0x70:
                i += 4
            else:
                i += 2
        elif b == 0x1D:
            if i + 4 < len(data_bytes) and data_bytes[i + 1:i + 3] == b"(k":
                plen = data_bytes[i + 2] | (data_bytes[i + 3] << 8)
                i += 4 + plen
            elif i + 7 < len(data_bytes) and data_bytes[i + 1:i + 3] == b"v0":
                width_bytes = data_bytes[i + 4] | (data_bytes[i + 5] << 8)
                height = data_bytes[i + 6] | (data_bytes[i + 7] << 8)
                image_len = width_bytes * height
                i += 8 + image_len
            elif i + 2 < len(data_bytes) and data_bytes[i + 1] == 0x56:
                i += 3
            elif i + 4 < len(data_bytes) and data_bytes[i + 1:i + 3] == b"v0":
                i += 5
            else:
                i += 2
        elif b == 0x0A:
            result.append(b)
            i += 1
        else:
            result.append(b)
            i += 1
    try:
        return result.decode("cp437", errors="replace")
    except Exception:
        return result.decode("utf-8", errors="replace")


def show_preview(data_bytes, context=None):
    from cli.terminal_qr import render_to_terminal

    width = 48
    print()
    print(f"  +{'=' * width}+")
    print(f"  | {'PREVIEW':^{width}} |")
    print(f"  +{'=' * width}+")
    print()

    has_native_qr = b"\x1d(k" in data_bytes
    has_bitmap_qr = b"\x1dv0" in data_bytes
    has_qr = has_native_qr or has_bitmap_qr

    if has_qr and context and context.get("qr_text"):
        qr_text = context["qr_text"]
        print(f"  QR Code: {qr_text}")
        print()
        qr_visual = render_to_terminal(qr_text, max_width=36)
        for line in qr_visual.split("\n"):
            print(f"  {line}")
        print()

    text = strip_escpos(data_bytes)
    lines = text.split("\n")
    max_line = 20
    char_width = 32

    non_empty = [l for l in lines if l.strip()]
    if non_empty:
        print(f"  Content ({len(data_bytes)} bytes):")
        print(f"  {'-' * char_width}")
        for line in lines[:max_line]:
            display = line[:char_width]
            if display.strip():
                print(f"  {display}")
        if len(lines) > max_line:
            print(f"  ... ({len(lines) - max_line} more lines)")
        print(f"  {'-' * char_width}")
        print()

    print(f"  Size: {len(data_bytes)} bytes | {len(lines)} lines")
    print()
    print(f"  +{'=' * width}+")


def send_with_preview(data_bytes, context=None):
    show_preview(data_bytes, context)
    if not confirm("  Continue print?"):
        print("  Print cancelled.")
        return False

    config = get_config()
    from cli.printer import send_to_printer, PrinterError

    printer = config.get("default_printer") or prompt("  Printer name (empty for default)", "") or None
    try:
        name = send_to_printer(data_bytes, printer_name=printer)
        print(f"\n  Sent to printer: {name}")
        return True
    except PrinterError as e:
        print(f"\n  Printer error: {e}")
        return False
    except Exception as e:
        print(f"\n  Error: {e}")
        return False


def run_qr(args):
    from cli.commands.qr import build_qr

    config = get_config()
    print_boxed("QUICK QR")
    text = prompt("Enter text or URL")
    if not text:
        print("  Error: text cannot be empty")
        input("  Press Enter to continue...")
        return

    size = prompt("Paper size", config.get("default_paper_size", "58"))
    ec = prompt("Error correction (L/M/Q/H)", config.get("default_qr_ec", "M"))
    cell_size_input = prompt("Cell size (empty for auto)", "")
    cell_size = int(cell_size_input) if cell_size_input.isdigit() else None
    do_cut = confirm("Cut paper after print?")

    try:
        data_bytes = build_qr(
            text=text, size=size, cell_size=cell_size, error_correction=ec.upper(), cut=do_cut
        )
    except Exception as e:
        print(f"\n  Error: {e}")
        input("  Press Enter to continue...")
        return

    send_with_preview(data_bytes, context={"qr_text": text})


def run_print_file(args):
    from cli.commands.print import list_data_files, resolve_file, build_from_json, build_from_text, get_data_dir
    import json

    while True:
        print_menu(PRINT_MENU, "PRINT FILE")
        choice = get_choice(PRINT_MENU)

        if choice == "b":
            return

        filepath = None

        if choice == "1":
            files = list_data_files()
            if not files:
                print_boxed("PRINT FILE")
                print("  No files found in data/ directory.")
                print("  Add .json or .txt files to the data/ folder first.")
                print()
                input("  Press Enter to continue...")
                return

            print_boxed("SELECT FILE")
            for i, f in enumerate(files):
                print(f"  [{i + 1}] {f['name']:<30} ({f['type']})")
            print()
            file_choice = input("  Select file number (or 'b' to go back): ").strip().lower()
            if file_choice == "b":
                continue
            idx = int(file_choice) - 1 if file_choice.isdigit() else -1
            if 0 <= idx < len(files):
                filepath = files[idx]["path"]
            else:
                print("  Invalid selection")
                input("  Press Enter to continue...")
                continue

        elif choice == "2":
            filepath = prompt("Enter file path")
            if not os.path.exists(filepath):
                resolved = resolve_file(filepath)
                if resolved:
                    filepath = resolved
                else:
                    print(f"  File not found: {filepath}")
                    input("  Press Enter to continue...")
                    continue

        if not filepath:
            continue

        ext = filepath.rsplit(".", 1)[-1] if "." in filepath else ""

        try:
            if ext == "json":
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                size = str(data.get("size", "58"))
                data_bytes = build_from_json(data, size=size)
            elif ext == "txt":
                with open(filepath, "r", encoding="utf-8") as f:
                    text = f.read()
                data_bytes = build_from_text(text, size="58")
            else:
                print(f"  Unsupported file type: .{ext}")
                input("  Press Enter to continue...")
                continue
        except Exception as e:
            print(f"\n  Error reading file: {e}")
            input("  Press Enter to continue...")
            continue

        ctx = {"source": os.path.basename(filepath)}
        if ext == "json":
            qr_val = data.get("qr")
            if qr_val:
                ctx["qr_text"] = qr_val
        send_with_preview(data_bytes, context=ctx)

        if not confirm("Print another file?"):
            return


def run_print_receipt(args):
    from cli.commands.receipt import build_receipt

    config = get_config()
    print_boxed("PRINT RECEIPT")

    title = prompt("Receipt title")
    if not title:
        print("  Error: title is required")
        input("  Press Enter to continue...")
        return

    size = prompt("Paper size", config.get("default_paper_size", "58"))
    do_cut = confirm("Cut paper?")

    items = []
    print()
    print("  Add items (empty name to finish):")
    while True:
        name = input("    Item name  : ").strip()
        if not name:
            break
        price = input("    Price      : ").strip()
        qty_input = input("    Qty        : ").strip()
        qty = int(qty_input) if qty_input.isdigit() and int(qty_input) > 0 else 1

        try:
            price_val = int(price)
        except ValueError:
            price_val = 0

        items.append({"name": name, "price": price_val, "qty": qty})
        total = price_val * qty
        print(f"    Added: {name} x{qty} = {total:,}")
        print()

    lines = []
    for item in items:
        lines.append(f"{item['name']} x{item['qty']}:{item['price'] * item['qty']:,}")

    if items:
        subtotal = sum(i["price"] * i["qty"] for i in items)
        lines.append(f"Subtotal:{subtotal:,}")

    qr = None
    qr_yes = confirm("  Add QR code?")
    if qr_yes:
        qr = prompt("  QR code data")

    if not lines:
        lines = [" "]

    try:
        data_bytes = build_receipt(
            title=title, lines=lines, qr=qr, size=size, cut=do_cut
        )
    except Exception as e:
        print(f"\n  Error: {e}")
        input("  Press Enter to continue...")
        return

    ctx = {}
    if qr:
        ctx["qr_text"] = qr
    send_with_preview(data_bytes, context=ctx)


def run_print_template(args):
    from cli.commands.template import build_from_template
    from cli.templates import load_template

    config = get_config()

    while True:
        print_menu(TEMPLATE_MENU, "PRINT TEMPLATE")
        choice = get_choice(TEMPLATE_MENU)

        if choice == "b":
            return

        template_map = {"1": "cash_close", "2": "receipt", "3": "simple"}
        template_name = template_map.get(choice)
        if not template_name:
            return

        try:
            tpl = load_template(template_name)
        except Exception as e:
            print(f"\n  Error loading template: {e}")
            input("  Press Enter to continue...")
            return

        print_boxed(f"TEMPLATE: {template_name}")
        print("  Fill in the fields (press Enter to skip):\n")

        data = {}

        if template_name == "cash_close":
            data["title"] = prompt("  Title", "LAPORAN KASIR")
            data["cashier"] = prompt("  Cashier", "")
            data["date"] = prompt("  Date", "")
            data["shift"] = prompt("  Shift", "")
            data["transaction_count"] = prompt("  Transaction count", "")
            data["total_sales"] = prompt("  Total sales", "")
            data["total_cash"] = prompt("  Total cash", "")
            data["total_non_cash"] = prompt("  Total non-cash", "")
            data["cash_in_drawer"] = prompt("  Cash in drawer", "")
            data["difference"] = prompt("  Difference", "")
            data["footer"] = prompt("  Footer", "Terima kasih")

        elif template_name == "receipt":
            data["title"] = prompt("  Title", "STRUK PEMBAYARAN")
            data["address"] = prompt("  Address", "")
            data["invoice"] = prompt("  Invoice number", "")
            data["date"] = prompt("  Date", "")
            data["cashier"] = prompt("  Cashier", "")
            data["total"] = prompt("  Total", "")
            data["payment"] = prompt("  Payment amount", "")
            data["change"] = prompt("  Change", "")
            data["footer"] = prompt("  Footer", "Terima kasih")

        elif template_name == "simple":
            data["title"] = prompt("  Title", "")

        data = {k: v for k, v in data.items() if v}

        if not data and template_name != "simple":
            print("  Error: at least some data is required")
            input("  Press Enter to continue...")
            continue

        size = prompt("Paper size", config.get("default_paper_size", "58"))
        do_cut = confirm("Cut paper?")

        try:
            data_bytes = build_from_template(
                template_name=template_name, data=data, size=size, cut_override=do_cut
            )
        except Exception as e:
            print(f"\n  Error: {e}")
            input("  Press Enter to continue...")
            continue

        send_with_preview(data_bytes, context={"template": template_name})

        if not confirm("Print another template?"):
            return


def run_test_print(args):
    from cli.escpos import ESCPOSBuilder
    from cli.formatter import center, divider
    from datetime import datetime

    config = get_config()
    builder = ESCPOSBuilder()
    builder.init()

    size = config.get("default_paper_size", "58")
    builder.align("center")
    builder.text(center("PAPER PUNCH", size=size))
    builder.text(center("POS PRINTER", size=size))
    builder.feed(1)
    builder.text(divider("-", size=size))
    builder.feed(1)
    builder.align("center")
    builder.text(center("[OK] Printer working", size=size))
    builder.text(center(f"Date: {datetime.now().strftime('%d/%m/%Y %H:%M')}", size=size))
    builder.feed(1)
    builder.text(divider("-", size=size))
    builder.feed(1)

    data_bytes = builder.get_bytes()

    print_boxed("TEST PRINT")
    show_preview(data_bytes)
    if not confirm("  Continue print?"):
        print("  Print cancelled.")
        return

    from cli.printer import send_to_printer, PrinterError

    printer = config.get("default_printer") or prompt("  Printer name (empty for default)", "") or None
    try:
        name = send_to_printer(data_bytes, printer_name=printer)
        print(f"\n  Sent to printer: {name}")
    except PrinterError as e:
        print(f"\n  Printer error: {e}")
    except Exception as e:
        print(f"\n  Error: {e}")


def run_manage_printers(args):
    from cli.commands.printers import show_printers, format_printers_list

    while True:
        default, printers = show_printers()
        print_boxed("MANAGE PRINTERS")
        print(format_printers_list(default, printers))
        print()
        print("  [1] Set as default printer")
        print("  [b] Back")
        print()

        choice = input("  > ").strip().lower()

        if choice == "b":
            return

        if choice == "1":
            print("\n  Available printers:")
            for i, p in enumerate(printers):
                marker = " (default)" if p["name"] == default else ""
                print(f"  [{i + 1}] {p['name']}{marker}")
            print()
            printer_choice = input("  Select printer number: ").strip()
            idx = int(printer_choice) - 1 if printer_choice.isdigit() else -1
            if 0 <= idx < len(printers):
                config = get_config()
                config["default_printer"] = printers[idx]["name"]
                save_config(config)
                print(f"\n  Default printer set to: {printers[idx]['name']}")
            else:
                print("  Invalid selection")

            print()
            input("  Press Enter to continue...")


def run_settings(args):
    while True:
        config = get_config()
        print_boxed("SETTINGS")
        print("  Current settings:")
        dp = config.get("default_printer") or "(system default)"
        print(f"    Default printer  : {dp}")
        print(f"    Paper size       : {config.get('default_paper_size', '58')}mm")
        print(f"    QR error corr.   : {config.get('default_qr_ec', 'M')}")
        print()

        print_menu(SETTINGS_MENU, "SETTINGS")
        choice = get_choice(SETTINGS_MENU)

        if choice == "b":
            return

        if choice == "1":
            from cli.commands.printers import show_printers
            default, printers = show_printers()
            print_boxed("SET DEFAULT PRINTER")
            for i, p in enumerate(printers):
                marker = " (current default)" if p["name"] == default else ""
                print(f"  [{i + 1}] {p['name']}{marker}")
            print("  [c] Custom name")
            print("  [x] Clear (use system default)")
            print()
            sel = input("  > ").strip().lower()
            if sel == "x":
                config["default_printer"] = None
                save_config(config)
                print("  Default printer cleared.")
            elif sel == "c":
                custom = input("  Printer name: ").strip()
                config["default_printer"] = custom if custom else None
                save_config(config)
                print(f"  Default printer set to: {config['default_printer']}")
            else:
                idx = int(sel) - 1 if sel.isdigit() else -1
                if 0 <= idx < len(printers):
                    config["default_printer"] = printers[idx]["name"]
                    save_config(config)
                    print(f"  Default printer set to: {printers[idx]['name']}")
                else:
                    print("  Invalid selection")
            input("  Press Enter to continue...")

        elif choice == "2":
            print_boxed("SET PAPER SIZE")
            print("  [1] 58mm")
            print("  [2] 80mm")
            print()
            sel = input("  > ").strip()
            if sel in ("1", "2"):
                config["default_paper_size"] = "58" if sel == "1" else "80"
                save_config(config)
                print(f"  Paper size set to: {config['default_paper_size']}mm")
            else:
                print("  Invalid selection")
            input("  Press Enter to continue...")

        elif choice == "3":
            print_boxed("SET QR ERROR CORRECTION")
            print("  [1] L (7% recovery)")
            print("  [2] M (15% recovery)")
            print("  [3] Q (25% recovery)")
            print("  [4] H (30% recovery)")
            print()
            sel = input("  > ").strip()
            ec_map = {"1": "L", "2": "M", "3": "Q", "4": "H"}
            if sel in ec_map:
                config["default_qr_ec"] = ec_map[sel]
                save_config(config)
                print(f"  QR error correction set to: {config['default_qr_ec']}")
            else:
                print("  Invalid selection")
            input("  Press Enter to continue...")

        elif choice == "4":
            config = {
                "default_printer": None,
                "default_paper_size": "58",
                "default_qr_ec": "M",
            }
            save_config(config)
            print("  Settings reset to defaults.")
            input("  Press Enter to continue...")


def run_interactive_menu(args=None):
    args = args or {}

    handlers = {
        "1": run_qr,
        "2": run_print_file,
        "3": run_print_receipt,
        "4": run_print_template,
        "5": run_test_print,
        "6": run_manage_printers,
        "7": run_settings,
    }

    while True:
        print_menu(MENU_ITEMS)
        choice = get_choice(MENU_ITEMS)

        if choice == "q":
            clear_screen()
            print("\n  Goodbye!\n")
            break

        handler = handlers.get(choice)
        if handler:
            handler(args)


def main():
    run_interactive_menu()


if __name__ == "__main__":
    main()
