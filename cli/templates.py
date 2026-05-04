import json
import os

TEMPLATES = {
    "cash_close": {
        "title": "LAPORAN KASIR",
        "sections": [
            {"type": "center", "text": "{title}"},
            {"type": "divider"},
            {"type": "line", "left": "Kasir", "right": "{cashier}"},
            {"type": "line", "left": "Tanggal", "right": "{date}"},
            {"type": "line", "left": "Shift", "right": "{shift}"},
            {"type": "divider"},
            {"type": "line", "left": "Total Transaksi", "right": "{transaction_count}"},
            {"type": "line", "left": "Total Penjualan", "right": "{total_sales}"},
            {"type": "line", "left": "Total Tunai", "right": "{total_cash}"},
            {"type": "line", "left": "Total Non-Tunai", "right": "{total_non_cash}"},
            {"type": "divider"},
            {"type": "line", "left": "Uang di Laci", "right": "{cash_in_drawer}"},
            {"type": "line", "left": "Selisih", "right": "{difference}"},
            {"type": "divider"},
            {"type": "center", "text": "{footer}"},
        ],
        "qr_field": "qr_data",
        "cut": True,
    },
    "receipt": {
        "title": "STRUK PEMBAYARAN",
        "sections": [
            {"type": "center", "text": "{title}"},
            {"type": "center", "text": "{address}"},
            {"type": "divider"},
            {"type": "line", "left": "No. Invoice", "right": "{invoice}"},
            {"type": "line", "left": "Tanggal", "right": "{date}"},
            {"type": "line", "left": "Kasir", "right": "{cashier}"},
            {"type": "divider"},
            {"type": "items"},
            {"type": "divider"},
            {"type": "line", "left": "Total", "right": "{total}"},
            {"type": "line", "left": "Bayar", "right": "{payment}"},
            {"type": "line", "left": "Kembali", "right": "{change}"},
            {"type": "divider"},
            {"type": "center", "text": "{footer}"},
        ],
        "qr_field": "qr_data",
        "cut": True,
    },
    "simple": {
        "title": "",
        "sections": [
            {"type": "center", "text": "{title}"},
            {"type": "divider"},
        ],
        "qr_field": None,
        "cut": False,
    },
}


class TemplateError(Exception):
    pass


def get_templates_dir():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "templates")


def load_template(template_name):
    if template_name in TEMPLATES:
        return TEMPLATES[template_name].copy()

    filepath = os.path.join(get_templates_dir(), f"{template_name}.json")
    if os.path.exists(filepath):
        return load_from_file(filepath)

    raise TemplateError(f"Template '{template_name}' not found. Available: {', '.join(TEMPLATES.keys())}")


def load_from_file(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Template file not found: {filepath}")
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def load_json(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def load_json_string(json_string):
    return json.loads(json_string)


def load_text_file(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Text file not found: {filepath}")
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def render_template(template_name, data):
    template = load_template(template_name)
    rendered_sections = []

    for section in template.get("sections", []):
        rendered = section.copy()

        if "text" in rendered:
            try:
                rendered["text"] = rendered["text"].format(**data)
            except KeyError as e:
                raise TemplateError(f"Missing data key '{e.args[0]}' for template '{template_name}'")

        if "left" in rendered:
            try:
                rendered["left"] = rendered["left"].format(**data)
            except KeyError:
                pass

        if "right" in rendered:
            if isinstance(rendered["right"], str) and "{" in rendered["right"]:
                try:
                    rendered["right"] = rendered["right"].format(**data)
                except KeyError:
                    pass
            else:
                rendered["right"] = str(rendered["right"])

        if "items" in data and rendered.get("type") == "items":
            rendered["items"] = data.get("items", [])

        rendered_sections.append(rendered)

    template["sections"] = rendered_sections
    return template


def list_available_templates():
    names = list(TEMPLATES.keys())
    templates_dir = get_templates_dir()
    if os.path.exists(templates_dir):
        for f in os.listdir(templates_dir):
            if f.endswith(".json"):
                names.append(f[:-5])
    return names


def save_template(template_name, template_data, filepath=None):
    if filepath is None:
        os.makedirs(get_templates_dir(), exist_ok=True)
        filepath = os.path.join(get_templates_dir(), f"{template_name}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(template_data, f, indent=2, ensure_ascii=False)
    return filepath
