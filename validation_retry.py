#Second Half Task 1
import json
import requests
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError
from typing import List


# Pydantic model
class ResumeData(BaseModel):
    candidate_name: str
    skills: List[dict] = Field(min_length=1)
    years_of_experience: int = Field(ge=0, le=50)
    education: List[str]
    strengths: List[str]
    gaps: List[str]


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:latest"


def validate_resume(resume_text):

    error_feedback = ""

    for attempt in range(1, 4):

        prompt = f"""
Extract structured information from this resume.

Return ONLY valid JSON with these fields:
candidate_name, skills, years_of_experience,
education, strengths, gaps.

Skills must be a non-empty list of objects containing
skill and evidence.

Years of experience must be between 0 and 50.

Resume:
{resume_text}

Previous validation error:
{error_feedback}

Correct all previous errors and return valid JSON.
"""

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "format": ResumeData.model_json_schema(),
                "stream": False,
                "options": {"temperature": 0}
            },
            timeout=300
        )

        response.raise_for_status()
        result = response.json()

        output = result["message"]["content"]

        prompt_tokens = result.get("prompt_eval_count", 0)
        completion_tokens = result.get("eval_count", 0)

        print(f"\nAttempt {attempt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Completion tokens: {completion_tokens}")
        print(f"Total tokens: {prompt_tokens + completion_tokens}")

        # Log every attempt
        log_entry = {
            "attempt": attempt,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens
        }

        Path("results").mkdir(exist_ok=True)

        with open("results/validation_log.jsonl", "a") as f:
            f.write(json.dumps(log_entry) + "\n")

        try:
            validated_data = ResumeData.model_validate_json(output)

            print("Validation successful!")

            return {
                "success": True,
                "data": validated_data.model_dump(),
                "attempts": attempt
            }

        except ValidationError as error:

            error_feedback = str(error)

            print("Validation error:")
            print(error_feedback)

    return {
        "success": False,
        "error": "Validation failed after 3 attempts",
        "details": error_feedback,
        "attempts": 3
    }


if __name__ == "__main__":

    messy_resume = """
    John Smith
    Python Developer
    Experience: 55 years
    Skills: Python, SQL, Django, Machine Learning
    Education: B.Sc Computer Science
    """

    empty_resume = ""

    print("\n===== MESSY RESUME =====")
    print(validate_resume(messy_resume))

    print("\n===== EMPTY RESUME =====")
    print(validate_resume(empty_resume))
