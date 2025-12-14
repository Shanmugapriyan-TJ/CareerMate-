"""
Storage module for CareerMate analytics and projects data.
Simple JSON file storage - no database required.
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Any
import logging

logger = logging.getLogger("Storage")

DATA_DIR = "data"
ANALYTICS_FILE = os.path.join(DATA_DIR, "analytics.json")
PROJECTS_FILE = os.path.join(DATA_DIR, "projects.json")

def ensure_data_dir():
    """Create data directory if it doesn't exist"""
    os.makedirs(DATA_DIR, exist_ok=True)

def load_json_file(filepath: str) -> List[Dict]:
    """Load data from JSON file"""
    ensure_data_dir()
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading {filepath}: {e}")
        return []

def save_json_file(filepath: str, data: List[Dict]):
    """Save data to JSON file"""
    ensure_data_dir()
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving {filepath}: {e}")
        raise

def append_to_json_file(filepath: str, item: Dict):
    """Append a single item to JSON file"""
    data = load_json_file(filepath)
    data.append(item)
    save_json_file(filepath, data)

# Analytics storage functions
def save_analysis_result(analysis_data: Dict):
    """Store an analysis result for analytics"""
    item = {
        "timestamp": datetime.now().isoformat(),
        "score": analysis_data.get("score", 0),
        "matched_skills": analysis_data.get("matched_skills", []),
        "missing_skills": analysis_data.get("missing_skills", []),
        "job_category": extract_job_category(analysis_data.get("jd_text", "")),
    }
    append_to_json_file(ANALYTICS_FILE, item)
    logger.info(f"Stored analysis result with score {item['score']}")

def get_all_analytics() -> List[Dict]:
    """Retrieve all analytics data"""
    return load_json_file(ANALYTICS_FILE)

def extract_job_category(jd_text: str) -> str:
    """Extract job category from JD text using keywords"""
    jd_lower = jd_text.lower()
    
    categories = {
        "Full-Stack Developer": ["full-stack", "fullstack", "full stack"],
        "Frontend Developer": ["frontend", "front-end", "react", "angular", "vue"],
        "Backend Developer": ["backend", "back-end", "api", "server"],
        "Data Scientist": ["data scientist", "data science", "machine learning", "ml"],
        "DevOps Engineer": ["devops", "kubernetes", "docker", "ci/cd"],
        "Mobile Developer": ["mobile", "android", "ios", "react native"],
        "QA Engineer": ["qa", "quality assurance", "testing", "test automation"],
        "UI/UX Designer": ["ui/ux", "designer", "figma", "user experience"],
    }
    
    for category, keywords in categories.items():
        if any(keyword in jd_lower for keyword in keywords):
            return category
    
    return "Other"

# Project storage functions
def save_project(project_data: Dict) -> str:
    """Store a project and return its ID"""
    projects = load_json_file(PROJECTS_FILE)
    
    project_id = f"proj_{len(projects) + 1}_{int(datetime.now().timestamp())}"
    project = {
        "id": project_id,
        "created_at": datetime.now().isoformat(),
        **project_data
    }
    
    projects.append(project)
    save_json_file(PROJECTS_FILE, projects)
    logger.info(f"Stored project with ID {project_id}")
    
    return project_id

def get_all_projects() -> List[Dict]:
    """Retrieve all projects"""
    return load_json_file(PROJECTS_FILE)

def get_project_by_id(project_id: str) -> Dict:
    """Get a specific project by ID"""
    projects = load_json_file(PROJECTS_FILE)
    for project in projects:
        if project.get("id") == project_id:
            return project
    return None
