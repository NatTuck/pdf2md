#!/usr/bin/env python3
"""
Shared API client for visual LLM calls.
"""

import base64
import sys

try:
    import requests
except ImportError:
    print("Error: requests is required. Install with: pip install requests")
    sys.exit(1)


def encode_image_to_base64(image_path: str) -> str:
    """Encode an image file to base64 string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


# =============================================================================
# THIS IS THE ONLY FUNCTION THAT SHOULD BE USED FOR VISUAL LLM CALLS.
# THE CALLING FORMAT IS CORRECT AND MUST NOT BE CHANGED.
# IMPORTANT: Include <|image_pad|> marker in the text prompt!
# =============================================================================
def call_visual_llm(endpoint: str, user_prompt: str, image_base64: str) -> str:
    """
    Call the visual LLM API and return the response.
    
    CRITICAL: The text prompt MUST include <|image_pad|> marker where the image
    should be processed. Without this marker, the llama.cpp server will reject
    the request with "number of bitmaps does not match number of markers" error.
    
    This function automatically handles the marker:
    - If prompt has 0 <|image_pad|> markers: prepends "Respond to the following based on this image: <|image_pad|>\n\n"
    - If prompt has 1 <|image_pad|> marker: uses prompt as-is
    - If prompt has 2+ <|image_pad|> markers: raises ValueError
    
    Also validates that exactly one image is provided and it looks like base64.
    
    Args:
        endpoint: The API endpoint URL (e.g., "http://vampire:8080")
        user_prompt: The text prompt
        image_base64: Base64-encoded image data
    
    Returns:
        The LLM's response text
    """
    # Validate image_base64 looks reasonable (basic check)
    if not image_base64 or len(image_base64) < 100:
        raise ValueError("image_base64 appears invalid (too short or empty)")
    
    # Check for image marker in prompt
    marker = "<|image_pad|>"
    marker_count = user_prompt.count(marker)
    
    if marker_count == 0:
        # No marker - prepend with default prefix
        user_prompt = f"Respond to the following based on this image: {marker}\n\n{user_prompt}"
    elif marker_count >= 2:
        raise ValueError(f"Prompt contains {marker_count} <|image_pad|> markers. Only one image should be referenced.")
    
    # If exactly 1 marker, use prompt as-is
    
    payload = {
        "model": "default",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{image_base64}"},
                    },
                ],
            }
        ],
        "temperature": 0.3,
        "max_tokens": 8192,
    }

    try:
        response = requests.post(
            f"{endpoint}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=300,
        )
        response.raise_for_status()
        result = response.json()

        if "choices" in result and len(result["choices"]) > 0:
            if "message" in result["choices"][0]:
                return result["choices"][0]["message"]["content"]
            elif "text" in result["choices"][0]:
                return result["choices"][0]["text"]

        raise ValueError("Unexpected response format")

    except requests.exceptions.RequestException as e:
        print(f"Error calling LLM API: {e}")
        sys.exit(1)
