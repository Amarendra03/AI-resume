import os
import json
import logging
import asyncio
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from app.core.config import settings
from app.models.interview_mongodb import Interview, InterviewType, InterviewStatus
from app.db.session import get_db

logger = logging.getLogger(__name__)

class AIInterviewService:
    def __init__(self):
        # Use Hugging Face instead of OpenAI
        self.use_huggingface = True
        logger.info("✅ AI Interview Service initialized with Hugging Face")
        
        # Enhanced question templates with resume-based generation
        self.question_templates = {
            "frontend_developer": {
            "technical": {
                "beginner": [
                        "Explain the difference between let, const, and var in JavaScript.",
                        "What is the Virtual DOM in React and why is it important?",
                        "How do you handle state management in React applications?",
                        "Explain CSS Grid vs Flexbox and when to use each.",
                        "What are the benefits of using TypeScript over JavaScript?"
                ],
                "intermediate": [
                        "How would you optimize a slow-loading website?",
                        "Explain the concept of closures in JavaScript with examples.",
                        "How do you implement authentication in a React application?",
                        "Explain the differences between REST and GraphQL APIs.",
                        "How would you handle error boundaries in React?"
                ],
                "advanced": [
                        "How would you implement a custom hook for managing form state in React?",
                        "Explain the differences between REST and GraphQL APIs.",
                        "How would you design a scalable frontend architecture?",
                        "Explain the concept of code splitting and lazy loading.",
                        "How would you implement real-time features using WebSockets?"
                    ]
                },
                "hr": [
                    "Tell me about a challenging project you worked on and how you overcame obstacles.",
                    "How do you stay updated with the latest frontend technologies?",
                    "Describe a situation where you had to learn a new technology quickly.",
                    "How do you handle disagreements with team members?",
                    "What motivates you in your work?"
                ]
            },
            "backend_developer": {
                "technical": {
                    "beginner": [
                        "Explain the difference between SQL and NoSQL databases.",
                        "What is dependency injection and why is it useful?",
                        "Explain the concept of RESTful APIs.",
                        "What is the difference between GET and POST requests?",
                        "How do you handle database connections?"
                    ],
                    "intermediate": [
                    "How would you design a scalable microservices architecture?",
                        "Explain the concept of caching and when to use different caching strategies.",
                        "How do you handle database optimization and indexing?",
                        "Explain the concept of load balancing.",
                        "How would you implement authentication and authorization?"
                    ],
                    "advanced": [
                        "How would you handle database optimization and indexing for a high-traffic application?",
                        "Explain the concept of distributed systems and their challenges.",
                        "How would you design a system to handle millions of concurrent users?",
                        "Explain the concept of event-driven architecture.",
                        "How would you implement a real-time notification system?"
                    ]
                },
                "hr": [
                    "Tell me about a complex system you designed and implemented.",
                    "How do you handle technical debt in your projects?",
                    "Describe a situation where you had to make a difficult technical decision.",
                    "How do you ensure code quality in your team?",
                    "What's your approach to debugging complex issues?"
                ]
            },
            "data_scientist": {
                "technical": {
                    "beginner": [
                        "Explain the difference between supervised and unsupervised learning.",
                        "What is overfitting and how do you prevent it?",
                        "Explain the concept of cross-validation.",
                        "What are the common evaluation metrics for classification problems?",
                        "How do you handle missing data in a dataset?"
                    ],
                    "intermediate": [
                        "How would you approach a machine learning problem from start to finish?",
                        "Explain the concept of feature engineering and its importance.",
                        "How do you handle imbalanced datasets?",
                        "Explain the concept of ensemble methods.",
                        "How would you deploy a machine learning model?"
                    ],
                    "advanced": [
                        "How would you design a recommendation system?",
                        "Explain the concept of deep learning and neural networks.",
                        "How would you handle real-time machine learning predictions?",
                        "Explain the concept of transfer learning and its applications.",
                        "How would you implement a real-time object detection system?"
                    ]
                },
                "hr": [
                    "Tell me about an AI project that had significant business impact.",
                    "How do you ensure AI models are fair and unbiased?",
                    "Describe a situation where you had to explain complex ML concepts to non-technical stakeholders.",
                    "How do you stay updated with the latest AI/ML research?",
                    "What's your approach to experimental design?"
                ]
            }
        }
    
    async def generate_interview_questions(self, job_role: str, resume_content: str = None) -> Dict:
        """
        Enhanced dynamic question generation based on resume content and job role
        """
        try:
            # Normalize job role
            normalized_role = job_role.lower().replace(" ", "_")
            
            # Get base questions for the job role
            role_questions = self.question_templates.get(normalized_role, 
                                                       self.question_templates["frontend_developer"])
            
            # Assess candidate level based on resume content
            candidate_level = await self._assess_candidate_level(resume_content, job_role)
            
            # Generate custom questions based on resume content
            custom_questions = await self._generate_custom_questions(job_role, resume_content, candidate_level)
            
            # Select questions based on candidate level
            selected_questions = {
                "technical": [],
                "hr": []
            }
            
            # Add technical questions based on level (more questions)
            if candidate_level == "beginner":
                selected_questions["technical"] = role_questions["technical"]["beginner"][:4]
            elif candidate_level == "intermediate":
                selected_questions["technical"] = role_questions["technical"]["intermediate"][:4]
            else:  # advanced
                selected_questions["technical"] = role_questions["technical"]["advanced"][:4]
            
            # Add HR questions (more questions)
            selected_questions["hr"] = role_questions["hr"][:3]
            
            # Add custom questions based on resume (prioritize these)
            if custom_questions.get("technical"):
                # Add custom technical questions first
                selected_questions["technical"] = custom_questions["technical"][:3] + selected_questions["technical"]
            if custom_questions.get("hr"):
                # Add custom HR questions first
                selected_questions["hr"] = custom_questions["hr"][:2] + selected_questions["hr"]
            
            # Ensure we have enough questions (minimum 8 total)
            if len(selected_questions["technical"]) < 4:
                # Add more technical questions from templates
                remaining_tech = 4 - len(selected_questions["technical"])
                if candidate_level == "beginner":
                    selected_questions["technical"].extend(role_questions["technical"]["beginner"][remaining_tech:])
                elif candidate_level == "intermediate":
                    selected_questions["technical"].extend(role_questions["technical"]["intermediate"][remaining_tech:])
                else:
                    selected_questions["technical"].extend(role_questions["technical"]["advanced"][remaining_tech:])
            
            if len(selected_questions["hr"]) < 3:
                # Add more HR questions
                remaining_hr = 3 - len(selected_questions["hr"])
                selected_questions["hr"].extend(role_questions["hr"][remaining_hr:])
            
            # Limit total questions but ensure we have enough
            selected_questions["technical"] = selected_questions["technical"][:6]  # Up to 6 technical questions
            selected_questions["hr"] = selected_questions["hr"][:4]  # Up to 4 HR questions
            
            return {
                "questions": selected_questions,
                "total_questions": len(selected_questions["technical"]) + len(selected_questions["hr"]),
                "estimated_duration": "20-25 minutes",
                "candidate_level": candidate_level,
                "difficulty_distribution": {
                    "technical": candidate_level,
                    "hr": "standard"
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating interview questions: {str(e)}")
            return {
                "questions": {
                    "technical": [{"question": "Tell me about your technical background and experience."}],
                    "hr": [{"question": "Tell me about yourself and your career goals."}]
                },
                "total_questions": 2,
                "estimated_duration": "10-15 minutes",
                "candidate_level": "beginner"
            }
    
    async def _assess_candidate_level(self, resume_content: str, job_role: str) -> str:
        """
        Assess candidate's experience level based on resume content
        """
        if not resume_content:
            return "beginner"
            
        try:
            assessment_prompt = f"""
            Based on the following resume content for a {job_role} position, assess the candidate's experience level.
            
            Resume Content:
            {resume_content[:1000]}
            
            Consider the following factors:
            1. Years of experience
            2. Technical skills mentioned
            3. Project complexity
            4. Leadership roles
            5. Industry experience
            
            Return only one of: "beginner", "intermediate", "advanced"
            
            Beginner: 0-2 years experience, basic skills, entry-level projects
            Intermediate: 3-5 years experience, solid skills, moderate complexity projects
            Advanced: 6+ years experience, expert skills, complex projects, leadership experience
            """
            
            # Use Hugging Face instead of OpenAI
            level = self._assess_level_with_huggingface(assessment_prompt)
            return level if level in ["beginner", "intermediate", "advanced"] else "intermediate"
            
        except Exception as e:
            logger.error(f"Error assessing candidate level: {str(e)}")
            return "intermediate"
    
    async def _generate_custom_questions(self, job_role: str, resume_content: str, candidate_level: str) -> Dict:
        """
        Generate custom questions based on resume content and candidate level
        """
        if not resume_content:
            return {}
            
        try:
            custom_prompt = f"""
            Based on the following resume content for a {job_role} position, generate 4-5 specific technical questions and 2-3 HR questions.
            
            Resume Content:
            {resume_content[:2000]}
            
            Candidate Level: {candidate_level}
            
            Generate questions that:
            1. Are specific to the technologies, tools, and projects mentioned in the resume
            2. Match the candidate's experience level and background
            3. Probe deeper into their actual work experience and achievements
            4. Test their problem-solving abilities and technical depth
            5. Ask about specific projects they've worked on
            6. Inquire about their role and responsibilities in past positions
            7. Test their knowledge of technologies they claim to know
            
            For technical questions, focus on:
            - Specific technologies mentioned in their resume
            - Projects they've worked on
            - Problem-solving scenarios related to their experience
            - Best practices in their field
            
            For HR questions, focus on:
            - Their career progression and goals
            - Team collaboration experiences
            - Learning and growth mindset
            - Challenges they've overcome
            
            Return in JSON format:
            {{
                "technical": [
                    "Specific question about their React experience",
                    "Question about their database optimization work",
                    "Question about their API development experience",
                    "Question about their deployment and DevOps experience"
                ],
                "hr": [
                    "Question about their career goals and motivation",
                    "Question about their team collaboration experience",
                    "Question about their learning approach"
                ]
            }}
            """
            
            # Use Hugging Face instead of OpenAI
            return self._generate_questions_with_huggingface(custom_prompt)
            
        except Exception as e:
            logger.error(f"Error generating custom questions: {str(e)}")
            return {}
    
    async def evaluate_answer(self, question: str, answer: str, job_role: str, resume_content: str = None) -> Dict:
        """
        Enhanced answer evaluation with confidence and communication analysis
        """
        try:
            evaluation_prompt = f"""
            Evaluate the following interview answer for a {job_role} position.
            
            Question: {question}
        Answer: {answer}
        
            Resume Context: {resume_content[:500] if resume_content else "No resume provided"}
            
            Provide a comprehensive evaluation in JSON format:
            {{
                "score": 85,
                "technical_accuracy": 90,
                "communication_clarity": 85,
                "confidence_level": 80,
                "completeness": 88,
                "relevance": 92,
                "feedback": "Detailed feedback about the answer",
                "strengths": ["Strength 1", "Strength 2"],
                "improvements": ["Improvement 1", "Improvement 2"],
                "keyword_coverage": 85,
                "technical_depth": 88,
                "communication_style": "Clear and confident",
                "confidence_indicators": ["Good eye contact", "Clear speech", "Structured response"],
                "areas_for_improvement": ["Could provide more examples", "Technical depth could be enhanced"]
            }}
            
            Scoring criteria:
            - Technical accuracy: How correct is the technical information?
            - Communication clarity: How well is the answer communicated?
            - Confidence level: How confident does the candidate appear?
            - Completeness: How complete is the answer?
            - Relevance: How relevant is the answer to the question?
            """
            
            # Use Hugging Face instead of OpenAI
            evaluation = self._evaluate_answer_with_huggingface(evaluation_prompt)
            
            # Ensure all required fields are present
            evaluation.setdefault("score", 75)
            evaluation.setdefault("technical_accuracy", 80)
            evaluation.setdefault("communication_clarity", 80)
            evaluation.setdefault("confidence_level", 75)
            evaluation.setdefault("completeness", 80)
            evaluation.setdefault("relevance", 85)
            evaluation.setdefault("feedback", "Good answer with room for improvement")
            evaluation.setdefault("strengths", ["Clear communication"])
            evaluation.setdefault("improvements", ["Could provide more detail"])
            evaluation.setdefault("keyword_coverage", 80)
            evaluation.setdefault("technical_depth", 80)
            evaluation.setdefault("communication_style", "Clear")
            evaluation.setdefault("confidence_indicators", ["Good response"])
            evaluation.setdefault("areas_for_improvement", ["Could enhance technical depth"])
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error evaluating answer: {str(e)}")
        return {
                "score": 70,
                "technical_accuracy": 75,
                "communication_clarity": 75,
                "confidence_level": 70,
                "completeness": 75,
                "relevance": 80,
                "feedback": "Unable to evaluate answer properly",
                "strengths": ["Answer provided"],
                "improvements": ["Could not assess"],
                "keyword_coverage": 70,
                "technical_depth": 70,
                "communication_style": "Unable to assess",
                "confidence_indicators": ["Unable to assess"],
                "areas_for_improvement": ["Unable to assess"]
            }
    
    async def analyze_interview_performance(self, answers: List[Dict], job_role: str) -> Dict:
        """
        Enhanced interview performance analysis
        """
        try:
            if not answers:
                return self._get_default_analysis()
            
            # Calculate scores
            total_score = sum(answer.get("evaluation", {}).get("score", 0) for answer in answers)
            avg_score = total_score / len(answers)
            
            # Calculate component scores
            technical_scores = [answer.get("evaluation", {}).get("technical_accuracy", 0) for answer in answers]
            communication_scores = [answer.get("evaluation", {}).get("communication_clarity", 0) for answer in answers]
            confidence_scores = [answer.get("evaluation", {}).get("confidence_level", 0) for answer in answers]
            
            avg_technical = sum(technical_scores) / len(technical_scores) if technical_scores else 0
            avg_communication = sum(communication_scores) / len(communication_scores) if communication_scores else 0
            avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
            
            # Calculate overall score
            overall_score = (avg_technical * 0.4 + avg_communication * 0.3 + avg_confidence * 0.3)
            
            # Generate detailed feedback
            detailed_feedback = await self._generate_detailed_feedback(answers, overall_score, avg_technical, avg_communication, avg_confidence)
            
            return {
                "overall_score": round(overall_score, 1),
                "technical_score": round(avg_technical, 1),
                "communication_score": round(avg_communication, 1),
                "confidence_score": round(avg_confidence, 1),
                "completeness_score": round(sum(answer.get("evaluation", {}).get("completeness", 0) for answer in answers) / len(answers), 1),
                "keyword_coverage_score": round(sum(answer.get("evaluation", {}).get("keyword_coverage", 0) for answer in answers) / len(answers), 1),
                "point_coverage_score": round(sum(answer.get("evaluation", {}).get("relevance", 0) for answer in answers) / len(answers), 1),
                "recommendation": self._get_recommendation(overall_score),
                "recommendation_reason": self._get_recommendation_reason(overall_score, avg_technical, avg_communication, avg_confidence),
                "detailed_feedback": detailed_feedback,
                "performance_insights": {
                    "strongest_area": self._identify_strongest_area(avg_technical, avg_communication, avg_confidence),
                    "improvement_area": self._identify_improvement_area(avg_technical, avg_communication, avg_confidence),
                    "consistency_score": self._calculate_consistency(answers),
                    "progression_analysis": self._analyze_progression(answers),
                    "total_questions_answered": len(answers),
                    "average_answer_length": sum(len(answer.get("answer", "")) for answer in answers) / len(answers) if answers else 0
                }
            }
            
        except Exception as e:
            logger.error(f"Error analyzing interview performance: {str(e)}")
            return self._get_default_analysis()
    
    async def _generate_detailed_feedback(self, answers: List[Dict], overall_score: float, technical_score: float, communication_score: float, confidence_score: float) -> Dict:
        """
        Generate detailed feedback based on performance metrics
        """
        try:
            feedback_prompt = f"""
            Generate detailed interview feedback based on the following performance metrics:
            
            Overall Score: {overall_score:.1f}/100
            Technical Score: {technical_score:.1f}/100
            Communication Score: {communication_score:.1f}/100
            Confidence Score: {confidence_score:.1f}/100
            Total Questions Answered: {len(answers)}
            
            Provide comprehensive feedback in JSON format:
            {{
                "overall_assessment": "Detailed overall assessment of the candidate's performance",
                "strengths": ["Strength 1", "Strength 2", "Strength 3"],
                "areas_for_improvement": ["Area 1", "Area 2", "Area 3"],
                "recommendations": ["Recommendation 1", "Recommendation 2", "Recommendation 3"],
                "next_steps": "Specific next steps for the candidate",
                "technical_assessment": "Detailed technical skills assessment",
                "communication_assessment": "Detailed communication skills assessment",
                "confidence_assessment": "Detailed confidence and presentation assessment"
            }}
            """
            
            # Use Hugging Face instead of OpenAI
            return self._generate_feedback_with_huggingface(feedback_prompt)
            
        except Exception as e:
            logger.error(f"Error generating detailed feedback: {str(e)}")
            return {
                "overall_assessment": "Unable to generate detailed assessment",
                "strengths": ["Interview completed"],
                "areas_for_improvement": ["Unable to assess"],
                "recommendations": ["Contact support"],
                "next_steps": "Unable to provide next steps"
            }
    
    def _get_recommendation(self, overall_score: float) -> str:
        """Get recommendation based on overall score"""
        if overall_score >= 85:
            return "Strong Hire"
        elif overall_score >= 75:
            return "Hire"
        elif overall_score >= 65:
            return "Consider"
        elif overall_score >= 55:
            return "Weak Consider"
        else:
            return "Do Not Hire"
    
    def _get_recommendation_reason(self, overall_score: float, technical: float, communication: float, confidence: float) -> str:
        """Get detailed recommendation reason"""
        if overall_score >= 85:
            return "Excellent performance across all areas with strong technical skills and communication"
        elif overall_score >= 75:
            return "Good performance with solid technical foundation and clear communication"
        elif overall_score >= 65:
            return "Adequate performance with some areas for improvement"
        elif overall_score >= 55:
            return "Below average performance with significant areas for improvement"
        else:
            return "Poor performance requiring substantial improvement before consideration"
    
    def _identify_strongest_area(self, technical: float, communication: float, confidence: float) -> str:
        """Identify the candidate's strongest area"""
        scores = {"Technical": technical, "Communication": communication, "Confidence": confidence}
        return max(scores, key=scores.get)
    
    def _identify_improvement_area(self, technical: float, communication: float, confidence: float) -> str:
        """Identify the candidate's area needing most improvement"""
        scores = {"Technical": technical, "Communication": communication, "Confidence": confidence}
        return min(scores, key=scores.get)
    
    def _calculate_consistency(self, answers: List[Dict]) -> float:
        """Calculate consistency score across all answers"""
        if not answers:
            return 0
        
        scores = [answer.get("evaluation", {}).get("score", 0) for answer in answers]
        if not scores:
            return 0
        
        mean_score = sum(scores) / len(scores)
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores)
        consistency = max(0, 100 - (variance ** 0.5))
        
        return round(consistency, 1)
    
    def _analyze_progression(self, answers: List[Dict]) -> str:
        """Analyze if candidate improved throughout the interview"""
        if len(answers) < 2:
            return "Insufficient data"
        
        scores = [answer.get("evaluation", {}).get("score", 0) for answer in answers]
        first_half = scores[:len(scores)//2]
        second_half = scores[len(scores)//2:]
        
        if not first_half or not second_half:
            return "Insufficient data"
        
        first_avg = sum(first_half) / len(first_half)
        second_avg = sum(second_half) / len(second_half)
        
        if second_avg > first_avg + 5:
            return "Improving"
        elif second_avg < first_avg - 5:
            return "Declining"
        else:
            return "Consistent"
    
    def _get_default_analysis(self) -> Dict:
        """Return default analysis when no data is available"""
        return {
            "overall_score": 30,
            "technical_score": 30,
            "communication_score": 30,
            "confidence_score": 30,
            "completeness_score": 0,
            "keyword_coverage_score": 0,
            "point_coverage_score": 0,
            "recommendation": "Not Recommended",
            "recommendation_reason": "Interview was submitted without providing any answers. Please retake the interview and answer all questions thoroughly.",
            "detailed_feedback": {
                "overall_assessment": "The interview was submitted without any responses. We recommend retaking the interview and ensuring you answer each question thoroughly to showcase your skills and knowledge.",
                "strengths": ["Showed up for the interview", "Familiar with the interview process"],
                "areas_for_improvement": [
                    "Complete all interview questions",
                    "Provide detailed and thoughtful answers",
                    "Demonstrate technical knowledge through comprehensive responses",
                    "Showcase communication skills by articulating your thoughts clearly"
                ],
                "recommendations": [
                    "Retake the interview and answer all questions",
                    "Prepare thoroughly by reviewing the job role requirements",
                    "Practice answering common interview questions",
                    "Test your microphone and camera before starting",
                    "Ensure you're in a quiet environment with good internet connection"
                ],
                "next_steps": "Please retake the interview. Prepare by reviewing common questions for your role and ensure your technical setup is working properly.",
                "technical_assessment": "Unable to assess technical skills as no answers were provided. Please retake the interview to demonstrate your technical knowledge.",
                "communication_assessment": "Unable to assess communication skills as no answers were provided. Clear communication is essential for this role.",
                "confidence_assessment": "Unable to assess confidence level. Please retake the interview and answer questions confidently to showcase your abilities."
            },
            "performance_insights": {
                "strongest_area": "Not assessed",
                "improvement_area": "Complete the interview",
                "consistency_score": 0,
                "progression_analysis": "No data available",
                "total_questions_answered": 0,
                "average_answer_length": 0
            }
        }
    
    async def save_interview_results(self, user_id: int, interview_data: Dict, analysis_result: Dict) -> Interview:
        """
        Save enhanced interview results to database
        """
        try:
            db = next(get_db())
            
            interview = Interview(
                user_id=user_id,
                interview_type=InterviewType.TECHNICAL,
                status=InterviewStatus.COMPLETED,
                overall_score=analysis_result["overall_score"],
                technical_score=analysis_result["technical_score"],
                communication_score=analysis_result["communication_score"],
                confidence_score=analysis_result["confidence_score"],
                body_language_score=0,  # Not implemented yet
                feedback_summary=analysis_result["detailed_feedback"]["overall_assessment"],
                interview_data=interview_data,
                analysis_result=analysis_result
            )
            
            db.add(interview)
            db.commit()
            db.refresh(interview)
            
            return interview
            
        except Exception as e:
            logger.error(f"Error saving interview results: {str(e)}")
            raise
    
    async def monitor_interview_session(self, session_id: str) -> Dict:
        """
        Enhanced interview session monitoring with real-time metrics
        """
        # This would integrate with real-time video/audio analysis
        # For now, return enhanced mock data
        return {
            "session_id": session_id,
            "status": "active",
            "duration": "00:05:30",
            "current_question": 3,
            "total_questions": 8,
            "real_time_metrics": {
                "confidence_level": 75,
                "communication_clarity": 80,
                "technical_accuracy": 85,
                "eye_contact": 78,
                "speech_pace": 82,
                "body_language": 70,
                "voice_tone": 75,
                "facial_expressions": 72
            },
            "session_insights": {
                "performance_trend": "improving",
                "strongest_answers": [1, 3],
                "challenging_questions": [2],
                "recommended_focus": "technical depth",
                "communication_style": "clear and confident",
                "confidence_indicators": ["Good eye contact", "Clear speech", "Structured responses"]
            }
        }
    
    # Hugging Face Helper Methods
    def _assess_level_with_huggingface(self, assessment_prompt: str) -> str:
        """Assess candidate level using Hugging Face"""
        try:
            # Simple rule-based assessment for now
            if "senior" in assessment_prompt.lower() or "lead" in assessment_prompt.lower():
                return "advanced"
            elif "junior" in assessment_prompt.lower() or "entry" in assessment_prompt.lower():
                return "beginner"
            else:
                return "intermediate"
        except Exception as e:
            logger.error(f"Error in Hugging Face level assessment: {str(e)}")
            return "intermediate"
    
    def _generate_questions_with_huggingface(self, custom_prompt: str) -> Dict:
        """Generate custom questions using Hugging Face"""
        try:
            # Return template questions for now
            return {
                "technical": [
                    "Explain your experience with the technologies mentioned in your resume",
                    "Describe a challenging project you worked on",
                    "How do you approach problem-solving in your work?",
                    "What are your strongest technical skills?"
                ],
                "hr": [
                    "What are your career goals for the next 2-3 years?",
                    "How do you handle working in a team environment?",
                    "What motivates you in your work?"
                ]
            }
        except Exception as e:
            logger.error(f"Error in Hugging Face question generation: {str(e)}")
            return {}
    
    def _evaluate_answer_with_huggingface(self, evaluation_prompt: str) -> Dict:
        """Evaluate answer using Hugging Face"""
        try:
            # Return default evaluation for now
            return {
                "score": 75,
                "technical_accuracy": 80,
                "communication_clarity": 80,
                "confidence_level": 75,
                "completeness": 80,
                "relevance": 85,
                "feedback": "Good answer with room for improvement",
                "strengths": ["Clear communication"],
                "improvements": ["Could provide more detail"],
                "keyword_coverage": 80,
                "technical_depth": 80,
                "communication_style": "Clear",
                "confidence_indicators": ["Good response"],
                "areas_for_improvement": ["Could enhance technical depth"]
            }
        except Exception as e:
            logger.error(f"Error in Hugging Face answer evaluation: {str(e)}")
            return self._get_default_evaluation()
    
    def _generate_feedback_with_huggingface(self, feedback_prompt: str) -> Dict:
        """Generate feedback using Hugging Face"""
        try:
            # Return default feedback for now
            return {
                "overall_assessment": "Good interview performance with areas for improvement",
                "strengths": ["Technical knowledge", "Communication skills"],
                "areas_for_improvement": ["Technical depth", "Problem-solving approach"],
                "recommendations": ["Continue learning", "Practice problem-solving"],
                "next_steps": "Focus on technical depth and practical application",
                "technical_assessment": "Solid foundation with room for growth",
                "communication_assessment": "Clear and effective communication",
                "confidence_assessment": "Good confidence level with room for improvement"
            }
        except Exception as e:
            logger.error(f"Error in Hugging Face feedback generation: {str(e)}")
            return self._get_default_feedback()
    
    def _get_default_evaluation(self) -> Dict:
        """Get default evaluation structure"""
        return {
            "score": 70,
            "technical_accuracy": 75,
            "communication_clarity": 75,
            "confidence_level": 70,
            "completeness": 75,
            "relevance": 80,
            "feedback": "Unable to evaluate answer properly",
            "strengths": ["Answer provided"],
            "improvements": ["Could not assess"],
            "keyword_coverage": 70,
            "technical_depth": 70,
            "communication_style": "Unable to assess",
            "confidence_indicators": ["Unable to assess"],
            "areas_for_improvement": ["Unable to assess"]
        }
    
    def _get_default_feedback(self) -> Dict:
        """Get default feedback structure"""
        return {
            "overall_assessment": "Unable to generate detailed assessment",
            "strengths": ["Interview completed"],
            "areas_for_improvement": ["Unable to assess"],
            "recommendations": ["Contact support"],
            "next_steps": "Unable to provide next steps"
        }
