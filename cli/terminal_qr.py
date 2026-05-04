import sys
import io


def render_qr(text, size=4, error_correction="M"):
    try:
        import qrcode
    except ImportError:
        return None

    ec_map = {
        "L": qrcode.constants.ERROR_CORRECT_L,
        "M": qrcode.constants.ERROR_CORRECT_M,
        "Q": qrcode.constants.ERROR_CORRECT_Q,
        "H": qrcode.constants.ERROR_CORRECT_H,
    }

    qr = qrcode.QRCode(
        version=None,
        error_correction=ec_map.get(error_correction, qrcode.constants.ERROR_CORRECT_M),
        box_size=size,
        border=2,
    )
    qr.add_data(text)
    qr.make(fit=True)
    matrix = qr.get_matrix()

    return matrix


def matrix_to_terminal(matrix, max_width=40):
    if not matrix:
        return ""

    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0

    scale = max(1, max_width // cols)
    total_w = cols * scale

    block = "\u2588"
    upper = "\u2580"
    lower = "\u2584"
    empty = " "

    lines = []
    pad_left = "  "

    header = pad_left + upper * total_w
    lines.append(header)

    for i in range(0, rows, 2):
        line = pad_left
        top_row = matrix[i] if i < rows else [0] * cols
        bottom_row = matrix[i + 1] if i + 1 < rows else [0] * cols

        for j in range(cols):
            top = top_row[j]
            bottom = bottom_row[j] if i + 1 < rows else 0

            if top and bottom:
                segment = block * scale
            elif top and not bottom:
                segment = upper * scale
            elif not top and bottom:
                segment = lower * scale
            else:
                segment = empty * scale

            line += segment

        lines.append(line)

    footer = pad_left + lower * total_w
    lines.append(footer)

    return "\n".join(lines)


def render_to_terminal(text, max_width=40, error_correction="M"):
    matrix = render_qr(text, error_correction=error_correction)
    if matrix is None:
        return "  [qrcode library not installed]\n  Run: pip install qrcode[pil]"
    return matrix_to_terminal(matrix, max_width=max_width)
