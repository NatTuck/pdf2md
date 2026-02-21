#!/usr/bin/env python3
"""
Proofread one PDF page using visual LLM.

IMPORTANT: This script uses visual_llm.call_visual_llm() which uses the correct
API calling format. The format (content array with text + image_url) has been
validated to work correctly and MUST NOT be changed.
"""

import argparse
import re
import sys
from pathlib import Path

# USE call_visual_llm - it uses the CORRECT API format (content array).
# DO NOT use any other function or format - they have been proven to fail.
from visual_llm import call_visual_llm, encode_image_to_base64


def construct_user_prompt(markdown_text: str) -> str:
    """Construct the user prompt with markdown text and image."""
    return f"""Convert the raw markdown (extracted from a PDF) and the page image into a clean, well-formatted markdown document.

The output should:
- Use correct markdown section headings (##, ###, etc.)
- Use correct embedded LaTeX equations ($...$ for inline, $$...$$ for block)
- Have clean, well-formed paragraphs
- Reference any image diagrams in the right places
- Be a neat and clean markdown version of the page

Return your response in this exact format:
```
---MARKDOWN---
[cleaned markdown content here]
---CORRECTIONS---
[list of corrections made, one per line]
```

Raw markdown from PDF extraction:
{markdown_text}"""


def extract_markdown_from_response(response: str) -> str:
    """Extract markdown content from LLM response using the defined format."""
    # Try to find content between ---MARKDOWN--- and ---CORRECTIONS---
    match = re.search(r"---MARKDOWN---\s*(.*?)\s*---CORRECTIONS---", response, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    # Fallback: try code blocks
    markdown_blocks = re.findall(r"```markdown\s*(.*?)\s*```", response, re.DOTALL)
    if markdown_blocks:
        return markdown_blocks[0].strip()
    
    # Fallback: try code blocks without language specifier
    code_blocks = re.findall(r"```\s*(.*?)\s*```", response, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()
    
    # Fallback: look for lines starting with headers
    lines = response.split("\n")
    filtered_lines = []
    in_markdown = False
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#") or stripped.startswith("##") or stripped.startswith("###"):
            in_markdown = True
        if in_markdown:
            filtered_lines.append(line)
    
    if filtered_lines:
        return "\n".join(filtered_lines).strip()
    
    # If no headers found but response has content, return it
    if response.strip():
        return response.strip()
    
    return ""


def proofread_page(markdown_path: str, image_path: str, endpoint: str) -> str:
    """Proofread one page using visual LLM."""
    markdown_path = Path(markdown_path)
    image_path = Path(image_path)
    
    if not markdown_path.exists():
        print(f"Error: Markdown file '{markdown_path}' not found.")
        sys.exit(1)
    
    if not image_path.exists():
        print(f"Error: Image file '{image_path}' not found.")
        sys.exit(1)
    
    markdown_text = markdown_path.read_text(encoding="utf-8")
    image_base64 = encode_image_to_base64(str(image_path))
    
    user_prompt = construct_user_prompt(markdown_text)
    # USE call_visual_llm - it uses the CORRECT API format (content array).
    # DO NOT use any other function or format.
    response = call_visual_llm(endpoint, user_prompt, image_base64)
    
    corrected_markdown = extract_markdown_from_response(response)
    
    if not corrected_markdown:
        print("Warning: No markdown content extracted from LLM response.", file=sys.stderr)
        print("Returning original markdown.", file=sys.stderr)
        return markdown_text
    
    return corrected_markdown


def main():
    parser = argparse.ArgumentParser(
        description="Proofread one PDF page using visual LLM"
    )
    parser.add_argument("markdown", help="Path to the markdown file")
    parser.add_argument("image", help="Path to the PNG image file")
    parser.add_argument(
        "--endpoint",
        help="LLM endpoint URL (default: http://vampire:8080)",
        default="http://vampire:8080",
    )
    
    args = parser.parse_args()
    corrected = proofread_page(args.markdown, args.image, args.endpoint)
    print(corrected)


if __name__ == "__main__":
    main()
