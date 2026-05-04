class ESCPOSBuilder:
    def __init__(self):
        self._buffer = bytearray()

    def init(self):
        self._buffer.extend(b"\x1b@")
        return self

    def align(self, mode):
        modes = {"left": 0, "center": 1, "right": 2}
        m = modes.get(mode, 0) if isinstance(mode, str) else mode
        self._buffer.extend(b"\x1b\x61")
        self._buffer.append(m)
        return self

    def text(self, line, bold=False, underline=False, double_width=False, double_height=False, font_b=False):
        encoded = line.encode("cp437", errors="replace")
        style = self._build_style(bold=bold, underline=underline, double_width=double_width, double_height=double_height, font_b=font_b)
        if style:
            self._buffer.extend(style)
        self._buffer.extend(encoded)
        self._buffer.extend(b"\n")
        if style:
            self._buffer.extend(b"\x1b\x21\x00")
        return self

    def raw_text(self, data, bold=False, underline=False, double_width=False, double_height=False, font_b=False):
        if isinstance(data, bytes):
            self._buffer.extend(data)
        else:
            encoded = data.encode("cp437", errors="replace")
            style = self._build_style(bold=bold, underline=underline, double_width=double_width, double_height=double_height, font_b=font_b)
            if style:
                self._buffer.extend(style)
            self._buffer.extend(encoded)
            if style:
                self._buffer.extend(b"\x1b\x21\x00")
        return self

    def _build_style(self, bold=False, underline=False, double_width=False, double_height=False, font_b=False):
        mode = 0
        if bold:
            mode |= 0x08
        if underline:
            mode |= 0x80
        if double_width:
            mode |= 0x10
        if double_height:
            mode |= 0x20
        if font_b:
            self._buffer.extend(b"\x1b\x4d\x01")
        else:
            self._buffer.extend(b"\x1b\x4d\x00")
        if mode > 0:
            return b"\x1b\x21" + bytes([mode])
        return b""

    def bold(self, enable=True):
        self._buffer.extend(b"\x1b\x45" + (b"\x01" if enable else b"\x00"))
        return self

    def underline(self, enable=True):
        self._buffer.extend(b"\x1b\x2d" + (b"\x01" if enable else b"\x00"))
        return self

    def double_width(self, enable=True):
        self._buffer.extend(b"\x1d\x21" + (b"\x10" if enable else b"\x00"))
        return self

    def double_height(self, enable=True):
        self._buffer.extend(b"\x1d\x21" + (b"\x20" if enable else b"\x00"))
        return self

    def font(self, font="A"):
        self._buffer.extend(b"\x1b\x4d" + (b"\x01" if font.upper() == "B" else b"\x00"))
        return self

    def feed(self, n=1):
        for _ in range(n):
            self._buffer.extend(b"\n")
        return self

    def feed_bytes(self, n=1):
        self._buffer.extend(b"\x1b\x64")
        self._buffer.append(min(n, 255))
        return self

    def bitmap(self, image_bytes, width, height, bytes_per_row):
        self._buffer.extend(b"\x1dv0")
        self._buffer.append((height + 7) // 8)
        self._buffer.append(width & 0xFF)
        self._buffer.append((width >> 8) & 0xFF)
        self._buffer.append((height + 7) // 8)
        self._buffer.extend(image_bytes)
        return self

    def qr_native(self, data, size=4, error_correction=0):
        from cli.qr import NativeQR
        qr_bytes = NativeQR.generate(data, size=size, error_correction=["L", "M", "Q", "H"][error_correction])
        self._buffer.extend(qr_bytes)
        return self

    def raw(self, data):
        if isinstance(data, bytes):
            self._buffer.extend(data)
        else:
            self._buffer.extend(data.encode("cp437", errors="replace"))
        return self

    def cash_drawer(self, pin=2, on_time=120, off_time=240):
        self._buffer.extend(b"\x1b\x70")
        self._buffer.append(0 if pin == 2 else 1)
        self._buffer.append(on_time & 0xFF)
        self._buffer.append(off_time & 0xFF)
        return self

    def cut(self, partial=False):
        if partial:
            self._buffer.extend(b"\x1d\x56\x01")
        else:
            self._buffer.extend(b"\x1d\x56\x00")
        return self

    def get_bytes(self):
        return bytes(self._buffer)

    def reset(self):
        self._buffer = bytearray()
        return self
