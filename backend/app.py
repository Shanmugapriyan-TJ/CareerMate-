from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Union
import uvicorn
import logging
import time
import json
import traceback
import io

# Import internal modules
from . import resume_reader, llm_client, analyzer

# Setup robust logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("CareerMateBackend")

app = FastAPI(title="CareerMate Backend")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware for request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Incoming Request: {request.method} {request.url}")
    logger.info(f"Content-Type: {request.headers.get('content-type', '')}")
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        logger.info(f"Response Status: {response.status_code} (took {process_time:.4f}s)")
        return response
    except Exception as e:
        logger.error(f"Middleware caught exception: {e}")
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal Server Error", "error": str(e)}
        )

# Models
class ChatRequest(BaseModel):
    history: List[dict] = []
    query: str

# -- ENDPOINTS --

@app.get("/")
def root():
    return {"message": "CareerMate Backend is running. Use POST /analyze or POST /chat."}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
async def chat_agent(request: ChatRequest):
    try:
        if not request.query:
            return {"response": "Please type a message."}
        response_text = llm_client.run_chat_query(request.history, request.query)
        return {"response": str(response_text)}
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        return JSONResponse(status_code=500, content={"response": "System error."})

@app.post("/analyze")
async def analyze_universal(request: Request):
    """
    Universal /analyze endpoint.
    Handles:
    - application/json (jd_text, resume_text)
    - multipart/form-data (jd_text, resume_text, resume_file)
    - application/x-www-form-urlencoded
    """
    logger.info("Analyze Endpoint Hit")
    content_type = request.headers.get("content-type", "")

    jd_text = ""
    resume_text = ""
    resume_filename = ""
    resume_bytes = None

    try:
        # 1. Parse Input
        if "application/json" in content_type:
            logger.info("Parsing JSON body...")
            try:
                body = await request.json()
                jd_text = body.get("jd_text", "")
                resume_text = body.get("resume_text", "")
            except Exception as e:
                logger.error(f"JSON Parse Error: {e}")
                raise HTTPException(status_code=400, detail="Invalid JSON body")

        elif "multipart/form-data" in content_type:
            logger.info("Parsing Multipart Form...")
            form = await request.form()

            # Debug: show keys and types
            logger.info(f"Multipart form keys: {list(form.keys())}")
            for k in form.keys():
                v = form.get(k)
                logger.info(f"Form field '{k}' -> type: {type(v)}, filename: {getattr(v,'filename', None)}")

            jd_text = str(form.get("jd_text", ""))

            # Defensive handling for resume_file
            resume_file_obj = form.get("resume_file")

            logger.info(f"Raw resume_file_obj: type={type(resume_file_obj)}, repr={repr(getattr(resume_file_obj,'filename', None))}")

            # If object has a filename attribute, treat as UploadFile-like
            if resume_file_obj is not None and hasattr(resume_file_obj, "filename"):
                try:
                    resume_filename = getattr(resume_file_obj, "filename") or ""
                    logger.info(f"Detected file upload: {resume_filename} (type: {type(resume_file_obj)})")
                    # Read bytes (UploadFile.read is async)
                    resume_bytes = await resume_file_obj.read()
                    # Close if possible
                    if hasattr(resume_file_obj, "close"):
                        try:
                            await resume_file_obj.close()
                        except Exception:
                            pass
                except Exception as e:
                    logger.error(f"Error reading uploaded file object: {e}")
                    # try fallback: string conversion
                    try:
                        maybe_text = str(resume_file_obj)
                        if maybe_text:
                            resume_text = maybe_text
                    except:
                        pass
            else:
                # Not an UploadFile object — could be plain string field or None
                if isinstance(resume_file_obj, str) and resume_file_obj:
                    logger.info("Received resume_file as plain string field. Treating as resume_text.")
                    resume_text = resume_file_obj

            # Check for text fallback field
            if not resume_bytes:
                val = form.get("resume_text")
                if val:
                    resume_text = str(val)

        elif "application/x-www-form-urlencoded" in content_type:
            logger.info("Parsing Form URL Encoded...")
            form = await request.form()
            jd_text = str(form.get("jd_text", ""))
            resume_text = str(form.get("resume_text", ""))

        else:
            logger.warning(f"Unknown Content-Type: {content_type}")
            raise HTTPException(status_code=400, detail=f"Unsupported Content-Type: {content_type}")

        # 2. Extract Resume Content
        final_resume_text = ""

        if resume_bytes:
            try:
                final_resume_text = resume_reader.read_resume_file(resume_bytes, resume_filename)
                logger.info(f"Extracted {len(final_resume_text)} chars from file.")
            except Exception as e:
                logger.error(f"Resume read error: {e}")
                traceback.print_exc()
                return JSONResponse(
                    status_code=400,
                    content={"detail": f"Resume processing error: {str(e)}"}
                )

        if isinstance(final_resume_text, str) and final_resume_text.startswith("[WARNING]"):
            logger.warning(f"Resume extraction warning: {final_resume_text}")
            return JSONResponse(
                status_code=400,
                content={"detail": final_resume_text}
            )

        if not final_resume_text.strip() and resume_text:
            logger.info("Using resume_text fallback.")
            final_resume_text = resume_text

        if not final_resume_text.strip():
            logger.warning("No resume content found (file or text).")
            return JSONResponse(
                status_code=400,
                content={"detail": "Could not extract any text from the resume. Please try pasting the text directly."}
            )

        # 3. Validation
        if not jd_text.strip():
            logger.warning("JD Text is empty.")

        # 4. Run Analysis
        result = llm_client.run_match_analysis(jd_text, final_resume_text)
        return result

    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Critical Analysis Error: {e}")
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={
                "score": 0,
                "matched_skills": [],
                "missing_skills": ["Server Error"],
                "detailed": {"error": str(e)},
                "gap_analysis_text": "An error occurred during analysis.",
                "suggestions": [],
                "recommended_courses": [],
                "recommended_projects": []
            }
        )

# ===== NEW FEATURES: Analytics & Projects =====
# These endpoints don't affect existing functionality

@app.get("/api/analytics/stats")
async def get_analytics_stats():
    """Get aggregate analytics statistics"""
    try:
        from . import analytics
        stats = analytics.get_aggregate_stats()
        return JSONResponse(content=stats)
    except Exception as e:
        logger.error(f"Analytics error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.get("/api/analytics/trends")
async def get_skill_trends():
    """Get skill trends over time"""
    try:
        from . import analytics
        trends = analytics.get_skill_trends()
        return JSONResponse(content=trends)
    except Exception as e:
        logger.error(f"Trends error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.post("/api/projects/create")
async def create_project(request: Request):
    """Create a new project"""
    try:
        from . import projects
        data = await request.json()
        result = projects.create_project(data)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Project creation error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.post("/api/projects/generate-readme")
async def generate_project_readme(request: Request):
    """Generate README for a project"""
    try:
        from . import projects
        data = await request.json()
        result = projects.generate_readme(data)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"README generation error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.get("/api/projects")
async def get_all_projects():
    """Get all projects"""
    try:
        from . import projects
        result = projects.get_user_projects()
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Get projects error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.get("/api/projects/export")
async def export_portfolio():
    """Export project portfolio as markdown"""
    try:
        from . import projects
        markdown = projects.export_portfolio()
        return Response(content=markdown, media_type="text/markdown")
    except Exception as e:
        logger.error(f"Export error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

# ===== NEW FEATURES: Mock Interview =====

class QuestionRequest(BaseModel):
    role: str
    experience_level: str

class EvaluationRequest(BaseModel):
    question: str
    answer: str

@app.post("/api/interview/questions")
async def get_interview_questions(req: QuestionRequest):
    """Generate interview questions"""
    try:
        from . import interview
        result = interview.generate_questions(req.role, req.experience_level)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Interview questions error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.post("/api/interview/evaluate")
async def evaluate_interview_answer(req: EvaluationRequest):
    """Evaluate interview answer"""
    try:
        from . import interview
        result = interview.evaluate_answer(req.question, req.answer)
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Interview evaluation error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

if __name__ == "__main__":
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)
