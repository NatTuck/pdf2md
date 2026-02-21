#!/usr/bin/env python3
"""
Describe a PDF page image using visual LLM.

IMPORTANT: This script uses visual_llm.call_visual_llm() which uses the correct
API calling format. The format (content array with text + image_url) has been
validated to work correctly and MUST NOT be changed.
"""

import argparse
import sys
from pathlib import Path

# USE call_visual_llm - it uses the CORRECT API format (content array).
# DO NOT use any other function or format - they have been proven to fail.
from visual_llm import call_visual_llm, encode_image_to_base64


def construct_user_prompt() -> str:
    """Construct the user prompt for image description."""
    return """Describe the contents of this PDF page in detail. Include information about:
- The overall structure and layout
- All text content and its formatting
- Any diagrams, charts, or images
- Mathematical formulas or equations
- Tables or other structured data

Be thorough and precise in your description.
"""


def describe_page(image_path: str, endpoint: str) -> str:
    """Describe a PDF page image using visual LLM."""
    image_path = Path(image_path)
    
    if not image_path.exists():
        print(f"Error: Image file '{image_path}' not found.")
        sys.exit(1)
    
    image_base64 = encode_image_to_base64(str(image_path))
    user_prompt = construct_user_prompt()
    response = call_visual_llm(endpoint, user_prompt, image_base64)
    
    return response.strip()


def main():
    parser = argparse.ArgumentParser(
        description="Describe a PDF page image using visual LLM"
    )
    parser.add_argument("image", help="Path to the PNG image file")
    parser.add_argument(
        "--endpoint",
        help="LLM endpoint URL (default: http://vampire:8080)",
        default="http://vampire:8080",
    )
    
    args = parser.parse_args()
    description = describe_page(args.image, args.endpoint)
    print(description)


if __name__ == "__main__":
    main()
