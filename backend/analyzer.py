# backend/analyzer.py
"""
Strict, section-aware analyzer for CareerMate

- Uses a curated SKILL_DICTIONARY (extendable)
- Extracts resume skills only from explicit skill/tech sections
- Parses JD to extract required skill tokens from the same dictionary
- Matches using exact -> substring -> synonyms -> fuzzy (but only comparing dictionary entries)
- Returns score (0..100), matched/missing lists and debug ratios
"""

import re
import difflib
import math
from typing import List, Dict, Any, Optional

# ----------------------
# Curated skill dictionary (modify/extend as needed)
# ----------------------
SKILL_DICTIONARY = {
    # Core Languages
    "java", "core java", "python", "c", "c++", "c#", ".net", "javascript", "typescript",
    "html", "css", "sql", "ruby", "go", "rust", "php", "swift", "kotlin", "scala",
    "r", "matlab", "assembly", "perl", "bash", "shell", "powershell", "dart",
    
    # Web Frameworks & Libraries
    "react", "angular", "vue", "vue.js", "next.js", "node", "nodejs", "express",
    "spring", "spring boot", "django", "flask", "fastapi", "ruby on rails", "rails",
    "laravel", "asp.net", "jquery", "bootstrap", "tailwind",
    
    # Databases
    "mysql", "postgresql", "postgres", "mongodb", "redis", "cassandra", "elasticsearch",
    "oracle", "mssql", "sqlite", "dynamodb", "firebase", "mariadb", "jpa", "hibernate",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s", "terraform",
    "jenkins", "ansible", "circleci", "gitlab", "bitbucket", "linux", "unix",
    
    # Tools & Concepts
    "git", "github", "rest", "rest api", "graphql", "soap", "agile", "scrum",
    "jira", "confluence", "postman", "swagger", "ci/cd", "microservices",
    "data structures", "algorithms", "oop", "object oriented programming", "system design",
    "nlp", "machine learning", "deep learning", "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch"
}

# synonyms map to expand matching within dictionary
SYNONYMS = {
    "rest api": ["rest", "restful api", "restful apis", "restful"],
    "spring boot": ["springboot", "spring-boot"],
    "node": ["nodejs", "node.js"],
    "postgres": ["postgresql"],
    "oop": ["object oriented programming", "object-oriented programming", "oops"],
    "aws": ["amazon web services", "amazon web service"],
    "sql": ["mysql", "postgresql"]
}

# --- Normalizers ---
def norm(s: str) -> str:
    if not s:
        return ""
    s = s.lower().strip()
    s = re.sub(r'[^a-z0-9\+\.\#\-\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

# Build reverse synonym lookup for quick matching
def build_syn_map():
    sm = {}
    for key, vals in SYNONYMS.items():
        key_n = norm(key)
        sm.setdefault(key_n, set()).add(key_n)
        for v in vals:
            sm.setdefault(norm(v), set()).add(key_n)
            sm[key_n].add(norm(v))
    return sm

SYN_MAP = build_syn_map()

# ----------------------
# Resume skill extraction: section-aware
# ----------------------
SKILL_SECTION_KEYWORDS = [
    "skills", "technical skills", "tech stack", "technologies", "tools",
    "languages", "frameworks", "knowledge", "expertise", "technical",
    "skills & tools", "skills:"
]

def extract_skills_from_resume_text(resume_text: str) -> List[str]:
    """
    Find likely 'skills' sections and only extract dictionary-matched skills from those sections.
    If no clear section is found, fallback to scanning the top part of the resume (first 40 lines)
    but still only return dictionary matches.
    """
    if not resume_text:
        return []

    text = resume_text.replace('\r', '\n')
    lines = [ln.strip() for ln in text.split('\n') if ln.strip()]
    lower_lines = [ln.lower() for ln in lines]

    # 1) find indexes of likely skill sections
    skill_blocks = []
    for idx, ln in enumerate(lower_lines):
        for kw in SKILL_SECTION_KEYWORDS:
            if kw in ln:
                # collect a block: current line + next up to 8 lines (typical skill lists)
                start = idx
                end = min(len(lines), idx + 9)
                block = " ".join(lines[start:end])
                skill_blocks.append(block)
                break

    # 2) if none found, fallback to first 40 lines (header area)
    if not skill_blocks:
        sample = " ".join(lines[:40])
        skill_blocks.append(sample)

    found = set()
    # check each dictionary skill and synonyms presence in skill_blocks
    for block in skill_blocks:
        b = norm(block)
        for skill in SKILL_DICTIONARY:
            kn = norm(skill)
            # exact word boundary search
            if re.search(r'\b' + re.escape(kn) + r'\b', b):
                found.add(kn)
                continue
            # synonyms
            if kn in SYN_MAP:
                for syn in SYN_MAP[kn]:
                    if re.search(r'\b' + re.escape(syn) + r'\b', b):
                        found.add(kn)
                        break
        # also check synonyms keys not present as main keys
        for syn_key, mapped in SYN_MAP.items():
            if re.search(r'\b' + re.escape(syn_key) + r'\b', b):
                for mapped_skill in mapped:
                    if mapped_skill in SKILL_DICTIONARY:
                        found.add(mapped_skill)

    return sorted(found)

# ----------------------
# JD parsing: extract required skill tokens using the same dictionary
# ----------------------
def extract_skills_from_jd(jd_text: str) -> List[str]:
    """
    From JD text, extract required skills by searching the skill dictionary and synonyms.
    """
    if not jd_text:
        return []
    txt = norm(jd_text)
    found = set()
    for skill in SKILL_DICTIONARY:
        kn = norm(skill)
        if re.search(r'\b' + re.escape(kn) + r'\b', txt):
            found.add(kn)
            continue
        # synonyms lookup
        if kn in SYN_MAP:
            for syn in SYN_MAP[kn]:
                if re.search(r'\b' + re.escape(syn) + r'\b', txt):
                    found.add(kn)
                    break
    # as extra, check common multi-word tokens like "spring boot" or "rest api"
    # (already in dictionary ideally)
    return sorted(found)

# ----------------------
# Matching rules but restricted to dictionary terms
# ----------------------
def are_dict_terms_matching(req_term: str, resume_term: str) -> bool:
    """
    Match normalized dictionary skill terms using exact/substr/fuzzy.
    Both req_term and resume_term should already be normalized and present in dictionary form.
    """
    if not req_term or not resume_term:
        return False
    req = norm(req_term)
    res = norm(resume_term)
    if req == res:
        return True
    # substring safe check
    if len(req) > 2 and len(res) > 2:
        if req in res or res in req:
            return True
    # synonyms mapping: if either maps to same canonical entry
    if req in SYN_MAP and res in SYN_MAP and (SYN_MAP[req] & SYN_MAP[res]):
        return True
    # fuzzy threshold
    ratio = difflib.SequenceMatcher(None, req, res).ratio()
    if ratio >= 0.80:
        return True
    return False

# ----------------------
# Scoring helpers
# ----------------------
def safe_ratio(a: int, b: int) -> float:
    if b <= 0:
        return 0.0
    return float(a) / float(b)

def compute_score_blend(term_ratio: float, group_ratio: float, semantic_sim: Optional[float] = None) -> int:
    # weights; we favor term & group; semantic optional
    w_term = 0.45
    w_group = 0.35
    w_sem = 0.20 if semantic_sim is not None else 0.0
    # if semantic not present, renormalize weights for term/group
    if semantic_sim is None:
        total = w_term + w_group
        w_term = w_term / total
        w_group = w_group / total
    combined = (w_term * term_ratio) + (w_group * group_ratio) + (w_sem * (semantic_sim or 0.0))
    # small smoothing toward 0.5 to avoid exact 0/1 when data tiny
    smoothing = 0.02
    combined = (1 - smoothing) * combined + smoothing * 0.5
    return int(round(max(0.0, min(1.0, combined)) * 100))

# ----------------------
# Public API: compute_match_from_jd_resume (strict)
# ----------------------
def compute_match_from_jd_resume(jd_text: str, resume_text: str, semantic_sim: Optional[float] = None) -> Dict[str, Any]:
    """
    Strict analyzer pipeline:
    - Extract required skills from JD using dictionary
    - Extract candidate skills from resume using section-aware extractor (dictionary-only)
    - Match and compute ratios and blended score
    Returns:
      - score (int 0..100)
      - matched_skills (list)
      - missing_skills (list)
      - term_match_ratio (float)
      - group_satisfaction_ratio (float) -> for strict dictionary this mirrors term ratio
      - detailed (debug)
    """
    jd_text = jd_text or ""
    resume_text = resume_text or ""

    required_skills = extract_skills_from_jd(jd_text)
    candidate_skills = extract_skills_from_resume_text(resume_text)

    # If JD found no skills via dictionary, attempt a light fallback: look for dictionary terms loosely
    if not required_skills:
        required_skills = extract_skills_from_jd(jd_text)  # same call; kept for clarity

    matched = []
    missing = []
    for req in required_skills:
        matched_flag = False
        for cand in candidate_skills:
            if are_dict_terms_matching(req, cand):
                matched_flag = True
                break
        if matched_flag:
            matched.append(req)
        else:
            missing.append(req)

    term_ratio = safe_ratio(len(matched), max(1, len(required_skills)))
    # For strict dictionary approach group_ratio approximates term_ratio (no complex AND/OR groups)
    group_ratio = term_ratio

    score = compute_score_blend(term_ratio, group_ratio, semantic_sim)

    return {
        "score": score,
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "term_match_ratio": term_ratio,
        "group_satisfaction_ratio": group_ratio,
        "detailed": {
            "required_skills_count": len(required_skills),
            "candidate_skills_count": len(candidate_skills),
            "required_skills": required_skills,
            "candidate_skills": candidate_skills
        }
    }
