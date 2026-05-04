from cli.escpos import ESCPOSBuilder
from cli.formatter import center
from cli.qr import NativeQR, build_qr_bytes


def build_qr(text, size="58", cell_size=None, error_correction="M", cut=True):
    builder = ESCPOSBuilder()
    builder.init()

    if cell_size is None:
        cell_size = NativeQR.auto_cell_size(size)

    builder.align("center")
    builder.feed(1)
    qr_bytes = build_qr_bytes(
        text,
        paper_size=size,
        cell_size=cell_size,
        error_correction=error_correction,
        mode="bitmap",
    )
    builder.raw(qr_bytes)
    builder.feed(1)

    if cut:
        builder.cut()

    return builder.get_bytes()
