# Repository Guidelines

## Project Structure & Module Organization
`cli/` contains the application code. Use [`cli/__main__.py`](C:/Users/user/OneDrive/Desktop/printer_cli/cli/__main__.py) as the main CLI entry point, and keep printer, ESC/POS, formatting, QR, and template logic in the existing top-level modules. Command-specific flows live under `cli/commands/` (`qr.py`, `print.py`, `receipt.py`, `template.py`, `printers.py`, `menu.py`). `data/` stores sample `.json` and `.txt` inputs for manual testing. Root files include `run.py` for local startup, `config.json` for runtime settings, and `README.md` for user-facing documentation.

## Build, Test, and Development Commands
Install dependencies with `pip install pywin32 qrcode[pil]`. Start the interactive menu with `python run.py` or `python -m cli`. Use direct smoke-test commands during development:

- `python -m cli printers` lists installed Windows printers.
- `python -m cli print --list` shows printable sample files from `data/`.
- `python -m cli qr "https://example.com" --preview` validates QR generation without sending output.
- `python -m cli receipt --title "TEST" --lines "Item:10000" --preview` checks receipt formatting.

## Coding Style & Naming Conventions
Follow the existing Python style: 4-space indentation, `snake_case` for functions and variables, and short focused modules. Keep CLI handlers named `handle_*` or `run_*` to match the current command/menu split. Prefer standard library modules unless printer-specific behavior requires external packages. Preserve UTF-8 handling and Windows compatibility when editing terminal or printer code.

## Testing Guidelines
There is no automated test suite yet. Until one is added, validate changes with manual CLI smoke tests using `--preview` where possible to avoid accidental printing. When adding a new command or formatter path, include at least one sample input in `data/` or document a reproducible command in `README.md`.

## Commit & Pull Request Guidelines
The git history is minimal (`first commit`), so use short imperative commit subjects such as `Add receipt preview truncation` or `Fix default printer fallback`. Keep changes scoped to one concern per commit. Pull requests should describe the user-visible behavior change, list the commands used to verify it, and include terminal screenshots only when output formatting changes materially.

## Configuration & Safety Notes
This project is Windows-first and depends on installed ESC/POS printers via `pywin32`. Do not commit machine-specific printer names or local secrets in `config.json`. Prefer preview mode when testing anything that could trigger real print jobs.
