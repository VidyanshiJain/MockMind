import os
import re
import time
import traceback
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY .env file mein nahi mili.")
    client = genai.Client(api_key=api_key)
except Exception as e:
    print(f"Gemini Client setup error: {e}", flush=True)
    client = None


# Ye pre-built theme Python khud SVG ke andar inject karega (Gemini ka time bachega + look premium hoga)
SVG_THEME_BLOCK = """
<defs>
  <filter id="card-shadow" x="-10%" y="-10%" width="120%" height="130%">
    <feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#0f172a" flood-opacity="0.10"/>
  </filter>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
  </marker>
  <linearGradient id="grad-root" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#1e293b"/>
    <stop offset="100%" stop-color="#312e81"/>
  </linearGradient>
  <linearGradient id="grad-blue" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#eff6ff"/>
    <stop offset="100%" stop-color="#dbeafe"/>
  </linearGradient>
  <linearGradient id="grad-green" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#ecfdf5"/>
    <stop offset="100%" stop-color="#d1fae5"/>
  </linearGradient>
  <linearGradient id="grad-amber" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#fffbeb"/>
    <stop offset="100%" stop-color="#fef3c7"/>
  </linearGradient>
  <linearGradient id="grad-purple" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#f5f3ff"/>
    <stop offset="100%" stop-color="#ede9fe"/>
  </linearGradient>
  <linearGradient id="grad-rose" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#fff1f2"/>
    <stop offset="100%" stop-color="#ffe4e6"/>
  </linearGradient>
</defs>
<style>
  svg { width: 100%; height: auto; display: block; margin: 18px auto; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 14px; font-family: 'Segoe UI', system-ui, sans-serif; }
  .card-root { fill: url(#grad-root); stroke: #1e1b4b; stroke-width: 2; filter: url(#card-shadow); }
  .card-blue { fill: url(#grad-blue); stroke: #3b82f6; stroke-width: 2; filter: url(#card-shadow); }
  .card-green { fill: url(#grad-green); stroke: #10b981; stroke-width: 2; filter: url(#card-shadow); }
  .card-amber { fill: url(#grad-amber); stroke: #f59e0b; stroke-width: 2; filter: url(#card-shadow); }
  .card-purple { fill: url(#grad-purple); stroke: #8b5cf6; stroke-width: 2; filter: url(#card-shadow); }
  .card-rose { fill: url(#grad-rose); stroke: #f43f5e; stroke-width: 2; filter: url(#card-shadow); }
  .title-white { fill: #ffffff; font-size: 14px; font-weight: 700; text-anchor: middle; dominant-baseline: middle; }
  .title-dark { fill: #0f172a; font-size: 13px; font-weight: 700; text-anchor: middle; dominant-baseline: middle; }
  .sub-text { fill: #334155; font-size: 11px; font-weight: 500; text-anchor: middle; dominant-baseline: middle; }
  .edge { fill: none; stroke: #64748b; stroke-width: 2.2; stroke-linecap: round; marker-end: url(#arrow); }
  .edge-label { fill: #475569; font-size: 11px; font-weight: 600; text-anchor: middle; }
</style>
"""


def test_gemini() -> str:
    try:
        if client is None:
            raise RuntimeError("Gemini client initialize nahi hua hai. Apni .env API key check karein.")
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="MockMind app ke liye ek short welcome message likho."
        )
        return response.text
    except Exception as e:
        print(f"test_gemini error: {e}", flush=True)
        return f"AI connection test fail hua: {str(e)}"


def clean_and_enhance_html(raw_text: str) -> str:
    try:
        if not raw_text:
            return "<p style='color:#dc2626;'>AI se khali response aaya. Dubara try karein.</p>"

        cleaned = raw_text.strip()
        if cleaned.startswith("```html"):
            cleaned = re.sub(r"^```html\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        elif cleaned.startswith("```"):
            cleaned = re.sub(r"^```\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)

        # Har <svg ...> tag ke theek baad pre-built theme inject karein (agar pehle se na ho)
        def inject_theme(match):
            tag = match.group(1)
            return f"{tag}{SVG_THEME_BLOCK}"

        if "<svg" in cleaned.lower() and 'id="card-shadow"' not in cleaned:
            cleaned = re.sub(r"(<svg\b[^>]*>)", inject_theme, cleaned, flags=re.IGNORECASE)

        return cleaned.strip()
    except Exception as e:
        print(f"clean_and_enhance_html error: {e}", flush=True)
        return raw_text or "<p style='color:#dc2626;'>HTML formatting mein error aaya.</p>"


def generate_fast_visual(model_name: str, parts: list):
    """Balanced thinking_budget=256 rakhta hai: layout clean banega aur speed fast rahegi."""
    try:
        return client.models.generate_content(
            model=model_name,
            contents=parts,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=2200,
                thinking_config=types.ThinkingConfig(thinking_budget=256),
            ),
        )
    except Exception as e:
        # Agar kisi model par thinking_config supported na ho toh bina uske dubara try karein
        if "thinking" in str(e).lower():
            try:
                return client.models.generate_content(
                    model=model_name,
                    contents=parts,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        max_output_tokens=2200,
                    ),
                )
            except Exception as fallback_err:
                raise fallback_err
        raise


def process_notes_with_ai(files_data, mode: str = "exact") -> str:
    try:
        if client is None:
            raise RuntimeError("Gemini client ready nahi hai. .env file mein GEMINI_API_KEY check karein.")
        if not files_data:
            raise ValueError("Koi bhi file upload nahi hui hai.")

        # Gemini ko styling nahi likhni — bas pre-defined classes use karni hain (super fast!)
        fast_svg_rules = (
            "FAST & BEAUTIFUL SVG RULES (STRICT):\n"
            "- DO NOT write <defs>, <style>, gradients, filters, or inline font/color styles — they are auto-injected!\n"
            "- Use <svg viewBox='0 0 760 420' xmlns='http://www.w3.org/2000/svg'> with at least 30px empty margin on all sides.\n"
            "- Use ONLY these pre-styled CSS classes for instant premium visuals:\n"
            "  * Central/Main card: <rect rx='12' class='card-root'/> with <text class='title-white'>\n"
            "  * Colored cards (vary colors nicely): class='card-blue', 'card-green', 'card-amber', 'card-purple', 'card-rose' with rx='12'\n"
            "  * Card headings: <text class='title-dark'> (add a relevant emoji like 💡, ⚡, ⚙️, 🧪, 📌)\n"
            "  * Sub-points inside cards: <text class='sub-text'> (keep lines short, max 24 chars, use <tspan> if needed so text NEVER overflows)\n"
            "  * Smooth curved arrows: <path d='M x1 y1 C cx1 cy1, cx2 cy2, x2 y2' class='edge'/> and optional <text class='edge-label'>\n"
            "- Space cards well apart so ZERO boxes or labels overlap."
        )

        exact_prompt = (
            "Transcribe the EXACT text, headings, definitions, and formulas from these notes into clean HTML "
            "(<h1>, <h2>, <p>, <ul>, <li>).\n\n"
            "DIAGRAM RULE (DO NOT SKIP OR DESCRIBE IN WORDS):\n"
            "If the image contains ANY diagram, flowchart, cycle, or sketch, recreate it cleanly right where it appears as an inline <svg>.\n"
            f"{fast_svg_rules}\n\n"
            "Return ONLY raw HTML without markdown code fences."
        )

        mindmap_prompt = (
            "Convert these notes into clean HTML with two parts:\n"
            "1) TOP MINDMAP: Create a balanced, spacious inline <svg viewBox='0 0 760 420'> Mindmap.\n"
            "   - Put the main topic in a central card (`class='card-root'`, centered around x=280..480, y=175..245).\n"
            "   - Put 4 to 6 neatly spaced colored cards on the left and right sides connected by smooth curved `class='edge'` paths.\n"
            f"{fast_svg_rules}\n\n"
            "2) EFFICIENT REVISION NOTES below the mindmap:\n"
            "   - <h2>Core Summary</h2> (2-3 crisp lines)\n"
            "   - <h2>Key Concepts</h2> (concise bullets with <strong>bold terms</strong>)\n"
            "   - <h2>Formulas & Quick Facts</h2> (if present)\n\n"
            "Return ONLY raw HTML without markdown code fences."
        )

        selected_prompt = exact_prompt if mode == "exact" else mindmap_prompt

        parts = [
            types.Part.from_bytes(data=file_bytes, mime_type=mime_type)
            for file_bytes, mime_type in files_data
        ]
        parts.append(selected_prompt)

        # Pehle sabse fast model, busy hone par 3.8-flash aur 3.1-flash-lite backup
        models_to_try = [
            
            "gemini-3.8-flash",
            "gemini-3.1-flash-lite",
            "gemini-3.5-flash-lite",
        ]
        last_error = None

        for model_name in models_to_try:
            start = time.time()
            try:
                print(f"Trying model: {model_name}", flush=True)
                response = generate_fast_visual(model_name, parts)
                elapsed = round(time.time() - start, 2)

                html_out = clean_and_enhance_html(response.text)
                has_svg = "<svg" in html_out.lower()

                usage = getattr(response, "usage_metadata", None)
                thought_tokens = getattr(usage, "thoughts_token_count", 0) or 0
                output_tokens = getattr(usage, "candidates_token_count", 0) or 0
                print(
                    f"Success with: {model_name} in {elapsed}s "
                    f"(thinking: {thought_tokens}, output: {output_tokens}) | Has SVG: {has_svg}",
                    flush=True,
                )
                return html_out
            except Exception as e:
                elapsed = round(time.time() - start, 2)
                print(f"{model_name} failed after {elapsed}s: {e}", flush=True)
                last_error = e

        raise last_error if last_error else RuntimeError("Saare AI models fail ho gaye.")
    except Exception as outer_err:
        traceback.print_exc()
        raise outer_err
