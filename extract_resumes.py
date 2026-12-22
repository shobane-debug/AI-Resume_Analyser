import os
import json
import requests

from pathlib import Path
from resume_analyzer import read_resume

MODEL = "llama3.2"
API_URL = "http://localhost:11434/api/chat"

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR / "resumes"
RESULT_DIR = BASE_DIR / "results"
PROMPT_FILE = BASE_DIR / "prompts" / "extraction_v1.txt"
SCHEMA_FILE = BASE_DIR / "schema.json"

RESULT_DIR.mkdir(exist_ok=True)

# Load prompt and schema
system_prompt = PROMPT_FILE.read_text(encoding="utf-8")

with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
    schema = json.load(f)


def extract_resume(resume_text):

    response = requests.post(
        API_URL,
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": (
                        "Extract information from this resume:\n\n"
                        + resume_text
                    )
                }
            ],
            "format": schema,
            "stream": False,
            "options": {
                "temperature": 0
            }
        },
        timeout=300
    )

    response.raise_for_status()

    result = response.json()
    content = result["message"]["content"]

    return json.loads(content)


def main():

    print("\nAI RESUME ANALYZER - EXTRACTION")
    print("=" * 50)

    for filename in sorted(os.listdir(RESUME_DIR)):

        path = RESUME_DIR / filename

        if not path.is_file():
            continue

        text, error = read_resume(str(path))

        print(f"\nProcessing: {filename}")

        if error:
            print(error)
            continue

        try:
            extracted = extract_resume(text)

            output_file = (
                RESULT_DIR /
                f"{path.stem}.json"
            )

            with open(
                output_file,
                "w",
                encoding="utf-8"
            ) as f:
                json.dump(
                    extracted,
                    f,
                    indent=4,
                    ensure_ascii=False
                )

            print("Extraction successful!")
            print("Candidate:", extracted["candidate_name"])
            print("Skills:", len(extracted["skills"]))
            print("Saved:", output_file.name)

        except Exception as e:
            print("Extraction failed:", str(e))


if __name__ == "__main__":
    main()
