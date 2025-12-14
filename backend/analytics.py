"""
Analytics module for CareerMate.
Provides aggregate statistics for teachers and universities.
"""
from typing import Dict, List
from collections import Counter
from . import storage
import logging

logger = logging.getLogger("Analytics")

def get_aggregate_stats() -> Dict:
    """Get aggregate statistics from all analyses"""
    analytics_data = storage.get_all_analytics()
    
    if not analytics_data:
        return {
            "total_analyses": 0,
            "average_score": 0,
            "top_missing_skills": [],
            "job_categories": {},
            "score_distribution": {
                "excellent": 0,  # 80-100
                "good": 0,       # 60-79
                "fair": 0,       # 40-59
                "poor": 0        # 0-39
            }
        }
    
    # Calculate basic stats
    total = len(analytics_data)
    scores = [item["score"] for item in analytics_data]
    avg_score = sum(scores) / total if total > 0 else 0
    
    # Collect all missing skills
    all_missing = []
    for item in analytics_data:
        all_missing.extend(item.get("missing_skills", []))
    
    # Count skill frequency
    skill_counter = Counter(all_missing)
    top_missing = [
        {"skill": skill, "count": count, "percentage": round(count / total * 100, 1)}
        for skill, count in skill_counter.most_common(10)
    ]
    
    # Job category distribution
    categories = [item.get("job_category", "Other") for item in analytics_data]
    category_counter = Counter(categories)
    job_categories = {
        category: {
            "count": count,
            "percentage": round(count / total * 100, 1)
        }
        for category, count in category_counter.items()
    }
    
    # Score distribution
    score_dist = {
        "excellent": len([s for s in scores if s >= 80]),
        "good": len([s for s in scores if 60 <= s < 80]),
        "fair": len([s for s in scores if 40 <= s < 60]),
        "poor": len([s for s in scores if s < 40])
    }
    
    return {
        "total_analyses": total,
        "average_score": round(avg_score, 1),
        "top_missing_skills": top_missing,
        "job_categories": job_categories,
        "score_distribution": score_dist,
        "recent_analyses": analytics_data[-10:][::-1]  # Last 10, newest first
    }

def get_skill_trends() -> Dict:
    """Get trending skills over time"""
    analytics_data = storage.get_all_analytics()
    
    # Group by month
    from datetime import datetime
    monthly_data = {}
    
    for item in analytics_data:
        try:
            date = datetime.fromisoformat(item["timestamp"])
            month_key = date.strftime("%Y-%m")
            
            if month_key not in monthly_data:
                monthly_data[month_key] = {
                    "matched": [],
                    "missing": []
                }
            
            monthly_data[month_key]["matched"].extend(item.get("matched_skills", []))
            monthly_data[month_key]["missing"].extend(item.get("missing_skills", []))
        except:
            continue
    
    # Calculate top skills per month
    trends = {}
    for month, data in monthly_data.items():
        matched_counter = Counter(data["matched"])
        missing_counter = Counter(data["missing"])
        
        trends[month] = {
            "top_matched": [{"skill": s, "count": c} for s, c in matched_counter.most_common(5)],
            "top_missing": [{"skill": s, "count": c} for s, c in missing_counter.most_common(5)]
        }
    
    return trends

def store_analysis(jd_text: str, analysis_result: Dict):
    """Store analysis result for future analytics"""
    try:
        storage.save_analysis_result({
            "jd_text": jd_text,
            **analysis_result
        })
        logger.info("Analysis stored successfully")
    except Exception as e:
        logger.error(f"Failed to store analysis: {e}")
        # Don't raise - storing analytics shouldn't break the main flow
