

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def generate_integration_code(app_name, docs_url, findings):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    findings_text = "\n".join(
        [
            f"{item.get('category')}: {item.get('finding')}. "
            f"Confidence: {item.get('confidence')}. "
            f"Evidence: {item.get('evidence')}"
            for item in findings
        ]
    )

    prompt = f"""
You are a Python API integration engineer.

Generate a Python API client for {app_name}.

Documentation URL: {docs_url}

Verified documentation findings:
{findings_text}

Requirements:
- Use Python requests.
- Use environment variables for credentials.
- Never hardcode secrets.
- Add request timeouts.
- Include HTTP error handling.
- Include retry handling for temporary failures.
- Only implement documented endpoints.
- Do not invent authentication methods or endpoints.
- Mark uncertain details as TODO.
- Include comments and an example of usage.
- Do not execute the generated code.

Return only Python source code.
"""

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=6000
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    code = response.text.strip()

    if code.startswith("```"):
        lines = code.splitlines()
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        code = "\n".join(lines)

    return code

