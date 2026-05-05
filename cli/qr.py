class QRDataTooLongError(Exception):
    pass


class NativeQR:
    MAX_DATA_LENGTH = 2000

    MODEL_2 = b"\x02"

    ERROR_CORRECTION = {
        "L": 48,
        "M": 49,
        "Q": 50,
        "H": 51,
    }

    @staticmethod
    def generate(data, size=4, error_correction="M"):
        if len(data) > NativeQR.MAX_DATA_LENGTH:
            raise QRDataTooLongError(
                f"QR data too long ({len(data)} chars). Max: {NativeQR.MAX_DATA_LENGTH}"
            )

        commands = bytearray()
        data_bytes = data.encode("utf-8")
        data_len = len(data_bytes) + 3

        ec_code = NativeQR.ERROR_CORRECTION.get(error_correction, 49)

        commands.extend(b"\x1d(k")
        commands.extend(b"\x04\x00\x31\x41")
        commands.extend(NativeQR.MODEL_2)
        commands.append(0x00)

        commands.extend(b"\x1d(k")
        commands.append(0x03)
        commands.append(0x00)
        commands.extend(b"\x31\x43")
        commands.append(size)

        commands.extend(b"\x1d(k")
        commands.append(0x03)
        commands.append(0x00)
        commands.extend(b"\x31\x45")
        commands.append(ec_code)

        commands.extend(b"\x1d(k")
        commands.append(data_len & 0xFF)
        commands.append((data_len >> 8) & 0xFF)
        commands.extend(b"\x31\x50\x30")
        commands.extend(data_bytes)

        commands.extend(b"\x1d(k")
        commands.extend(b"\x03\x00\x31\x56\x00")

        return bytes(commands)

    @staticmethod
    def auto_cell_size(paper_size="58"):
        sizes = {"58": 4, "80": 6}
        return sizes.get(str(paper_size), 4)


class BitmapQR:
    PAPER_WIDTHS = {
        "58": 384,
        "80": 512,
    }

    ERROR_CORRECTION = {
        "L": "ERROR_CORRECT_L",
        "M": "ERROR_CORRECT_M",
        "Q": "ERROR_CORRECT_Q",
        "H": "ERROR_CORRECT_H",
    }

    @staticmethod
    def _get_matrix(data, error_correction="M"):
        try:
            import qrcode
        except ImportError as exc:
            raise RuntimeError("qrcode library not installed. Run: pip install qrcode[pil]") from exc

        ec_name = BitmapQR.ERROR_CORRECTION.get(error_correction, "ERROR_CORRECT_M")
        ec_level = getattr(qrcode.constants, ec_name)

        qr = qrcode.QRCode(
            version=None,
            error_correction=ec_level,
            box_size=1,
            border=2,
        )
        qr.add_data(data)
        qr.make(fit=True)
        return qr.get_matrix()

    @staticmethod
    def _scale_matrix(matrix, module_size):
        scaled = []
        for row in matrix:
            expanded_row = []
            for cell in row:
                expanded_row.extend([cell] * module_size)
            for _ in range(module_size):
                scaled.append(expanded_row[:])
        return scaled

    @staticmethod
    def _pad_matrix(matrix, paper_size="58", module_size=1):
        if not matrix:
            return []

        max_width = BitmapQR.PAPER_WIDTHS.get(str(paper_size), 384)
        row_width = len(matrix[0])
        if row_width > max_width:
            raise QRDataTooLongError(
                f"QR bitmap too wide for {paper_size}mm paper ({row_width}px > {max_width}px)"
            )

        side_padding = max((max_width - row_width) // 2, 0)
        if side_padding == 0:
            return matrix

        blank = [False] * side_padding
        return [blank + row + blank for row in matrix]

    @staticmethod
    def _pack_bits(matrix):
        if not matrix:
            return b"", 0, 0

        width = len(matrix[0])
        height = len(matrix)
        width_bytes = (width + 7) // 8
        raster = bytearray()

        for row in matrix:
            padded = row + [False] * (width_bytes * 8 - width)
            for byte_index in range(width_bytes):
                value = 0
                for bit_index in range(8):
                    if padded[byte_index * 8 + bit_index]:
                        value |= 0x80 >> bit_index
                raster.append(value)

        return bytes(raster), width_bytes, height

    @staticmethod
    def generate(data, paper_size="58", module_size=None, error_correction="M"):
        matrix = BitmapQR._get_matrix(data, error_correction=error_correction)
        if module_size is None:
            module_size = NativeQR.auto_cell_size(paper_size)
        module_size = max(1, int(module_size))

        scaled = BitmapQR._scale_matrix(matrix, module_size)
        padded = BitmapQR._pad_matrix(scaled, paper_size=paper_size, module_size=module_size)
        raster, width_bytes, height = BitmapQR._pack_bits(padded)

        commands = bytearray()
        commands.extend(b"\x1d\x76\x30\x00")
        commands.append(width_bytes & 0xFF)
        commands.append((width_bytes >> 8) & 0xFF)
        commands.append(height & 0xFF)
        commands.append((height >> 8) & 0xFF)
        commands.extend(raster)
        return bytes(commands)


def build_qr_bytes(text, paper_size="58", cell_size=None, error_correction="M", mode="bitmap"):
    mode = (mode or "bitmap").lower()

    if mode == "native":
        if cell_size is None:
            cell_size = NativeQR.auto_cell_size(paper_size)
        return NativeQR.generate(text, size=cell_size, error_correction=error_correction)

    if mode == "bitmap":
        return BitmapQR.generate(
            text,
            paper_size=paper_size,
            module_size=cell_size,
            error_correction=error_correction,
        )

    raise ValueError(f"Unsupported QR mode: {mode}")
