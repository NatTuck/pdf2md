#!/usr/bin/env python3
"""Extract one PDF page as markdown."""

import argparse
import re
import sys
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    print("Error: pdfplumber is required. Install with: pip install pdfplumber")
    sys.exit(1)


def clean_text(text: str) -> str:
    """Remove illegal characters from text for safe LLM input.
    
    Removes:
    - Non-UTF8 bytes (replacement character �)
    - Control characters except tab, newline, carriage return
    """
    # Remove null bytes and other control characters
    # Keep: tab (9), newline (10), carriage return (13), and printable chars (32-126)
    # Also keep extended UTF-8 characters (anything else that's valid Unicode)
    cleaned = []
    for char in text:
        code = ord(char)
        if code >= 32 or char in '\t\n\r':
            cleaned.append(char)
        # Skip control characters (0-8, 11-12, 14-31)
    return ''.join(cleaned)


def extract_page_as_markdown(pdf_path: str, page_num: int, output_path: str) -> None:
    """Extract a single PDF page as markdown with LaTeX math preservation."""
    pdf_path = Path(pdf_path)
    output_path = Path(output_path)
    
    if not pdf_path.exists():
        print(f"Error: PDF file '{pdf_path}' not found.")
        sys.exit(1)
    
    with pdfplumber.open(pdf_path) as pdf:
        if page_num < 1 or page_num > len(pdf.pages):
            print(f"Error: Page number {page_num} is out of range (1-{len(pdf.pages)}).")
            sys.exit(1)
        
        page = pdf.pages[page_num - 1]
        text = page.extract_text(x_tolerance=1, y_tolerance=1)
    
    # Clean text to remove illegal characters for LLM input
    if text:
        text = clean_text(text)
    
    markdown_lines = []
    markdown_lines.append(f"## Page {page_num}\n")
    
    if text:
        lines = text.split("\n")
        for line in lines:
            line = line.strip()
            if not line:
                markdown_lines.append("")
                continue
            
            line = preserve_latex_math(line)
            
            if line.isupper() and len(line) < 50:
                markdown_lines.append(f"### {line}")
            elif line.endswith(":"):
                if len(line) < 100:
                    markdown_lines.append(f"#### {line}")
                else:
                    markdown_lines.append(f"**{line}**")
            elif re.match(r"^\d+\.", line):
                markdown_lines.append(f"1. {line}")
            elif re.match(r"^[A-Za-z]\)", line):
                markdown_lines.append(f"- {line}")
            else:
                markdown_lines.append(line)
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(markdown_lines), encoding="utf-8")
    print(f"Extracted page {page_num} to {output_path}")


def preserve_latex_math(text: str) -> str:
    """Identify and preserve LaTeX mathematical expressions."""
    patterns = [
        (r"\\\((.+?)\\\)", r"$\1$"),
        (r"\\\[(.+?)\\\]", r"$$\n\1\n$$"),
        (r"\$\$(.+?)\$\$", r"$$\n\1\n$$"),
        (r"\$(.+?)\$", r"$\1$"),
    ]
    
    preserved_text = text
    for pattern, replacement in patterns:
        preserved_text = re.sub(pattern, replacement, preserved_text, flags=re.DOTALL)
    
    return preserved_text


def main():
    parser = argparse.ArgumentParser(
        description="Extract one PDF page as markdown"
    )
    parser.add_argument("pdf", help="Path to the PDF file")
    parser.add_argument("pnum", type=int, help="Page number to extract (1-indexed)")
    parser.add_argument("output", help="Output markdown file path")
    
    args = parser.parse_args()
    extract_page_as_markdown(args.pdf, args.pnum, args.output)


if __name__ == "__main__":
    main()
