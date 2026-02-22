def rank_resumes(resume_embeddings, job_embedding):
    results = []

    for i, emb in enumerate(resume_embeddings):
        score = compute_similarity(emb, job_embedding)
        results.append((i, score))

    ranked = sorted(results, key=lambda x: x[1], reverse=True)
    return ranked