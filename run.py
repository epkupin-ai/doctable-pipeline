#!/usr/bin/env python3
"""PDF Table Data Extraction Pipeline — entry point.

Usage:
  python run.py catalog.pdf
  python run.py catalog.pdf --vision
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pipeline import extract_pdf
from logger import setup_logger


def main():
    """Main entry point."""
    args = sys.argv[1:]
    use_vision = "--vision" in args
    output_path = None
    section_pattern = None
    pdf_files = []

    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--vision":
            use_vision = True
        elif arg in ("-o", "--output"):
            if i + 1 < len(args):
                output_path = args[i + 1]
                i += 1
        elif arg == "--section-pattern":
            if i + 1 < len(args):
                section_pattern = args[i + 1]
                i += 1
        elif not arg.startswith("-"):
            pdf_files.append(arg)
        i += 1

    if not pdf_files:
        print("Usage: python run.py catalog.pdf [--vision] [-o output.csv]")
        print()
        print("Examples:")
        print("  python run.py input.pdf")
        print("  python run.py input.pdf --vision")
        sys.exit(1)

    pdf_path = pdf_files[0]
    if not os.path.exists(pdf_path):
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)

    logger = setup_logger()
    patterns = [section_pattern] if section_pattern else None
    try:
        result = extract_pdf(pdf_path, use_vision=use_vision, output_path=output_path, patterns=patterns, logger=logger)
        print()
        clean = result.get('clean_parts', result['total_parts'])
        review = result.get('review_parts', 0)
        print(f"[OK] Complete: {clean} clean + {review} review = {result['total_parts']} total")
        print(f"  Clean: {result['output_file']}")
        if review > 0:
            print(f"  Review: {result['output_file'].replace('_clean.csv', '_review.csv')}")
        if result.get('report_file'):
            print(f"  Report: {result['report_file']}")
        if result.get('failed_pages'):
            print(f"[WARN] {len(result['failed_pages'])} pages failed (see logs)")
    except Exception as e:
        logger.error(f"Extraction failed: {e}", exc_info=True)
        print(f"[ERROR] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
