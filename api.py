from fastapi import FastAPI, UploadFile, File, Form
from typing import List
import os
import shutil

from database import SessionLocal
from models import CandidateResult

from text_extractor import extract_pdf_text
from preprocessing import clean_text
from embedding import get_embedding
from similarity import compute_similarity
from skills import extract_skills

app = FastAPI()

UPLOAD_FOLDER = "uploaded_resumes"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


@app.post("/rank")
async def rank_resumes(
    job_description: str = Form(...),
    resumes: List[UploadFile] = File(...)
):
    db = SessionLocal()

    # Process job description
    job_text = clean_text(job_description)
    job_embedding = get_embedding(job_text)
    job_skills = extract_skills(job_text)

    results = []

    for resume in resumes:

        file_path = os.path.join(UPLOAD_FOLDER, resume.filename)

        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(resume.file, buffer)

        # Extract resume text
        resume_text = clean_text(extract_pdf_text(file_path))
        resume_embedding = get_embedding(resume_text)

        # Compute semantic similarity
        semantic_score = compute_similarity(resume_embedding, job_embedding)

        # Skill matching
        resume_skills = extract_skills(resume_text)
        matched_skills = list(set(resume_skills).intersection(set(job_skills)))
        missing_skills = list(set(job_skills) - set(resume_skills))

        skill_score = len(matched_skills) / len(job_skills) if job_skills else 0

        # Hybrid final score
        final_score = (0.7 * semantic_score) + (0.3 * skill_score)

        # Save to database
        db_result = CandidateResult(
            candidate_name=resume.filename,
            final_score=float(final_score),
            semantic_score=float(semantic_score),
            skill_score=float(skill_score),
            matched_skills=", ".join(matched_skills),
            missing_skills=", ".join(missing_skills)
        )

        db.add(db_result)

        # Add to response list
        results.append({
            "candidate": resume.filename,
            "final_score": round(float(final_score), 4),
            "semantic_score": round(float(semantic_score), 4),
            "skill_score": round(float(skill_score), 4),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills
        })

    db.commit()
    db.close()

    # Sort results
    results = sorted(results, key=lambda x: x["final_score"], reverse=True)

    return {"ranked_candidates": results}


@app.get("/results")
def get_results():
    db = SessionLocal()
    results = db.query(CandidateResult).all()
    db.close()
    return results

   