import os
import json
import logging
import traceback
import math
import difflib
from groq import Groq
from . import analyzer
from .prompts import SYSTEM_PROMPT, JSON_INSTRUCTION

MODEL_NAME = "llama-3.3-70b-versatile"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LLMClient")

def get_groq_client():
    try:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key or api_key == "your_groq_api_key_here":
            return None
        return Groq(api_key=api_key)
    except Exception as e:
        logger.error(f"Failed to create Groq client: {e}")
        return None

def extract_json_from_response(content: str):
    """Extracts JSON object from a string that might contain markdown code blocks."""
    if not content:
        return None
    try:
        if "```json" in content:
            start = content.find("```json") + 7
            end = content.find("```", start)
            if end != -1:
                json_str = content[start:end].strip()
                return json.loads(json_str)
        elif "```" in content:
             start = content.find("```") + 3
             end = content.find("```", start)
             if end != -1:
                 json_str = content[start:end].strip()
                 try:
                     return json.loads(json_str)
                 except:
                     pass
        return json.loads(content)
    except Exception as e:
        logger.error(f"Failed to parse JSON from LLM response: {e}")
        return None

def generate_smart_fallback(jd_text, resume_text, missing_skills):
    """Generate intelligent fallback suggestions based on missing skills"""
    
    # Create personalized gap analysis
    if missing_skills:
        skill_list = ", ".join(missing_skills[:5])
        gap_text = f"Your profile shows strong potential, but you're missing key skills: {skill_list}. Focus on acquiring these to become a competitive candidate for this role."
    else:
        gap_text = "Excellent match! Your skills align well with the job requirements. Continue building on your strengths and stay updated with industry trends."
    
    # Generate targeted suggestions
    suggestions = []
    courses = []
    projects = []
    
    # Categorize missing skills
    programming_langs = ["python", "java", "javascript", "typescript", "c++", "go", "rust", "ruby"]
    frameworks = ["react", "angular", "vue", "django", "flask", "spring", "nodejs", "express"]
    databases = ["sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch"]
    cloud_tools = ["aws", "azure", "gcp", "docker", "kubernetes", "terraform"]
    
    missing_lower = [s.lower() for s in missing_skills]
    
    has_programming = any(lang in " ".join(missing_lower) for lang in programming_langs)
    has_framework = any(fw in " ".join(missing_lower) for fw in frameworks)
    has_database = any(db in " ".join(missing_lower) for db in databases)
    has_cloud = any(tool in " ".join(missing_lower) for tool in cloud_tools)
    
    # Targeted suggestions
    if has_programming:
        suggestions.append("Start with online coding challenges on platforms like LeetCode or HackerRank to build programming proficiency")
        courses.append("Complete a comprehensive course on the required programming language (Coursera, Udemy, or freeCodeCamp)")
    
    if has_framework:
        suggestions.append("Build a full-stack project using the required framework to demonstrate hands-on experience")
        courses.append("Take an official framework tutorial or certification course")
        projects.append("Create a portfolio website or web application showcasing the framework")
    
    if has_database:
        suggestions.append("Learn database design principles and practice writing SQL queries")
        courses.append("Complete a database management course (e.g., 'Introduction to Databases' on Coursera)")
        projects.append("Build a data-driven application with proper database schema design")
    
    if has_cloud:
        suggestions.append("Get familiar with cloud console and deploy a simple application")
        courses.append("Pursue cloud certifications (AWS Certified Cloud Practitioner, Azure Fundamentals)")
        projects.append("Deploy your portfolio or project to a cloud platform with CI/CD")
    
    # Generic but useful suggestions
    if not suggestions:
        suggestions = [
            f"Focus on learning {missing_skills[0] if missing_skills else 'the required skills'} through hands-on projects",
            "Update your resume to highlight relevant technical skills in a dedicated section",
            "Contribute to open-source projects to gain practical experience",
            "Build a portfolio showcasing projects that use the missing skills"
        ]
    
    if not courses:
        courses = [
            "Search for courses on Coursera, Udemy, or edX for the required skills",
            "Check official documentation and tutorials for hands-on learning"
        ]
    
    if not projects:
        projects = [
            "Build a project that solves a real-world problem using the missing skills",
            "Recreate popular applications to understand architecture and best practices"
        ]
    
    return {
        "gap_analysis_text": gap_text,
        "suggestions": suggestions[:5],  # Limit to 5
        "recommended_courses": courses[:3],  # Limit to 3
        "recommended_projects": projects[:3]  # Limit to 3
    }

def run_match_analysis(jd_text: str, resume_text: str):
    """
    Fast match analysis with smart fallback:
    - Uses analyzer.compute_match_from_jd_resume (strict, section-aware)
    - Skips Groq API if not configured (faster)
    - Generates intelligent fallback suggestions based on missing skills
    """
    logger.info("Running match analysis...")
    
    # Check if Groq is available upfront to avoid unnecessary attempts
    client = get_groq_client()
    has_groq = client is not None
    
    # 1) Quick semantic similarity (skip embeddings if no Groq)
    semantic_sim = None
    if has_groq:
        try:
            emb_resp_jd = client.embeddings.create(input=jd_text[:2000])
            emb_resp_resume = client.embeddings.create(input=resume_text[:2000])
            jd_vec = emb_resp_jd.data[0].embedding
            resume_vec = emb_resp_resume.data[0].embedding
            dot = sum(a*b for a, b in zip(jd_vec, resume_vec))
            mag_a = math.sqrt(sum(a*a for a in jd_vec)) or 1.0
            mag_b = math.sqrt(sum(b*b for b in resume_vec)) or 1.0
            semantic_sim = max(0.0, min(1.0, dot / (mag_a * mag_b)))
            logger.info("Groq embeddings computed successfully")
        except Exception as e:
            logger.debug(f"Embeddings failed: {e}")
            semantic_sim = difflib.SequenceMatcher(None, jd_text or "", resume_text or "").ratio()
    else:
        # Fast local fallback
        semantic_sim = difflib.SequenceMatcher(None, jd_text or "", resume_text or "").ratio()
        logger.info("Using local similarity calculation (Groq not available)")

    # 2) Call strict analyzer
    try:
        result = analyzer.compute_match_from_jd_resume(jd_text or "", resume_text or "", semantic_sim=semantic_sim)
    except Exception as e:
        logger.error(f"Analyzer error: {e}")
        result = {
            "score": 0,
            "matched_skills": [],
            "missing_skills": [],
            "term_match_ratio": 0.0,
            "group_satisfaction_ratio": 0.0,
            "detailed": {"error": str(e)}
        }

    # 3) Generate intelligent suggestions
    missing_skills = result.get("missing_skills", [])
    
    if not has_groq:
        # Use smart fallback based on actual missing skills
        fallback_data = generate_smart_fallback(jd_text, resume_text, missing_skills)
        logger.info("Generated smart fallback suggestions")
        
        return {
            "score": result.get("score", 0),
            "matched_skills": result.get("matched_skills", []),
            "missing_skills": missing_skills,
            "detailed": result.get("detailed", {}),
            "gap_analysis_text": fallback_data["gap_analysis_text"],
            "suggestions": fallback_data["suggestions"],
            "recommended_courses": fallback_data["recommended_courses"],
            "recommended_projects": fallback_data["recommended_projects"],
            "term_match_ratio": result.get("term_match_ratio"),
            "group_satisfaction_ratio": result.get("group_satisfaction_ratio"),
            "semantic_similarity": semantic_sim
        }

    # 4) LLM augmentation (if Groq available)
    prompt = f"""
    JOB DESCRIPTION:
    {jd_text[:3000]}

    RESUME (skills extracted): {', '.join(result.get('detailed', {}).get('candidate_skills', [])[:200])}

    LOCAL_SCORE: {result.get('score')}
    MISSING: {', '.join(missing_skills[:40])}

    TASK:
    Provide JSON with:
      - gap_analysis_text (2-3 sentences analyzing the candidate's fit),
      - suggestions: [4-6 actionable tips],
      - recommended_courses: [2-3 specific courses],
      - recommended_projects: [2-3 project ideas]
    """

    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            model=MODEL_NAME,
            temperature=0.3,
            timeout=10.0  # Add timeout to prevent hanging
        )
        content = response.choices[0].message.content
        llm_data = extract_json_from_response(content)
        
        if llm_data:
            logger.info("LLM augmentation successful")
            merged = {
                "score": result.get("score", 0),
                "matched_skills": result.get("matched_skills", []),
                "missing_skills": missing_skills,
                "detailed": result.get("detailed", {}),
                "term_match_ratio": result.get("term_match_ratio"),
                "group_satisfaction_ratio": result.get("group_satisfaction_ratio"),
                "semantic_similarity": semantic_sim,
                **llm_data
            }
            return merged
        else:
            raise Exception("Failed to parse LLM response")
            
    except Exception as e:
        logger.warning(f"LLM augmentation failed: {e}")
        # Fallback to smart suggestions
        fallback_data = generate_smart_fallback(jd_text, resume_text, missing_skills)
        return {
            "score": result.get("score", 0),
            "matched_skills": result.get("matched_skills", []),
            "missing_skills": missing_skills,
            "detailed": result.get("detailed", {}),
            **fallback_data,
            "term_match_ratio": result.get("term_match_ratio"),
            "group_satisfaction_ratio": result.get("group_satisfaction_ratio"),
            "semantic_similarity": semantic_sim
        }

def run_chat_query(history: list, query: str) -> str:
    """Handles chatbot conversation using Groq. ALWAYS returns a string."""
    try:
        client = get_groq_client()
        if not client:
            return "I'm sorry, my AI brain is currently disconnected (GROQ_API_KEY not configured). To enable AI features, please run setup_env.ps1 and configure your API key."
            
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        if history:
            try:
                valid_history = []
                for msg in history:
                    if isinstance(msg, dict) and "role" in msg and "content" in msg:
                        valid_history.append(msg)
                messages.extend(valid_history[-10:])
            except Exception as hist_e:
                logger.warning(f"Failed to parse history: {hist_e}")
            
        messages.append({"role": "user", "content": query})
        
        logger.info(f"Sending Chat request: {query}")
        
        response = client.chat.completions.create(
            messages=messages,
            model=MODEL_NAME,
            temperature=0.7,
            timeout=10.0
        )
        
        reply = response.choices[0].message.content
        if not reply:
            return "I'm not sure what to say. Please try asking differently."
            
        return reply
        
    except Exception as e:
        logger.error(f"Chat Error details: {e}")
        return "I'm having trouble connecting to the server. Please try again later."
