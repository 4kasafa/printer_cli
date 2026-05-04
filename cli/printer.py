import win32print


class PrinterError(Exception):
    pass


class PrinterOfflineError(PrinterError):
    pass


def list_printers():
    try:
        printers = win32print.EnumPrinters(
            win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS,
            None,
            2,
        )
        result = []
        for printer in printers:
            status = printer.get("Status", 0)
            is_offline = bool(status & win32print.PRINTER_STATUS_OFFLINE)
            result.append(
                {
                    "name": printer["pPrinterName"],
                    "server": printer.get("pServerName", ""),
                    "share": printer.get("pShareName", ""),
                    "attributes": printer.get("Attributes", 0),
                    "status": status,
                    "offline": is_offline,
                }
            )
        return result
    except Exception as e:
        raise PrinterError(f"Failed to list printers: {e}")


def get_default_printer():
    try:
        return win32print.GetDefaultPrinter()
    except Exception as e:
        raise PrinterError(f"No default printer configured: {e}")


def send_to_printer(data, printer_name=None, job_name="Printer CLI Job"):
    if printer_name is None:
        printer_name = get_default_printer()

    if isinstance(data, str):
        data = data.encode("utf-8")

    hprinter = None
    try:
        hprinter = win32print.OpenPrinter(printer_name)
        job = win32print.StartDocPrinter(hprinter, 1, (job_name, None, "RAW"))
        try:
            win32print.StartPagePrinter(hprinter)
            bytes_written = win32print.WritePrinter(hprinter, data)
            win32print.EndPagePrinter(hprinter)
            if bytes_written != len(data):
                raise PrinterError(f"Partial write: {bytes_written}/{len(data)} bytes")
        finally:
            win32print.EndDocPrinter(hprinter)
    except Exception as e:
        raise PrinterError(f"Printer error: {e}")
    finally:
        if hprinter:
            win32print.ClosePrinter(hprinter)

    return printer_name


def send_with_copies(data, printer_name=None, copies=1, job_name="Printer CLI Job"):
    sent = 0
    for i in range(copies):
        name = send_to_printer(data, printer_name=printer_name, job_name=f"{job_name} ({i+1}/{copies})")
        sent += 1
    return name, sent
