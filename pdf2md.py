#!/usr/bin/env python3
"""Convert PDF to Markdown using visual LLM proofreading."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str], description: str) -> None:
    """Run a command and exit on failure."""
    print(f"{description}...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {description} failed.")
        if result.stderr:
            print(result.stderr)
        sys.exit(1)


def get_page_count(pdf_path: str) -> int:
    """Get the number of pages in a PDF."""
    import fitz
    
    doc = fitz.open(pdf_path)
    page_count = len(doc)
    doc.close()
    return page_count


def pdf2md(pdf_path: str, output_path: str, endpoint: str, tmp_dir: str) -> None:
    """Convert PDF to Markdown using visual LLM proofreading."""
    pdf_path = Path(pdf_path)
    output_path = Path(output_path)
    tmp_dir = Path(tmp_dir)
    
    if not pdf_path.exists():
        print(f"Error: PDF file '{pdf_path}' not found.")
        sys.exit(1)
    
    tmp_dir.mkdir(parents=True, exist_ok=True)
    
    page_count = get_page_count(str(pdf_path))
    print(f"Processing {page_count} pages...")
    
    markdown_pages = []
    
    for page_num in range(1, page_count + 1):
        print(f"\n--- Processing page {page_num} / {page_count} ---")
        
        page_proofread = tmp_dir / f"page_{page_num}-proofread.md"
        
        result = subprocess.run(
            [
                "python3",
                "page2md.py",
                str(pdf_path),
                str(page_num),
                str(page_proofread),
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
        
        proofread_content = result.stdout.strip()
        markdown_pages.append(proofread_content)
        
        print(f"Page {page_num} complete")
    
    has_images = len(list(tmp_dir.glob("page_*.png"))) > 0
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if has_images:
        output_dir = output_path if output_path.suffix == ".md" else output_path
        output_dir = Path(output_dir)
        
        if output_dir.suffix == ".md":
            output_dir = output_dir.with_suffix("")
        
        output_dir.mkdir(parents=True, exist_ok=True)
        images_dir = output_dir / "images"
        images_dir.mkdir(exist_ok=True)
        
        final_markdown = "\n\n".join(markdown_pages)
        markdown_file = output_dir / f"{output_dir.name}.md"
        markdown_file.write_text(final_markdown, encoding="utf-8")
        
        for img_file in tmp_dir.glob("page_*.png"):
            shutil.copy(img_file, images_dir / img_file.name)
        
        print(f"\n✅ Conversion complete!")
        print(f"📁 Output directory: {output_dir}")
        print(f"📄 Markdown file: {markdown_file}")
        print(f"🖼️  Images saved to: {images_dir}")
    else:
        final_markdown = "\n\n".join(markdown_pages)
        output_file = output_path.with_suffix(".md") if output_path.suffix == "" else output_path
        output_file.write_text(final_markdown, encoding="utf-8")
        
        print(f"\n✅ Conversion complete!")
        print(f"📄 Output file: {output_file}")
    
    shutil.rmtree(tmp_dir)
    print(f"📁 Temporary files cleaned up")


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF to Markdown using visual LLM proofreading"
    )
    parser.add_argument("pdf", help="Path to the PDF file")
    parser.add_argument("output", help="Output markdown file path or directory")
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
    
    pdf2md(args.pdf, args.output, args.endpoint, args.tmp_dir)


if __name__ == "__main__":
    main()
