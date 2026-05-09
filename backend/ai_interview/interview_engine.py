"""
AI Interview Engine - API Integration Module
Provides functions for web API to use the full AI interview system
"""
import os
import sys
import re
from typing import List, Dict, Any
from openai import OpenAI

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("⚠️ WARNING: OPENAI_API_KEY not set. Using fallback question generation.")
    client = None
else:
    client = OpenAI(api_key=api_key)

def generate_ai_questions(resume_text: str, job_role: str) -> List[str]:
    """
    Generate interview questions using OpenAI based on resume content
    
    Args:
        resume_text: Full resume text
        job_role: Target job role
        
    Returns:
        List of interview questions (Easy, Medium, Hard)
    """
    if not client:
        # Fallback to basic question generation
        try:
            from .app import build_questions
        except ImportError:
            from app import build_questions
        return build_questions(job_role, resume_text)
    
    try:
        prompt = f"""
You are an expert technical interviewer. 

Job Role: {job_role}
Resume Analysis: Based on the following resume

Generate interview questions in THREE difficulty levels:
- 3 EASY questions (fundamental concepts, basic knowledge)
- 3 MEDIUM questions (practical experience, problem-solving)
- 3 HARD questions (advanced concepts, system design, optimization)

Focus on:
1. Technical skills mentioned in resume
2. Projects and experience
3. Role-specific competencies
4. Problem-solving abilities

Return questions in this EXACT format:

[EASY]
1. [Question]
2. [Question]
3. [Question]

[MEDIUM]
1. [Question]
2. [Question]
3. [Question]

[HARD]
1. [Question]
2. [Question]
3. [Question]

Resume:
{resume_text[:2000]}
"""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert technical interviewer specializing in assessing candidates based on their experience and job role."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        questions_text = response.choices[0].message.content.strip()
        
        # Parse questions from response
        questions = []
        current_difficulty = None
        
        for line in questions_text.split("\n"):
            line = line.strip()
            
            # Check for difficulty markers
            if "[EASY]" in line.upper():
                current_difficulty = "EASY"
            elif "[MEDIUM]" in line.upper():
                current_difficulty = "MEDIUM"
            elif "[HARD]" in line.upper():
                current_difficulty = "HARD"
            # Extract questions (lines starting with numbers)
            elif line and current_difficulty:
                # Remove numbering (1., 2., etc)
                cleaned = re.sub(r'^\d+\.\s*', '', line)
                if cleaned and len(cleaned) > 10:  # Valid question
                    questions.append(cleaned)
        
        # Add behavioral questions
        behavioral = [
            f"Tell me about yourself and why you're interested in the {job_role} role.",
            "Describe a challenging project you worked on and how you handled it.",
            "Where do you see yourself in the next 2-3 years?",
            "What's your approach to learning new technologies?",
        ]
        questions.extend(behavioral)
        
        print(f"✅ Generated {len(questions)} AI-powered questions")
        return questions if questions else fallback_questions(job_role, resume_text)
        
    except Exception as e:
        print(f"⚠️ OpenAI question generation failed: {e}")
        try:
            from .app import build_questions
        except ImportError:
            from app import build_questions
        return build_questions(job_role, resume_text)


def fallback_questions(job_role: str, resume_text: str) -> List[str]:
    """Fallback to rule-based questions if OpenAI fails"""
    try:
        from .app import build_questions
    except ImportError:
        from app import build_questions
    return build_questions(job_role, resume_text)


def evaluate_answer(question: str, answer: str, job_role: str = None) -> Dict[str, Any]:
    """
    Evaluate a candidate's answer using OpenAI
    
    Args:
        question: Interview question
        answer: Candidate's answer
        job_role: Optional job role context
        
    Returns:
        Dict with score, feedback, strengths, improvements
    """
    if not client:
        # Basic evaluation without AI
        word_count = len(answer.split())
        score = min(100, max(0, (word_count / 50) * 100))
        return {
            "score": score,
            "feedback": "Good answer. Consider providing more specific examples.",
            "strengths": ["Clear communication"],
            "improvements": ["Add more technical details", "Provide specific examples"]
        }
    
    try:
        prompt = f"""
You are an expert technical interviewer evaluating a candidate's answer.

Job Role: {job_role or 'General'}
Question: {question}
Candidate's Answer: {answer}

Evaluate the answer on:
1. Relevance (does it answer the question?)
2. Technical accuracy
3. Depth of understanding
4. Communication clarity
5. Practical examples

Provide:
- Score (0-100)
- Brief feedback (2-3 sentences)
- Key strengths (2 points)
- Areas to improve (2 points)

Format your response as JSON:
{{
    "score": 75,
    "feedback": "Your response demonstrates...",
    "strengths": ["Point 1", "Point 2"],
    "improvements": ["Point 1", "Point 2"]
}}
"""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a fair and constructive technical interviewer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=500
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Try to parse JSON
        import json
        # Extract JSON from markdown code blocks if present
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0]
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0]
        
        result = json.loads(result_text)
        return result
        
    except Exception as e:
        print(f"⚠️ OpenAI evaluation failed: {e}")
        # Fallback evaluation
        word_count = len(answer.split())
        score = min(100, max(30, (word_count / 50) * 100))
        return {
            "score": score,
            "feedback": "Your answer addresses the question. Consider adding more specific examples and technical details.",
            "strengths": ["Answered the question", "Clear communication"],
            "improvements": ["Provide specific examples", "Add more technical depth"]
        }


def calculate_interview_scores(answers: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calculate overall interview scores based on answers
    
    Args:
        answers: List of answer dicts with scores
        
    Returns:
        Dict with overall_score, technical_score, communication_score, etc.
    """
    if not answers:
        return {
            "overall_score": 0,
            "technical_score": 0,
            "communication_score": 0,
            "confidence_score": 0
        }
    
    # Calculate scores
    total_score = sum(a.get('score', 0) for a in answers)
    avg_score = total_score / len(answers)
    
    # Estimate component scores
    word_counts = [len(a.get('answer', '').split()) for a in answers]
    avg_words = sum(word_counts) / len(word_counts) if word_counts else 0
    
    communication_score = min(100, (avg_words / 30) * 100)
    technical_score = avg_score
    confidence_score = min(100, avg_score + 5) if avg_words > 20 else avg_score - 10
    
    return {
        "overall_score": round(avg_score, 2),
        "technical_score": round(technical_score, 2),
        "communication_score": round(communication_score, 2),
        "confidence_score": round(max(0, confidence_score), 2)
    }


def generate_interview_report(answers: List[Dict[str, Any]], job_role: str) -> Dict[str, Any]:
    """
    Generate comprehensive interview report
    
    Args:
        answers: List of Q&A with evaluations
        job_role: Job role interviewed for
        
    Returns:
        Complete interview report
    """
    scores = calculate_interview_scores(answers)
    
    # Collect all strengths and improvements
    all_strengths = []
    all_improvements = []
    
    for ans in answers:
        if 'evaluation' in ans:
            eval_data = ans['evaluation']
            all_strengths.extend(eval_data.get('strengths', []))
            all_improvements.extend(eval_data.get('improvements', []))
    
    # Deduplicate
    unique_strengths = list(set(all_strengths))[:5]
    unique_improvements = list(set(all_improvements))[:5]
    
    # Generate overall feedback
    if scores['overall_score'] >= 80:
        overall_feedback = f"Excellent performance! You demonstrated strong {job_role} skills and clear communication."
    elif scores['overall_score'] >= 60:
        overall_feedback = f"Good performance! You showed solid understanding of {job_role} concepts with room to grow."
    else:
        overall_feedback = f"Your interview shows potential. Focus on strengthening your {job_role} fundamentals and communication."
    
    return {
        "scores": scores,
        "overall_feedback": overall_feedback,
        "key_strengths": unique_strengths or ["Completed the interview", "Showed enthusiasm"],
        "improvement_areas": unique_improvements or ["Practice more technical questions", "Provide specific examples"],
        "total_questions": len(answers),
        "answered_questions": len([a for a in answers if a.get('answer')])
    }
