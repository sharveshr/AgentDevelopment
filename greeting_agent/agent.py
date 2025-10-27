import os
import sys

"""
Greeting Agent using Google Gemini (Generative AI).

- If GEMINI_API_KEY or GOOGLE_API_KEY is set and the
  `google.generativeai` package is installed, the agent will ask
  for a name and use Gemini to produce a friendly greeting.
- Otherwise it falls back to a simple local greeting.
"""

# Try to import Google's Generative AI SDK (optional)
try:
    import google.generativeai as genai  # type: ignore
    _HAS_GENAI = True
except Exception:
    genai = None  # type: ignore
    _HAS_GENAI = False

# Configure Gemini if API key and package available
API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
_USE_GEMINI = False

if _HAS_GENAI and API_KEY:
    try:
        genai.configure(api_key=API_KEY)
        _USE_GEMINI = True
    except Exception as e:
        print(f"[Warning] Failed to configure Gemini: {e}")
        _USE_GEMINI = False

AGENT_INFO = {
    "name": "greeting_agent",
    "version": "1.0.0",
    "description": "A friendly greeting agent powered by Google Gemini.",
    "author": "Your Name",
    "license": "MIT"
}
def _extract_text_from_response(resp) -> str:
    """Defensive extractor for different genai response shapes."""
    try:
        if hasattr(resp, "text"):  # common for generate_text
            return str(resp.text).strip()

        if hasattr(resp, "candidates") and resp.candidates:  # chat responses
            cand = resp.candidates[0]
            return getattr(cand, "content", str(cand)).strip()

        if hasattr(resp, "last"):
            return str(resp.last).strip()

        # fallback to stringifying the object
        return str(resp).strip()
    except Exception:
        return ""


def generate_greeting_with_gemini(name: str) -> str:
    """Ask Gemini to produce a short friendly greeting for the given name."""
    prompt = f"Write a short, friendly greeting addressing the user by name: {name}"
    try:
        # Try chat-style API first (if available)
        if hasattr(genai, "chat") and hasattr(genai.chat, "create"):
            resp = genai.chat.create(
                model="gemini-1.0",
                messages=[{"role": "user", "content": prompt}],
            )
            text = _extract_text_from_response(resp)
            if text:
                return text

        # Fallback to text generation API
        if hasattr(genai, "generate_text"):
            resp = genai.generate_text(model="models/text-bison-001", prompt=prompt)
            text = _extract_text_from_response(resp)
            if text:
                return text

    except Exception as e:
        print(f"[Warning] Gemini call failed: {e}")

    # Local fallback greeting
    return f"Hello, {name}!"


def main():
    print(f"🤖 {AGENT_INFO['name']} v{AGENT_INFO['version']}")
    print(f"Description: {AGENT_INFO['description']}\n")
    try:
        name = input("Please enter your name: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nNo input. Exiting.")
        sys.exit(0)

    if not name:
        print("No name provided. Exiting.")
        sys.exit(0)

    if _USE_GEMINI:
        greeting = generate_greeting_with_gemini(name)
    else:
        greeting = f"Hello, {name}!"

    print(greeting)


if __name__ == "__main__":
    main()
