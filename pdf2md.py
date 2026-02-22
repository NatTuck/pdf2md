#!/usr/bin/env python3
"""Convert PDF to Markdown using visual LLM."""

import argparse
import subprocess
import sys
from pathlib import Path


def get_page_count(pdf_path: str) -> int:
    """Get the number of pages in a PDF."""
    import fitz
    
    doc = fitz.open(pdf_path)
    page_count = len(doc)
    doc.close()
    return page_count


def pdf2md(pdf_path: str, output_dir: str, endpoint: str, tmp_dir: str) -> None:
    """Convert PDF to Markdown using visual LLM."""
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    tmp_dir = Path(tmp_dir)
    
    if not pdf_path.exists():
        print(f"Error: PDF file '{pdf_path}' not found.")
        sys.exit(1)
    
    tmp_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    page_count = get_page_count(str(pdf_path))
    print(f"Processing {page_count} pages...")
    
    for page_num in range(1, page_count + 1):
        print(f"\n--- Processing page {page_num} / {page_count} ---")
        
        page_md = tmp_dir / f"page_{page_num}.md"
        page_png = tmp_dir / f"page_{page_num}.png"
        
        result = subprocess.run(
            [
                "python3",
                "page2md.py",
                str(pdf_path),
                str(page_num),
                str(page_md),
                "--endpoint",
                endpoint,
            ],
            capture_output=True,
            text=True,
        )
        
        if result.returncode != 0:
            print(f"Error: Failed to process page {page_num}.")
            print(result.stderr)
            sys.exit(1)
        
        page_content = result.stdout.strip()
        (output_dir / f"page_{page_num:03d}.md").write_text(page_content, encoding="utf-8")
        
        if page_png.exists():
            page_png.unlink()
        
        print(f"Page {page_num} complete")
    
    print(f"\n✅ Conversion complete!")
    print(f"📁 Output directory: {output_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF to Markdown using visual LLM"
    )
    parser.add_argument("pdf", help="Path to the PDF file")
    parser.add_argument("output_dir", help="Output directory")
    parser.add_argument(
        "--endpoint",
        help="LLM endpoint URL (default: http://vampire:8080)",
        default="http://vampire:8080",
    )
    parser.add_argument(
        "--tmp-dir",
        help="Temporary directory (default: ./tmp)",
        default="./tmp",
    )
    
    args = parser.parse_args()
    
    pdf2md(args.pdf, args.output_dir, args.endpoint, args.tmp_dir)


if __name__ == "__main__":
    main()
