from sqlalchemy import Column, Integer, String, Float, Text
from database import Base

class CandidateResult(Base):
    __tablename__ = "candidate_results"

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String)
    final_score = Column(Float)
    semantic_score = Column(Float)
    skill_score = Column(Float)
    matched_skills = Column(Text)
    missing_skills = Column(Text)