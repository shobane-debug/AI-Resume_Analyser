
import json
from pathlib import Path
import pymupdf

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR / "resumes"
RESULT_DIR = BASE_DIR / "results"


def normalize(text):
    return " ".join(text.lower().split())


def validate_evidence(resume_file, result_file):
    resume_path = RESUME_DIR / resume_file
    result_path = RESULT_DIR / result_file

    # Read original resume
    if resume_path.suffix.lower() == ".pdf":
        with pymupdf.open(resume_path) as doc:
            resume_text = "\n".join(
                page.get_text() for page in doc
            )
    else:
        resume_text = resume_path.read_text(encoding="utf-8")

    # Read extracted JSON
    data = json.loads(
        result_path.read_text(encoding="utf-8")
    )

    clean_resume = normalize(resume_text)

    print(f"\nCandidate: {data['candidate_name']}")
    errors = 0

    for item in data["skills"]:
        skill = item["skill"]
        evidence = item["evidence"]

        if normalize(skill) not in clean_resume:
            print(f"SKILL ERROR: {skill}")
            errors += 1

        if normalize(evidence) not in clean_resume:
            print(f"EVIDENCE ERROR: {skill} -> {evidence}")
            errors += 1

    print("Total errors:", errors)


if __name__ == "__main__":
    validate_evidence("resume_01.pdf", "resume_01.json")
    validate_evidence("resume_02.pdf", "resume_02.json")
    validate_evidence("resume_03.pdf", "resume_03.json")
