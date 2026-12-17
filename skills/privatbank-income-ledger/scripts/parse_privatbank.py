#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Converts PrivatBank statement PDFs into CSVs for the FOP income ledger.

Usage:
    python parse_privatbank.py <pdf or folder> [...] [--out OUTPUT_DIR]
"""

import argparse
import sys
from pathlib import Path

# The `parser` package sits next to `scripts/` in the packaged skill,
# and at the repository root when run from the source tree.
_HERE = Path(__file__).resolve().parent
for candidate in (_HERE.parent, _HERE.parents[2] if len(_HERE.parents) > 2 else _HERE):
    if (candidate / 'parser' / '__init__.py').exists():
        sys.path.insert(0, str(candidate))
        break

from parser.bank_detector import BankDetector  # noqa: E402
from parser.io.pdf_reader import PDFReader  # noqa: E402
from parser.manager import StatementParserManager  # noqa: E402
from parser.parsers import PrivatBankParser  # noqa: E402


def collect_pdfs(paths):
    """Expands folders into the PDFs they contain (case-insensitive, sorted)."""
    for raw in paths:
        path = Path(raw)
        if path.is_dir():
            yield from sorted(p for p in path.iterdir()
                              if p.is_file() and p.suffix.lower() == '.pdf')
        elif path.is_file():
            yield path
        else:
            print(f"❌ Not found: {path}")


def process(pdf_file: Path, output_dir: Path) -> bool:
    print(f"Processing: {pdf_file.name}")
    with PDFReader.open(str(pdf_file)) as pdf:
        detected = BankDetector.detect_from_pdf(pdf)
        if detected != 'privatbank':
            print(f"  ⚠️  This does not look like a PrivatBank statement (detected: {detected}); "
                  "parsing as PrivatBank anyway.")
        parser = PrivatBankParser()
        transactions = parser.parse(pdf)
        control_sum = parser.extract_control_sum(pdf)

    for warning in parser.warnings:
        print(f"  ⚠️  {warning}")

    if control_sum and transactions:
        StatementParserManager._report_control_sum(transactions, control_sum)
    elif transactions:
        print("  ⚠️  Control sum not found in the statement; totals were not verified.")

    manager = StatementParserManager.__new__(StatementParserManager)
    manager.output_dir = output_dir
    manager._write_csv(pdf_file, transactions)
    if transactions:
        print(f"  → {output_dir / (pdf_file.stem + '.csv')}")
    return bool(transactions)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass

    args = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    args.add_argument('paths', nargs='+', help='Statement PDFs or folders with them')
    args.add_argument('--out', help='Output folder (default: next to each PDF)')
    opts = args.parse_args()

    pdfs = list(collect_pdfs(opts.paths))
    if not pdfs:
        print("❌ No PDF files to process")
        return 1

    ok = True
    for pdf_file in pdfs:
        output_dir = Path(opts.out) if opts.out else pdf_file.parent
        output_dir.mkdir(parents=True, exist_ok=True)
        try:
            ok = process(pdf_file, output_dir) and ok
        except Exception as e:  # keep going with the other files
            print(f"  ❌ Error: {e}")
            ok = False
        print()
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
