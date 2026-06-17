import os
import json
from groq import Groq

# Anchor all paths to the project root (one level up from agents/)
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_REPORT_PATH  = os.path.join(_PROJECT_ROOT, "report.txt")
_SKILL_PATH   = os.path.join(_PROJECT_ROOT, "skills", "data_extractor", "SKILL.md")

def run_data_extractor(task_description: str) -> str:
    """Subagent 1: Extracts clean data from report.txt"""
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    # Always reads from the fixed absolute path — never affected by cwd
    try:
        with open(_REPORT_PATH, "r", encoding="utf-8") as f:
            report_context = f.read()
    except FileNotFoundError:
        return json.dumps({"error": f"report.txt not found at: {_REPORT_PATH}"})

    # Load skill instructions
    with open(_SKILL_PATH, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    user_prompt = f"Document Context:\n{report_context}\n\nTask: {task_description}"

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.0,
        response_format={"type": "json_object"}
    )
    return response.choices[0].message.content