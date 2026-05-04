import sys
import os

if not hasattr(sys, '_cli_path_set'):
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    sys._cli_path_set = True

import argparse
import json
import sys

from cli.printer import send_to_printer, send_with_copies, PrinterError
from cli.templates import list_available_templates
from cli.formatter import format_line, center, divider, wrap_text

from cli.commands.qr import build_qr
from cli.commands.print import build_from_json, build_from_text, list_data_files, resolve_file, get_data_dir
from cli.commands.receipt import build_receipt
from cli.commands.template import build_from_template
from cli.commands.printers import show_printers, format_printers_list
from cli.commands.menu import run_interactive_menu, show_preview, confirm
from cli.commands.qr import build_qr


def add_common_args(parser):
    parser.add_argument("--size", choices=["58", "80"], default="58", help="Paper size (58mm or 80mm)")
    parser.add_argument("--printer", default=None, help="Printer name")
    parser.add_argument("--preview", action="store_true", help="Preview instead of printing")
    parser.add_argument("--copies", type=int, default=1, help="Number of copies")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")


def handle_print(args):
    if args.list:
        files = list_data_files()
        if not files:
            print("No files found in data/ directory")
            return
        print(f"Files in data/ ({get_data_dir()}):\n")
        for f in files:
            print(f"  {f['name']:<30} ({f['type']})")
        print(f"\n  Usage: python -m cli print <name>")
        return

    target = args.file
    if not target:
        print("Error: specify a file name or path. Use --list to see available files.")
        sys.exit(1)

    filepath = resolve_file(target)
    if not filepath:
        print(f"Error: file '{target}' not found in data/ or as absolute path")
        sys.exit(1)

    if args.verbose:
        print(f"Resolved: {filepath}")

    ext = filepath.rsplit(".", 1)[-1] if "." in filepath else ""

    if ext == "json":
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        size = str(data.get("size", args.size))
        data_bytes = build_from_json(data, size=size)
        args.qr_text = data.get("qr")
    elif ext == "txt":
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        data_bytes = build_from_text(text, size=args.size)
    else:
        print(f"Error: unsupported file type '.{ext}'. Use .json or .txt")
        sys.exit(1)

    _send_or_preview(data_bytes, args)


def handle_qr(args):
    if not args.text:
        print("Error: specify text to encode in QR code")
        sys.exit(1)

    if args.verbose:
        print(f"QR data: {args.text[:50]}{'...' if len(args.text) > 50 else ''}")
        print(f"Cell size: {args.cell_size or 'auto'}")
        print(f"Error correction: {args.ec}")

    data_bytes = build_qr(
        text=args.text,
        size=args.size,
        cell_size=args.cell_size,
        error_correction=args.ec,
        cut=not args.no_cut,
    )

    _send_or_preview(data_bytes, args)


def handle_receipt(args):
    if not args.title and not args.lines:
        print("Error: specify --title or --lines")
        sys.exit(1)

    if args.verbose:
        print(f"Title: {args.title}")
        print(f"Lines: {args.lines}")
        print(f"QR: {'yes' if args.qr else 'no'}")

    data_bytes = build_receipt(
        title=args.title,
        lines=args.lines,
        qr=args.qr,
        size=args.size,
        cut=not args.no_cut,
    )

    _send_or_preview(data_bytes, args)


def handle_template(args):
    if not args.name:
        print("Error: specify template name")
        sys.exit(1)

    if args.data:
        data = json.loads(args.data)
    else:
        data = {}

    if args.verbose:
        print(f"Template: {args.name}")
        print(f"Data: {data}")

    data_bytes = build_from_template(
        template_name=args.name,
        data=data,
        size=args.size,
        cut_override=not args.no_cut if args.no_cut else None,
    )

    _send_or_preview(data_bytes, args)


def handle_printers(args):
    default, printers = show_printers()
    print(format_printers_list(default, printers))


def handle_menu(args):
    run_interactive_menu({"verbose": args.verbose})


def _preview_full(data_bytes, args):
    ctx = {}
    if hasattr(args, "qr_text") and args.qr_text:
        ctx["qr_text"] = args.qr_text
    elif hasattr(args, "qr") and args.qr:
        ctx["qr_text"] = args.qr
    elif hasattr(args, "text"):
        ctx["qr_text"] = args.text
    show_preview(data_bytes, ctx)


def _send_or_preview(data_bytes, args):
    _preview_full(data_bytes, args)

    if args.preview:
        if not confirm("  Continue print?"):
            print("  Print cancelled.")
            return

    if not args.preview:
        if not confirm("  Continue print?"):
            print("  Print cancelled.")
            return

    try:
        if args.copies > 1:
            name, sent = send_with_copies(data_bytes, printer_name=args.printer, copies=args.copies)
            print(f"Sent {sent} copies to printer: {name}")
        else:
            if args.printer:
                send_to_printer(data_bytes, printer_name=args.printer)
                print(f"Sent to printer: {args.printer}")
            else:
                from cli.printer import get_default_printer
                default = get_default_printer()
                send_to_printer(data_bytes)
                print(f"Sent to default printer: {default}")
    except PrinterError as e:
        print(f"Printer error: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        prog="printer-cli",
        description="CLI Printer - ESC/POS thermal printer interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m cli qr "SESSION-12345"
  python -m cli qr "https://example.com" --size 6 --ec H
  python -m cli print receipt_001
  python -m cli print path/to/file.json
  python -m cli print --list
  python -m cli receipt --title "TOKO" --lines "Kasir:John" "Total:50000"
  python -m cli template cash_close --data '{"cashier":"John"}'
  python -m cli printers
""",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # QR subcommand
    qr_parser = subparsers.add_parser("qr", help="Print standalone QR code")
    qr_parser.add_argument("text", help="Text to encode in QR code")
    qr_parser.add_argument("--cell-size", type=int, default=None, help="QR cell size (auto if not set)")
    qr_parser.add_argument("--ec", choices=["L", "M", "Q", "H"], default="M", help="Error correction level")
    qr_parser.add_argument("--no-cut", action="store_true", help="Don't cut paper after QR")
    add_common_args(qr_parser)
    qr_parser.set_defaults(func=handle_qr)

    # Print subcommand
    print_parser = subparsers.add_parser("print", help="Print file from data/ or by path")
    print_parser.add_argument("file", nargs="?", help="File name (from data/) or path")
    print_parser.add_argument("--list", action="store_true", help="List files in data/")
    add_common_args(print_parser)
    print_parser.set_defaults(func=handle_print)

    # Receipt subcommand
    receipt_parser = subparsers.add_parser("receipt", help="Print inline receipt")
    receipt_parser.add_argument("--title", type=str, help="Receipt title")
    receipt_parser.add_argument("--lines", nargs="*", help="Lines in 'left:right' format")
    receipt_parser.add_argument("--qr", type=str, help="QR code data")
    receipt_parser.add_argument("--no-cut", action="store_true", help="Don't cut paper")
    add_common_args(receipt_parser)
    receipt_parser.set_defaults(func=handle_receipt)

    # Template subcommand
    template_parser = subparsers.add_parser("template", help="Print from template")
    template_parser.add_argument("name", nargs="?", help="Template name")
    template_parser.add_argument("--data", type=str, help="JSON data string")
    template_parser.add_argument("--no-cut", action="store_true", help="Don't cut paper")
    add_common_args(template_parser)
    template_parser.set_defaults(func=handle_template)

    # Printers subcommand
    printers_parser = subparsers.add_parser("printers", help="List available printers")
    printers_parser.set_defaults(func=handle_printers)

    # Menu subcommand (interactive)
    menu_parser = subparsers.add_parser("menu", help="Interactive menu interface")
    menu_parser.add_argument("--verbose", action="store_true", help="Verbose output")
    menu_parser.set_defaults(func=handle_menu)

    args = parser.parse_args()

    if not args.command:
        run_interactive_menu()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()
