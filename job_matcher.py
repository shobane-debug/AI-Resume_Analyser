
import json
import re
import requests
import pandas as pd

from pathlib import Path
from pydantic import BaseModel, Field
from typing import List


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:latest"


# Output validation model
class MatchResult(BaseModel):
    score: int = Field(ge=0, le=100)
    matched_skills: List[str]
    missing_skills: List[str]
    reasoning: str


# Job descriptions
JOBS = {
    "Python Developer": {
        "description": """
        Required skills: Python, Django, Flask, SQL,
        REST API, Git, FastAPI, problem solving.
        """
    },

    "Data Analyst": {
        "description": """
        Required skills: Python, SQL, Excel, Power BI,
        Tableau, Statistics, Pandas, Data Visualization.
        """
    }
}


def get_skills(resume):

    skills = resume.get("skills", [])

    if isinstance(skills, list):
        return [
            str(item.get("skill", ""))
            if isinstance(item, dict)
            else str(item)
            for item in skills
        ]

    return []


def keyword_score(resume_skills, job_description):

    required_skills = re.findall(
        r"[a-zA-Z][a-zA-Z0-9+#.]*",
        job_description.lower()
    )

    # Use explicit job skill keywords
    job_skills = [
        "python", "django", "flask", "sql",
        "rest api", "git", "fastapi",
        "excel", "power bi", "tableau",
        "statistics", "pandas", "data visualization"
    ]

    text = " ".join(resume_skills).lower()

    required = [
        skill for skill in job_skills
        if skill in job_description.lower()
    ]

    if not required:
        return 0

    matched = sum(
        1 for skill in required
        if skill in text
    )

    return round((matched / len(required)) * 100, 2)


def llm_match(resume, job_name, job_description):

    skills = get_skills(resume)

    prompt = f"""
    You are an AI resume matching assistant.

    Compare the candidate's resume with the job description.

    Candidate:
    {json.dumps(resume)}

    Job title:
    {job_name}

    Job description:
    {job_description}

    Evaluate relevant skills, experience and education.

    Return JSON with exactly these fields:
    score: integer from 0 to 100
    matched_skills: list of strings
    missing_skills: list of strings
    reasoning: short explanation

    Use consistent scoring criteria.
    Do not reward irrelevant skills.
    Do not infer missing qualifications.
    """

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "format": MatchResult.model_json_schema(),
            "stream": False,
            "options": {"temperature": 0}
        },
        timeout=300
    )

    response.raise_for_status()

    result = response.json()

    output = result["message"]["content"]

    validated = MatchResult.model_validate_json(output)

    token_usage = {
        "prompt_tokens": result.get("prompt_eval_count", 0),
        "completion_tokens": result.get("eval_count", 0)
    }

    return validated.model_dump(), token_usage



def load_resumes():

    from validation_retry import ResumeData

    project_folder = Path(__file__).parent

    resume_files = list(
        project_folder.rglob("resume_*.json")
    )

    resumes = []

    print(f"Found {len(resume_files)} JSON resume files")

    for file in resume_files:

        print(f"\nLoading: {file}")

        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)

            if isinstance(data, dict) and isinstance(data.get("data"), dict):
                data = data["data"]

            if data.get("years_of_experience") is None:
                data["years_of_experience"] = 0

            if not data.get("skills"):
                print("Skipped: Empty skills")
                continue

            validated = ResumeData.model_validate(data)

            resumes.append({
                "filename": file.stem,
                "data": validated.model_dump()
            })

            print("Successfully loaded!")

        except Exception as e:
            print(f"Failed: {e}")

    print(f"\nTotal resumes loaded: {len(resumes)}")

    return resumes



def main():

    resumes = load_resumes()

    if len(resumes) != 8:
        raise ValueError(
            f"Expected 8 resumes, found {len(resumes)}. "
            "Check your results folder."
        )

    all_results = []

    for job_name, job_info in JOBS.items():

        print(f"\n===== {job_name} =====")

        for candidate in resumes:

            resume = candidate["data"]

            print(
                f"\nEvaluating {candidate['filename']}"
            )

            # Run twice for consistency
            first, usage1 = llm_match(
                resume,
                job_name,
                job_info["description"]
            )

            second, usage2 = llm_match(
                resume,
                job_name,
                job_info["description"]
            )

            skills = get_skills(resume)

            keyword = keyword_score(
                skills,
                job_info["description"]
            )

            consistent = first["score"] == second["score"]

            result = {
                "candidate": candidate["filename"],
                "job": job_name,
                "llm_score_run1": first["score"],
                "llm_score_run2": second["score"],
                "consistent": consistent,
                "matched_skills": first["matched_skills"],
                "missing_skills": first["missing_skills"],
                "reasoning": first["reasoning"],
                "keyword_score": keyword,
                "total_prompt_tokens": (
                    usage1["prompt_tokens"] +
                    usage2["prompt_tokens"]
                ),
                "total_completion_tokens": (
                    usage1["completion_tokens"] +
                    usage2["completion_tokens"]
                )
            }

            all_results.append(result)

            print("LLM Score:", first["score"])
            print("Second Score:", second["score"])
            print("Keyword Score:", keyword)
            print("Consistent:", consistent)

    Path("results").mkdir(exist_ok=True)

    df = pd.DataFrame(all_results)

    # Ranking for each job
    df["average_llm_score"] = (
        df["llm_score_run1"] +
        df["llm_score_run2"]
    ) / 2

    df["rank"] = df.groupby("job")[
        "average_llm_score"
    ].rank(
        ascending=False,
        method="min"
    )

    df = df.sort_values(
        ["job", "rank"]
    )

    df.to_csv(
        "results/candidate_rankings.csv",
        index=False
    )

    df.to_json(
        "results/matching_results.json",
        orient="records",
        indent=4
    )

    print("\n===== FINAL RANKING =====")

    print(
        df[[
            "job",
            "candidate",
            "average_llm_score",
            "keyword_score",
            "rank",
            "consistent"
        ]].to_string(index=False)
    )

    print("\nResults saved successfully!")


if __name__ == "__main__":
    main()
