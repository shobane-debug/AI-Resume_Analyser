
import fitz
import os

os.makedirs("resumes", exist_ok=True)

resumes = {
    "resume_01.pdf": """
CANDIDATE NAME: John Smith

PROFESSIONAL SUMMARY:
Software Developer with 4 years of experience.

SKILLS:
Python, Java, SQL, Django, Git, REST API.

EXPERIENCE:
Software Developer at ABC Technologies.
Duration: 4 years.
Developed backend applications and APIs.

EDUCATION:
B.Tech Computer Science - 2020.

STRENGTHS:
Leadership, problem solving, teamwork.
""",

    "resume_02.pdf": """
CANDIDATE NAME: Meena Devi

PROFESSIONAL SUMMARY:
Data Scientist with 2 years of experience.

SKILLS:
Python, Machine Learning, Pandas, NumPy,
Scikit-learn, SQL, TensorFlow.

EXPERIENCE:
Data Scientist at Data Solutions.
Duration: 2 years.
Built predictive machine learning models.

EDUCATION:
M.Sc Data Science - 2022.

STRENGTHS:
Analytical thinking, research, communication.
""",

    "resume_03.pdf": """
CANDIDATE NAME: Karthik Raj

PROFESSIONAL SUMMARY:
Cloud Engineer with 3 years of experience.

SKILLS:
AWS, Azure, Linux, Docker, Kubernetes, Python.

EXPERIENCE:
Cloud Engineer at CloudTech.
Duration: 3 years.
Managed cloud infrastructure and deployments.

EDUCATION:
B.E Information Technology - 2021.

STRENGTHS:
Teamwork, adaptability, troubleshooting.
""",

    "resume_04.pdf": """
CANDIDATE NAME: Divya Patel

PROFESSIONAL SUMMARY:
Java Developer with 5 years of experience.

SKILLS:
Java, Spring Boot, MySQL, Hibernate, Git, REST API.

EXPERIENCE:
Senior Java Developer at Software Solutions.
Duration: 5 years.
Developed enterprise backend applications.

EDUCATION:
B.Tech Information Technology - 2019.

STRENGTHS:
Leadership, communication, problem solving.
"""
}

for filename, content in resumes.items():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(
        fitz.Rect(50, 50, 550, 780),
        content,
        fontsize=11
    )
    doc.save(os.path.join("resumes", filename))
    doc.close()

print("Four PDF resumes created successfully!")
