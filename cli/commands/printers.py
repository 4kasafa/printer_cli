from cli.printer import list_printers, get_default_printer


def show_printers():
    try:
        default = get_default_printer()
    except Exception:
        default = None

    printers = list_printers()
    return default, printers


def format_printers_list(default, printers):
    output = []
    if default:
        output.append(f"Default printer: {default}")
    output.append("")
    output.append("Available printers:")
    for p in printers:
        marker = " *" if p["name"] == default else ""
        status = " [OFFLINE]" if p.get("offline") else ""
        output.append(f"  - {p['name']}{marker}{status}")
    return "\n".join(output)
