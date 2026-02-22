import os
from text_extractor import extract_pdf_text
from preprocessing import clean_text
from embedding import get_embedding
from similarity import compute_similarity
from skills import extract_skills

# ----------------------------
# Load Job Description
# ----------------------------
with open("job.txt", "r") as f:
    job_text = clean_text(f.read())

job_embedding = get_embedding(job_text)
job_skills = extract_skills(job_text)

results = []

# ----------------------------
# Process Each Resume
# ----------------------------
for file in os.listdir():
    if file.endswith(".pdf"):
        resume_text = clean_text(extract_pdf_text(file))
        resume_embedding = get_embedding(resume_text)

        # Semantic similarity
        semantic_score = compute_similarity(resume_embedding, job_embedding)

        # Skill matching
        resume_skills = extract_skills(resume_text)
        matched_skills = set(resume_skills).intersection(set(job_skills))
        missing_skills = set(job_skills) - set(resume_skills)

        if len(job_skills) > 0:
            skill_score = len(matched_skills) / len(job_skills)
        else:
            skill_score = 0

        # Hybrid Final Score
        final_score = (0.7 * semantic_score) + (0.3 * skill_score)

        results.append({
            "file": file,
            "final_score": final_score,
            "semantic_score": semantic_score,
            "skill_score": skill_score,
            "matched_skills": list(matched_skills),
            "missing_skills": list(missing_skills)
        })

# ----------------------------
# Rank Candidates
# ----------------------------
results = sorted(results, key=lambda x: x["final_score"], reverse=True)

print("\n========== Candidate Ranking ==========\n")

for rank, candidate in enumerate(results, start=1):
    print(f"{rank}. {candidate['file']}")
    print(f"   Final Score: {candidate['final_score']:.4f}")
    print(f"   Semantic Score: {candidate['semantic_score']:.4f}")
    print(f"   Skill Match Score: {candidate['skill_score']:.4f}")
    print(f"   Matched Skills: {candidate['matched_skills']}")
    print(f"   Missing Skills: {candidate['missing_skills']}")
    print("--------------------------------------------------")