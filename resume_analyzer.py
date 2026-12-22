#Shoban E
import os
import re
import pymupdf
import tiktoken

RESUME_FOLDER = "resumes"



def read_resume(path):

    if not os.path.exists(path):
        return None, "Error - file not found"

    extension = os.path.splitext(path)[1].lower()

    try:
        if extension == ".pdf":

            if os.path.getsize(path) == 0:
                return None, "Error - no text found (empty PDF)"

            doc = pymupdf.open(path)

            text = ""

            for page in doc:
                text += page.get_text() + "\n"

            doc.close()

            if not text.strip():
                return None, "Error - no text found (scanned PDF)"

        elif extension == ".txt":

            with open(path, "r", encoding="utf-8") as file:
                text = file.read()

        else:
            return None, "Error - unsupported file format"

        text = clean_text(text)

        if not text:
            return None, "Error - resume is empty"

        return text, None

    except Exception as e:
        return None, f"Error - {str(e)}"



def clean_text(text):
    """
    Remove unnecessary spaces, headers and page numbers.
    """

    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = line.strip()

        # Remove standalone page numbers
        if re.fullmatch(r"page\s*\d+|\d+", line, re.IGNORECASE):
            continue

        # Remove common page headers and footers
        if re.fullmatch(
            r"(curriculum vitae|resume|cv)",
            line,
            re.IGNORECASE
        ):
            continue

        if line:
            cleaned_lines.append(line)

    text = " ".join(cleaned_lines)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def count_tokens(text):
    """
    Calculate token count using tiktoken.
    """

    encoding = tiktoken.get_encoding("cl100k_base")

    return len(encoding.encode(text))


def process_resumes():
    print("\nAI RESUME ANALYZER")
    print("=" * 60)

    for filename in sorted(os.listdir(RESUME_FOLDER)):

        path = os.path.join(RESUME_FOLDER, filename)

        if not os.path.isfile(path):
            continue

        text, error = read_resume(path)

        print(f"\nResume: {filename}")

        if error:
            print(error)
            continue

        characters = len(text)
        tokens = count_tokens(text)

        print(f"Characters: {characters}")
        print(f"Tokens: {tokens}")
        print("Status: Successfully extracted")


if __name__ == "__main__":
    process_resumes()
