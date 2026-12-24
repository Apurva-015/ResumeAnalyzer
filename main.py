import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from resume_parser import parse_job_description, parse_resume, final_score, read_resume


load_dotenv()
app = FastAPI(title="Resume Analyzer")
INDEX_PATH = Path(__file__).with_name("index.html")


@app.get("/", include_in_schema=False)
def home():
    if not INDEX_PATH.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(INDEX_PATH)


def find_detail(details, *keys, default=None):
    for key in keys:
        if key in details:
            return details[key]
    return default


def normalize_list(value):
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str) and value.strip():
        return [item.strip() for item in value.split(",") if item.strip()]
    return []


@app.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    job_description: str = Form(...),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="A resume file is required")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

    if not job_description.strip():
        raise HTTPException(status_code=400, detail="A job description is required")

    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(status_code=503, detail="GROQ_API_KEY is missing")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            temp.write(await file.read())
            temp_path = Path(temp.name)

        resume_text = read_resume(temp_path)
        if not resume_text or not resume_text.strip():
            raise HTTPException(status_code=422, detail="No readable text found in the resume")

        job = parse_job_description(job_description)
        resume = parse_resume(resume_text)
        result = final_score(job, resume)
        details = result.details if isinstance(result.details, dict) else {}

        return {
            "name": find_detail(details, "candidate_name", "name", default=resume.name),
            "score": max(0.0, min(100.0, float(result.score))),
            "matching_skills": normalize_list(find_detail(
                details,
                "matching_skills",
                "matching skills",
                default=[],
            )),
            "missing_skills": normalize_list(find_detail(
                details,
                "missing_skills",
                "missing_important_skills",
                "missing important skills",
                "missing skills",
                default=[],
            )),
            "experience_met": find_detail(
                details,
                "experience_met",
                "experience requirement met",
                default=None,
            ),
            "verdict": find_detail(
                details,
                "verdict",
                "final_verdict",
                "final verdict",
                default="No final verdict returned.",
            ),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Resume analysis failed: {exc}") from exc
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()
