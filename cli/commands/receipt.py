from cli.escpos import ESCPOSBuilder
from cli.formatter import format_line, center, divider
from cli.qr import build_qr_bytes


def build_receipt(title=None, lines=None, qr=None, size="58", cut=True):
    builder = ESCPOSBuilder()
    builder.init()

    if title:
        builder.align("center")
        builder.text(center(title, size=size))

    if lines:
        for line in lines:
            if ":" in line:
                left, right = line.split(":", 1)
                builder.text(format_line(left.strip(), right.strip(), size=size))
            else:
                builder.text(line)

    if qr:
        builder.feed(1)
        builder.align("center")
        qr_bytes = build_qr_bytes(qr, paper_size=size, error_correction="M", mode="bitmap")
        builder.raw(qr_bytes)
        builder.feed(1)

    if cut:
        builder.cut()

    return builder.get_bytes()
