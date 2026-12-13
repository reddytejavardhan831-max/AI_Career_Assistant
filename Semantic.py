import google.generativeai as genai
import numpy as np   # numpy converts numbers into arrays
import json    
import faiss              # used for similarity search of vectors (Facebook AI Similarity Search)
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

with open("data/jobs/job.json","r") as file:    # opens the jobs folder
    jobs = json.load(file)                      # loads all the data into "jobs"

job_texts = []

for job in jobs:                # TO convert into text
    text = f"""
        Role : {job['role']},
        Required Skills : {job['skills']}
    """
    job_texts.append(text)


def embed(text):                # converts text into embeddings
    result = genai.embed_content(
        model = "models/gemini-embedding-001",
        content = text,
        output_dimensionality = 768
    )

    return result["embedding"]



# Embedding every job needs one API call per job. To avoid doing this each time the app starts,
# the embeddings are saved in a file and only recomputed when job.json changes.
JOB_FILE = "data/jobs/job.json"
CACHE_FILE = "data/jobs/job_embeddings.npy"

def load_job_embeddings():
    if os.path.exists(CACHE_FILE) and os.path.getmtime(CACHE_FILE) > os.path.getmtime(JOB_FILE):
        saved = np.load(CACHE_FILE)
        if len(saved) == len(job_texts):
            return saved

    job_embeddings = []

    for text in job_texts:          # calls 'embed' function for conversion
        embedding = embed(text)
        job_embeddings.append(embedding)

    vectors = np.array(job_embeddings).astype("float32")        # converts into numpy array
    np.save(CACHE_FILE, vectors)
    return vectors

job_vectors = load_job_embeddings()
faiss.normalize_L2(job_vectors)         # normalizes the vectors


dim = job_vectors.shape[1]          #finds out the size(no.of dimensions) of the embedding i.e 768
index = faiss.IndexFlatIP(dim)      #index is used to store the vectors of size 'dim' and 'IndexFlatIP' for comapring inner products
index.add(job_vectors)

def find_matching_jobs(query, top_k=5):     # used to find out top 3 jobs
    top_k = min(top_k, len(jobs))           # cannot return more jobs than we have
    query_embedding = embed(query)

    query_vector = np.array([query_embedding]).astype("float32")

    faiss.normalize_L2(query_vector)

    scores, indices = index.search(query_vector, top_k)     # compares the query vector against the stored job vectors

    matching_jobs = []

    for score, idx in zip(scores[0], indices[0]):
        job = jobs[idx]

        matching_jobs.append({
            "role": job["role"],
            "skills": job["skills"],
            "similarity_score": float(score)
        })

    return matching_jobs

# a job that asks for "SQL" is satisfied by a specific database like MySQL
SIMILAR_SKILLS = {
    "sql": ["mysql", "postgresql", "sqlite"],
}


def find_missing_skills(required_skills, current_skills):
    """Returns the required skills that are not present in the candidate's skills.

    The check is case-insensitive and compares whole words, so "Python" matches
    "Python programming" but "Java" does not match "JavaScript".
    """

    current_words = []

    for skill in current_skills:
        current_words.append(set(skill.lower().replace("(", " ").replace(")", " ").replace(",", " ").split()))

    missing = []

    for required in required_skills:
        required = required.strip()
        required_words = set(required.lower().split())
        alternatives = SIMILAR_SKILLS.get(required.lower(), [])

        found = False
        for words in current_words:
            if required_words <= words or any(alt in words for alt in alternatives):
                found = True

        if not found:
            missing.append(required)

    return missing
