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
    def generate_commands(data, size=4, error_correction="M"):
        data_bytes = data.encode("utf-8")
        data_len = len(data_bytes) + 3
        ec_code = NativeQR.ERROR_CORRECTION.get(error_correction, 49)

        return [
            {"cmd": "set_model", "bytes": b"\x1d(k\x04\x00\x31\x41\x02\x00"},
            {"cmd": "set_size", "bytes": b"\x1d(k\x03\x00\x31\x43" + bytes([size])},
            {"cmd": "set_ec", "bytes": b"\x1d(k\x03\x00\x31\x45" + bytes([ec_code])},
            {
                "cmd": "store_data",
                "bytes": b"\x1d(k"
                + bytes([data_len & 0xFF, (data_len >> 8) & 0xFF])
                + b"\x31\x50\x30"
                + data_bytes,
            },
            {"cmd": "print_qr", "bytes": b"\x1d(k\x03\x00\x31\x56\x00"},
        ]

    @staticmethod
    def auto_cell_size(paper_size="58"):
        sizes = {"58": 3, "80": 5}
        return sizes.get(str(paper_size), 4)
