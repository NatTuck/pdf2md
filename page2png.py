#!/usr/bin/env python3
"""Extract one PDF page as PNG image."""

import argparse
import sys
from pathlib import Path

try:
    import fitz
except ImportError:
    print("Error: PyMuPDF (fitz) is required. Install with: pip install PyMuPDF")
    sys.exit(1)


def extract_page_as_png(pdf_path: str, page_num: int, output_path: str) -> None:
    """Extract a single PDF page as a PNG image at 150 DPI."""
    pdf_path = Path(pdf_path)
    output_path = Path(output_path)
    
    if not pdf_path.exists():
        print(f"Error: PDF file '{pdf_path}' not found.")
        sys.exit(1)
    
    doc = fitz.open(pdf_path)
    
    if page_num < 1 or page_num > len(doc):
        print(f"Error: Page number {page_num} is out of range (1-{len(doc)}).")
        sys.exit(1)
    
    page = doc.load_page(page_num - 1)
    mat = fitz.Matrix(150 / 72, 150 / 72)
    pix = page.get_pixmap(matrix=mat)
    pix.save(str(output_path))
    doc.close()
    
    print(f"Extracted page {page_num} to {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract one PDF page as a PNG image"
    )
    parser.add_argument("pdf", help="Path to the PDF file")
    parser.add_argument("pnum", type=int, help="Page number to extract (1-indexed)")
    parser.add_argument("output", help="Output PNG file path")
    
    args = parser.parse_args()
    extract_page_as_png(args.pdf, args.pnum, args.output)


if __name__ == "__main__":
    main()
