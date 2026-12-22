
# AI Resume Analyzer

## Project Overview
An AI-powered Resume Analyzer that extracts candidate information from PDF and TXT resumes using Python, PyMuPDF, Ollama, and Llama 3.2.

## Technologies Used
- Python 3.13
- Ollama
- Llama 3.2
- PyMuPDF
- Requests
- Tiktoken
- JSON

## Project Structure
```text
Week_4_Day_4_AI_Resume_Analyzer/
├── resumes/
│   ├── resume_01.pdf
│   ├── resume_02.pdf
│   ├── resume_03.pdf
│   ├── resume_04.pdf
│   ├── resume_05.txt
│   ├── resume_06.txt
│   ├── resume_07.txt
│   └── resume_08.txt
├── prompts/
│   ├── extraction_v1.txt
│   └── extraction_v2.txt
├── results/
├── schema.json
├── resume_analyzer.py
├── extract_resumes.py
├── validate_results.py
├── create_resumes.py
├── requirements.txt
└── README.md
```

## Features

### Resume Input Handling
- Supports PDF and TXT files.
- Extracts text from PDF using PyMuPDF.
- Cleans extra spaces and line breaks.
- Counts characters and tokens.
- Detects empty or scanned PDFs without extractable text.

### AI Information Extraction
Uses Ollama with Llama 3.2 to extract:
- Candidate name
- Skills
- Years of experience
- Education
- Strengths
- Gaps

### Structured Output
- Uses a JSON schema.
- Temperature set to 0.
- Includes evidence for extracted skills.
- Saves individual JSON results.

### Validation
- Checks extracted skills against original resumes.
- Checks evidence against the correct resume.
- Manually verifies three sample resumes.

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

Install Ollama and download the model:

```bash
ollama pull llama3.2
```

## Run the Project

Extract resume information:

```bash
python extract_resumes.py
```

Validate the first three resumes:

```bash
python validate_results.py
```

## Manual Verification Results

| Candidate | Validation Errors | Status |
|---|---:|---|
| John Smith | 0 | Passed |
| Meena Devi | 0 | Passed after manual evidence correction |
| Karthik Raj | 0 | Passed |
| Total | 0 | Passed after correction |

Note: Meena Devi's evidence was manually corrected after the initial LLM extraction produced incorrect evidence. The validation results reflect the corrected JSON files.

## Limitations
- Scanned PDFs require OCR for text extraction.
- LLM output may contain extraction errors.
- Manual verification is important for accuracy.

## Conclusion
This project demonstrates resume text extraction, token counting, prompt engineering, structured JSON generation, local LLM integration, and evidence validation.
### Fairness Risks in Automated Resume Scoring

1. AI resume scoring may introduce bias based on gender, age, education, or background.
2. Candidates with non-traditional career paths may receive unfairly low scores.
3. Automated systems may misunderstand skills, experience, or differently formatted resumes.
4. Human recruiters should review AI scores, verify qualifications, and make the final hiring decision.
