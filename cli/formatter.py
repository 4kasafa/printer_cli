CHAR_WIDTHS = {
    "preview": {"58": 32, "80": 48},
    "print": {"58": 30, "80": 40},
}


def get_char_width(size="58", mode="print"):
    return int(CHAR_WIDTHS.get(mode, CHAR_WIDTHS["print"]).get(str(size), 30))


def format_line(left, right, size="58", mode="print"):
    width = get_char_width(size, mode)
    combined = f"{left}{right}"
    if len(combined) >= width:
        return left + "\n" + right
    spacing = width - len(left) - len(right)
    return left + " " * spacing + right


def center(text, size="58", mode="print"):
    width = get_char_width(size, mode)
    if len(text) >= width:
        return text
    padding = (width - len(text)) // 2
    return " " * padding + text


def divider(char="-", size="58", mode="print"):
    width = get_char_width(size, mode)
    return char * width


def format_amount(label, amount, size="58", mode="print"):
    width = get_char_width(size, mode)
    formatted = f"{label}: {amount}"
    if len(formatted) > width:
        return f"{label}:\n{amount}"
    spacing = width - len(label) - 1 - len(str(amount))
    return f"{label}{' ' * spacing}{amount}"


def wrap_text(text, size="58", mode="print"):
    width = get_char_width(size, mode)
    words = text.split()
    lines = []
    current = ""
    for word in words:
        if len(current) + len(word) + (1 if current else 0) <= width:
            current = current + " " + word if current else word
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines
