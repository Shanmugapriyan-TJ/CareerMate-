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
        gap_text = f"Your profile shows strong foundational skills, but you're missing several critical requirements for this role: {skill_list}. These skills are essential for the position and should be your immediate focus. With dedicated effort over the next 2-3 months, you can significantly strengthen your candidacy."
    else:
        gap_text = "Excellent match! Your skills align very well with the job requirements. Consider deepening your expertise in your strongest areas and staying current with emerging trends in your field. You're well-positioned to be a strong candidate for this role."
    
    # Generate targeted suggestions
    suggestions = []
    courses = []
    projects = []
    
    # Categorize missing skills with specific recommendations
    missing_lower = " ".join([s.lower() for s in missing_skills])
    
    # Java/Spring Boot specific
    if any(word in missing_lower for word in ["spring", "spring boot", "rest api", "rest"]):
        suggestions.extend([
            "Complete the official Spring Boot Getting Started guides at spring.io/guides - build at least 3 different REST APIs",
            "Study REST API design best practices: HTTP methods, status codes, versioning, and HATEOAS principles",
            "Build a production-ready Spring Boot application with proper exception handling, logging, and testing"
        ])
        courses.extend([
            "Spring & Hibernate for Beginners (includes Spring Boot) by Chad Darby - Udemy, 45 hours, highly rated",
            "RESTful Web Services, Java, Spring Boot, Spring MVC and JPA by Sergey Kargopolov - Udemy, 18 hours",
            "Master Microservices with Spring Boot and Spring Cloud by  in28Minutes - Udemy, 22 hours with hands-on projects"
        ])
        projects.extend([
            "Task Management REST API (Spring Boot + PostgreSQL + JWT authentication + Docker + Swagger documentation)",
            "E-commerce Backend (Spring Boot + MySQL + Spring Security + Payment gateway integration + Redis caching)",
            "Blog Platform with Microservices (Spring Boot services + Spring Cloud + RabbitMQ + Kubernetes deployment)"
        ])
    
    # Python/Django/Flask
    elif any(word in missing_lower for word in ["python", "django", "flask", "fastapi"]):
        suggestions.extend([
            "Master Python fundamentals through LeetCode problems - solve 50 easy and 30 medium problems",
            "Build 3 complete web applications with Django or Flask, deploying each to production (Heroku/AWS)",
            "Learn Django REST Framework for building APIs - create at least 2 API-based projects"
        ])
        courses.extend([
            "Python and Django Full Stack Web Developer Bootcamp by Jose Portilla - Udemy, 32 hours",
            "REST APIs with Flask and Python by Jose Salvatierra - Udemy, 17 hours with authentication",
            "FastAPI - The Complete Course 2024 (Beginner + Advanced) by Eric Roby - Udemy, 19 hours"
        ])
        projects.extend([
            "Social Media Platform (Django + PostgreSQL + Redis + Celery + WebSockets for real-time features)",
            "REST API for Inventory Management (Flask/FastAPI + MySQL + JWT + Docker + comprehensive testing)",
            "Machine Learning Model API (FastAPI + scikit-learn + model versioning + monitoring dashboard)"
        ])
    
    # JavaScript/React/Node
    elif any(word in missing_lower for word in ["react", "javascript", "nodejs", "node.js", "typescript"]):
        suggestions.extend([
            "Master ES6+ JavaScript features and asynchronous programming (Promises, async/await)",
            "Build 3 React applications with hooks, context API, and proper state management (Redux or Zustand)",
            "Create a full-stack application with Node.js backend and React frontend, deploy to Vercel/Netlify + Heroku"
        ])
        courses.extend([
            "React - The Complete Guide 2024 by Maximilian Schwarzmüller - Udemy, 48 hours, includes hooks and Redux",
            "The Complete Node.js Developer Course by Andrew Mead - Udemy, 35 hours with MongoDB and REST APIs",
            "TypeScript: The Complete Developer's Guide by Stephen Grider - Udemy, 25 hours"
        ])
        projects.extend([
            "Full-stack Task Manager (React + TypeScript + Node.js + Express + MongoDB + JWT authentication)",
            "Real-time Chat Application (React + Socket.io + Node.js + Redis pub/sub + file sharing)",
            "E-commerce Store (Next.js + Stripe payments + headless CMS + cart management + admin dashboard)"
        ])
    
    # Cloud (AWS/Azure/GCP)
    elif any(word in missing_lower for word in ["aws", "azure", "gcp", "cloud"]):
        suggestions.extend([
            "Get AWS Certified Cloud Practitioner certification ($100 exam fee, validates foundational knowledge)",
            "Deploy 3 applications to AWS using EC2, S3, and RDS - learn CloudFormation or Terraform for infrastructure as code",
            "Set up CI/CD pipeline using AWS CodePipeline or GitHub Actions with automated deployments"
        ])
        courses.extend([
            "Ultimate AWS Certified Cloud Practitioner CLF-C02 by Stephane Maarek - Udemy, 14 hours + practice exams",
            "AWS Certified Solutions Architect Associate SAA-C03 by Stephane Maarek - Udemy, 27 hours comprehensive",
            "Learn DevOps: CI/CD with Jenkins using Pipelines by Tao W - Udemy, 11 hours hands-on"
        ])
        projects.extend([
            "Deploy 3-Tier Web Application on AWS (EC2 + RDS + S3 + CloudFront CDN + Auto Scaling + Load Balancer)",
            "Serverless REST API (AWS Lambda + API Gateway + DynamoDB + Cognito authentication + CloudWatch monitoring)",
            "Containerized Microservices (ECS/EKS + Docker + ECR + automated CI/CD with CodePipeline)"
        ])
    
    # Docker/Kubernetes
    elif any(word in missing_lower for word in ["docker", "kubernetes", "k8s", "container"]):
        suggestions.extend([
            "Containerize 3 different applications with Docker - write optimized Dockerfiles and docker-compose configurations",
            "Deploy a multi-container application to Kubernetes - learn pods, services, deployments, and ingress",
            "Get Certified Kubernetes Administrator (CKA) certification to prove your expertise ($395 exam)"
        ])
        courses.extend([
            "Docker and Kubernetes: The Complete Guide by Stephen Grider - Udemy, 22 hours with real projects",
            "Kubernetes for the Absolute Beginners by Mumshad Mannambeth - Udemy, 6 hours hands-on labs",
            "Certified Kubernetes Administrator (CKA) with Practice Tests by Mumshad Mannambeth - Udemy, 13 hours"
        ])
        projects.extend([
            "Deploy Microservices App (Docker Compose locally + Kubernetes cluster + Helm charts + monitoring with Prometheus)",
            "CI/CD Pipeline with Containers (Jenkins + Docker + Kubernetes + automated testing + rolling updates)",
            "Service Mesh Implementation (Kubernetes + Istio + observability + traffic management + security policies)"
        ])
    
    # Database
    elif any(word in missing_lower for word in ["sql", "mysql", "postgresql", "mongodb", "database"]):
        suggestions.extend([
            "Master SQL fundamentals - practice complex queries, joins, subqueries, and window functions on LeetCode SQL",
            "Design and normalize 3 different database schemas for real applications - understand 1NF, 2NF, 3NF",
            "Learn database optimization - indexing strategies, query performance tuning, and EXPLAIN plans"
        ])
        courses.extend([
            "The Complete SQL Bootcamp by Jose Portilla - Udemy, 9 hours covering PostgreSQL",
            "MySQL, SQL and Stored Procedures from Beginner to Advanced by John Purcell - Udemy, 18 hours",
            "MongoDB - The Complete Developer's Guide 2024 by Maximilian Schwarzmüller - Udemy, 18 hours"
        ])
        projects.extend([
            "Database-Driven Application (Complex schema + transactions + stored procedures + performance optimization with indexes)",
            "Data Analytics Dashboard (PostgreSQL + complex SQL queries + aggregations + visualization with Chart.js/D3)",
            "Multi-tenant SaaS Database (MySQL + row-level security + query optimization + automated backups + replication)"
        ])
    
    # Generic fallback for other skills
    if not suggestions:
        top_skills = missing_skills[:3] if len(missing_skills) >= 3 else missing_skills
        suggestions = [
            f"Create a structured learning plan for {', '.join(top_skills)} - allocate 2 hours daily for 60 days",
            f"Build 2-3 portfolio projects specifically demonstrating {top_skills[0]} proficiency with clean code and documentation",
            "Join relevant online communities (Reddit, Discord, Stack Overflow) and answer questions to solidify your learning",
            "Contribute to open-source projects that use these technologies - search GitHub for 'good first issue' tags",
            "Update your resume with a dedicated 'Technical Skills' section highlighting your new competencies once you build projects"
        ]
    
    if not courses:
        courses = [
            "Search Udemy, Coursera, or Pluralsight for highly-rated courses on your missing skills (look for 4.5+ stars, 10k+ students)",
            "Follow official documentation and tutorials provided by the technology maintainers (e.g., Spring.io, React.dev)",
            "Consider free resources: freeCodeCamp, The Odin Project, or YouTube channels like Traversy Media, Academind"
        ]
    
    if not projects:
        projects = [
            f"Build a production-ready application using {missing_skills[0] if missing_skills else 'the required stack'} with proper error handling, logging, and testing",
            "Create a microservices architecture project demonstrating scalability and DevOps practices",
            "Develop a full-stack application solving a real problem in your domain of interest - deploy it and add to your portfolio"
        ]
    
    return {
        "gap_analysis_text": gap_text,
        "suggestions": suggestions[:6],  # Limit to 6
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
You are a Senior Technical Recruiter analyzing a candidate's fit for a role.

JOB DESCRIPTION:
{jd_text[:3000]}

CANDIDATE'S RESUME SKILLS:
{', '.join(result.get('detailed', {}).get('candidate_skills', [])[:200])}

MATCH SCORE: {result.get('score')}%
MISSING CRITICAL SKILLS: {', '.join(missing_skills[:40])}

TASK: Provide a detailed, actionable analysis in JSON format with these fields:

1. "gap_analysis_text": A 3-4 sentence analysis that:
   - Starts with candidate's strengths (what skills they HAVE that match)
   - Identifies the TOP 3-5 most critical missing skills for THIS specific role
   - Explains WHY these skills matter for the role
   - Gives an honest assessment of their candidacy strength

2. "suggestions": Array of 5-6 SPECIFIC, actionable steps like:
   - "Complete the official Spring Boot tutorial at spring.io/guides and build 2 REST APIs"
   - "Earn AWS Certified Cloud Practitioner certification ($100, 90 mins exam)"
   - "Contribute to 3 open-source Spring projects on GitHub (search: 'spring boot good first issue')"
   NOT generic like "Learn the framework" or "Build projects"

3. "recommended_courses": Array of 3 REAL courses with platforms and specifics:
   - "Spring & Hibernate for Beginners by Chad Darby (Udemy, 45 hours, $19.99 on sale)"
   - "AWS Certified Solutions Architect - Associate 2024 (Udemy, 27 hours, includes 6 practice exams)"
   - "RESTful Web Services with Spring Boot (LinkedIn Learning, 2.5 hours)"
   Include platform names, durations, and approximate costs where relevant.

4. "recommended_projects": Array of 3 CONCRETE project ideas with tech stacks:
   - "Build a Task Management REST API (Spring Boot + PostgreSQL + JWT auth + Docker deployment)"
   - "Full-stack E-commerce Platform (React frontend + Spring Boot backend + Stripe payments + AWS S3 for images)"
   - "Microservices Blog System (Spring Boot services + RabbitMQ + Redis caching + Kubernetes orchestration)"

CRITICAL RULES:
- Be SPECIFIC with course names, platforms, costs
- Give CONCRETE project ideas with exact technologies
- Reference actual platforms (Udemy, Coursera, Pluralsight, freeCodeCamp, etc.)
- Make suggestions IMMEDIATELY actionable
- Focus on the MOST important gaps, not everything
- Match the depth of learning to the candidate's current level

Output ONLY the JSON object, nothing else:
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
