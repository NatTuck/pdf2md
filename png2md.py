#!/usr/bin/env python3
"""
Convert PDF page image directly to markdown using visual LLM.
"""

import argparse
import sys
from pathlib import Path

from visual_llm import call_visual_llm, encode_image_to_base64


def construct_user_prompt() -> str:
    """Construct the user prompt for image-to-markdown conversion."""
    return """Convert this PDF page image into a clean, well-formatted markdown document.

Requirements:
1. Start with a level 2 heading (##) containing the chapter number, title, and page number. For example: "## 2. Backtracking (page 72)"
2. Do NOT repeat this heading anywhere else in the page
3. Use level 3 headings (###) or lower for all other section headings
4. Use correct markdown section headings
5. Use correct embedded LaTeX equations ($...$ for inline, $$...$$ for block)
6. Have clean, well-formed paragraphs
7. Include any image diagrams with appropriate markdown image syntax or figure references
8. Be a neat and clean markdown version of the page

Return your response in this exact format:
```
---MARKDOWN---
[markdown content here]
```"""


def extract_markdown_from_response(response: str) -> str:
    """Extract markdown content from LLM response."""
    import re
    
    match = re.search(r"---MARKDOWN---\s*(.*?)\s*```\s*$", response, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    code_blocks = response.split("```")
    if len(code_blocks) >= 3:
        return code_blocks[1].strip()
    
    return response.strip()


def png2md(image_path: str, endpoint: str) -> str:
    """Convert PNG image to markdown using visual LLM."""
    image_path = Path(image_path)
    
    if not image_path.exists():
        print(f"Error: Image file '{image_path}' not found.")
        sys.exit(1)
    
    image_base64 = encode_image_to_base64(str(image_path))
    user_prompt = construct_user_prompt()
    
    response = call_visual_llm(endpoint, user_prompt, image_base64)
    markdown = extract_markdown_from_response(response)
    
    return markdown


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF page image to markdown using visual LLM"
    )
    parser.add_argument("image", help="Path to the PNG image file")
    parser.add_argument(
        "--endpoint",
        help="LLM endpoint URL (default: http://vampire:8080)",
        default="http://vampire:8080",
    )
    
    args = parser.parse_args()
    markdown = png2md(args.image, args.endpoint)
    print(markdown)


if __name__ == "__main__":
    main()
