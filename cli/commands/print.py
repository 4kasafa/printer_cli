import os

from cli.escpos import ESCPOSBuilder
from cli.formatter import format_line, center, divider, wrap_text
from cli.qr import build_qr_bytes


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "data")
DATA_DIR = os.path.normpath(DATA_DIR)


def get_data_dir():
    return DATA_DIR


def list_data_files():
    data_dir = get_data_dir()
    if not os.path.exists(data_dir):
        return []
    files = []
    for f in sorted(os.listdir(data_dir)):
        if f.endswith((".json", ".txt")):
            files.append({
                "name": os.path.splitext(f)[0],
                "filename": f,
                "type": "json" if f.endswith(".json") else "text",
                "path": os.path.join(data_dir, f),
            })
    return files


def resolve_file(name_or_path):
    if os.path.isabs(name_or_path) and os.path.exists(name_or_path):
        return name_or_path

    rel_path = os.path.join(get_data_dir(), name_or_path)
    for ext in [".json", ".txt", ""]:
        candidate = rel_path if ext == "" else rel_path + ext
        if os.path.exists(candidate):
            return candidate

    for ext in [".json", ".txt"]:
        candidate = os.path.join(get_data_dir(), name_or_path + ext)
        if os.path.exists(candidate):
            return candidate

    return None


def build_from_json(data, size="58"):
    builder = ESCPOSBuilder()
    builder.init()

    title = data.get("title", "")
    if title:
        builder.align("center")
        builder.text(center(title, size=size))

    lines = data.get("lines", [])
    for line in lines:
        if "divider" in line:
            builder.text(divider(line["divider"], size=size))
        elif "left" in line and "right" in line:
            builder.text(format_line(line["left"], line["right"], size=size))
        elif "center" in line:
            builder.align("center")
            builder.text(center(line["center"], size=size))
        elif "text" in line:
            builder.text(line["text"])

    qr = data.get("qr")
    if qr:
        builder.feed(1)
        builder.align("center")
        qr_data = build_qr_bytes(qr, paper_size=size, error_correction="M", mode="bitmap")
        builder.raw(qr_data)
        builder.feed(3)

    if data.get("cut", True):
        builder.cut()

    return builder.get_bytes()


def build_from_text(text, size="58"):
    builder = ESCPOSBuilder()
    builder.init()

    lines = text.split("\n")
    for line in lines:
        if line.strip() == "":
            builder.feed(1)
        elif line.startswith("===") or line.startswith("---"):
            builder.text(divider(line[0], size=size))
        else:
            wrapped = wrap_text(line, size=size)
            for w in wrapped:
                builder.text(w)

    builder.cut()
    return builder.get_bytes()
