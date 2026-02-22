# Basic skill dictionary (expand this later)
SKILLS = [
    "python", "java", "c++", "machine learning",
    "deep learning", "nlp", "sql", "aws",
    "docker", "kubernetes", "tensorflow",
    "pytorch", "react", "node", "data analysis"
]

def extract_skills(text):
    text = text.lower()
    found = []

    for skill in SKILLS:
        if skill in text:
            found.append(skill)

    return list(set(found))