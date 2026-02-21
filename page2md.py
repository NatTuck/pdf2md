#!/usr/bin/env python3
"""Extract one PDF page as cleaned markdown using visual LLM."""

import argparse
import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str], description: str) -> str:
    """Run a command and return stdout, or exit on failure."""
    print(f"{description}...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {description} failed.")
        if result.stderr:
            print(result.stderr)
        sys.exit(1)
    return result.stdout


def extract_page_as_md(pdf_path: str, page_num: int, output_path: str, endpoint: str) -> None:
    """Extract a single PDF page as cleaned markdown."""
    pdf_path = Path(pdf_path)
    output_path = Path(output_path)
    
    if not pdf_path.exists():
        print(f"Error: PDF file '{pdf_path}' not found.")
        sys.exit(1)
    
    tmp_dir = Path("/home/nat/Code/pdf2md/tmp")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    
    raw_md = tmp_dir / f"page_{page_num}_raw.md"
    png = tmp_dir / f"page_{page_num}.png"
    
    run_command(
        ["python3", "page2rawmd.py", str(pdf_path), str(page_num), str(raw_md)],
        f"Extracting page {page_num} as raw markdown",
    )
    
    run_command(
        ["python3", "page2png.py", str(pdf_path), str(page_num), str(png)],
        f"Extracting page {page_num} as PNG",
    )
    
    result = subprocess.run(
        [
            "python3",
            "md_png2md.py",
            str(raw_md),
            str(png),
            "--endpoint",
            endpoint,
        ],
        capture_output=True,
        text=True,
    )
    
    if result.returncode != 0:
        print(f"Error: Failed to clean page {page_num}.")
        if result.stderr:
            print(result.stderr)
        sys.exit(1)
    
    cleaned_md = result.stdout.strip()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(cleaned_md, encoding="utf-8")
    print(f"Page {page_num} cleaned and saved to {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract one PDF page as cleaned markdown using visual LLM"
    )
    parser.add_argument("pdf", help="Path to the PDF file")
    parser.add_argument("pnum", type=int, help="Page number to extract (1-indexed)")
    parser.add_argument("output", help="Output markdown file path")
    parser.add_argument(
        "--endpoint",
        help="LLM endpoint URL (default: http://vampire:8080)",
        default="http://vampire:8080",
    )
    
    args = parser.parse_args()
    extract_page_as_md(args.pdf, args.pnum, args.output, args.endpoint)


if __name__ == "__main__":
    main()
