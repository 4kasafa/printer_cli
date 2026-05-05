import json

from cli.escpos import ESCPOSBuilder
from cli.formatter import format_line, center, divider
from cli.qr import build_qr_bytes
from cli.templates import render_template


def build_from_template(template_name, data, size="58", cut_override=None):
    builder = ESCPOSBuilder()
    builder.init()

    template = render_template(template_name, data)

    qr_data = None
    qr_field = template.get("qr_field")
    if qr_field and qr_field in data:
        qr_data = data[qr_field]

    should_cut = cut_override if cut_override is not None else template.get("cut", False)

    for section in template.get("sections", []):
        stype = section.get("type")

        if stype == "center":
            builder.align("center")
            builder.text(center(section["text"], size=size))
        elif stype == "divider":
            builder.text(divider(size=size))
        elif stype == "line":
            builder.text(format_line(section["left"], section["right"], size=size))
        elif stype == "items":
            items = section.get("items", [])
            for item in items:
                if isinstance(item, dict):
                    name = item.get("name", "")
                    price = str(item.get("price", ""))
                    qty = str(item.get("qty", "1"))
                    builder.text(format_line(f"{name} x{qty}", price, size=size))
                else:
                    builder.text(str(item))

    if qr_data:
        builder.feed(1)
        builder.align("center")
        qr_bytes = build_qr_bytes(qr_data, paper_size=size, error_correction="M", mode="bitmap")
        builder.raw(qr_bytes)
        builder.feed(3)

    if should_cut:
        builder.cut()

    return builder.get_bytes()
