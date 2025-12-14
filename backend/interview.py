import logging
import json
from . import llm_client

logger = logging.getLogger("InterviewModule")

def generate_questions(role: str, experience_level: str) -> dict:
    """
    Generate interview questions based on role and experience level.
    Returns a dictionary with a list of questions.
    """
    client = llm_client.get_groq_client()
    if not client:
        logger.warning("Groq client unavailable, returning fallback questions")
        return {
            "questions": [
                f"Tell me about a challenging project you worked on as a {role}.",
                "How do you handle conflict in a team?",
                f"What are the key skills required for a {experience_level} {role}?",
                "Where do you see yourself in 5 years?",
                "Describe a time you failed and how you handled it."
            ]
        }

    prompt = f"""
    Generate 5 relevant technical and behavioral interview questions for a '{role}' position at '{experience_level}' level.
    
    Return ONLY a JSON object with a single key "questions" containing a list of 5 string questions.
    Do not include any markdown formatting or extra text.
    
    Example format:
    {{
        "questions": [
            "Question 1",
            "Question 2",
            ...
        ]
    }}
    """

    try:
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are an expert technical interviewer."},
                {"role": "user", "content": prompt}
            ],
            model=llm_client.MODEL_NAME,
            temperature=0.7,
            max_tokens=1024,
        )
        
        content = completion.choices[0].message.content
        data = llm_client.extract_json_from_response(content)
        
        if data and "questions" in data:
            return data
        else:
            logger.error("Failed to parse valid JSON from LLM response for questions")
            return {
                "questions": [
                    f"Can you explain the core responsibilities of a {role}?",
                    "What is your preferred tech stack and why?",
                    "How do you prioritize tasks under pressure?",
                    "Tell me about a technical challenge you overcame recently.",
                    "Do you have any questions for us?"
                ]
            }
            
    except Exception as e:
        logger.error(f"Error generating interview questions: {e}")
        return {
            "questions": [
                "Tell me about yourself.",
                "Why do you want this job?",
                "What are your greatest strengths?",
                "What are your greatest weaknesses?",
                "Describe a difficult work situation and what you did to overcome it."
            ]
        }

def evaluate_answer(question: str, answer: str) -> dict:
    """
    Evaluate a user's answer to an interview question.
    Returns a dictionary with score, feedback, and improvement tip.
    """
    client = llm_client.get_groq_client()
    if not client:
        return {
            "score": 70,
            "feedback": "Good attempt! Since the AI service is currently unavailable, I can't provide specific feedback, but your answer seems relevant.",
            "improvement_tip": "Try to use the STAR method (Situation, Task, Action, Result) to structure your answers."
        }
        
    prompt = f"""
    Evaluate the following interview answer for the question: "{question}"
    
    Answer: "{answer}"
    
    Provide a JSON response with:
    1. "score": An integer from 0 to 100 representing the quality of the answer.
    2. "feedback": A brief assessment of what was good and what was missing (max 2 sentences).
    3. "improvement_tip": One specific actionable tip to improve the answer.
    
    Return ONLY the JSON object.
    
    Example format:
    {{
        "score": 85,
        "feedback": "Strong answer that covers the main points...",
        "improvement_tip": "Mention specific metrics to quantify your impact."
    }}
    """
    
    try:
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful interview coach."},
                {"role": "user", "content": prompt}
            ],
            model=llm_client.MODEL_NAME,
            temperature=0.6,
            max_tokens=1024,
        )
        
        content = completion.choices[0].message.content
        data = llm_client.extract_json_from_response(content)
        
        if data and "score" in data:
            return data
        else:
            return {
                "score": 0,
                "feedback": "Could not generate evaluation.",
                "improvement_tip": "Please try again."
            }
            
    except Exception as e:
        logger.error(f"Error evaluating answer: {e}")
        return {
            "score": 0,
            "feedback": "Error processing evaluation.",
            "improvement_tip": "Please try again later."
        }
