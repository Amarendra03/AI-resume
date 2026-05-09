#!/usr/bin/env python3
"""
Enhanced Interview Service
Integrates dynamic question generation and live interview analysis
"""

import json
import uuid
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from fastapi import HTTPException
from app.models.interview_mongodb import Interview, InterviewStatus, InterviewType, DifficultyLevel
from app.models.resume_mongodb import Resume
from app.services.dynamic_question_generator import DynamicQuestionGenerator
from app.services.live_interview_analyzer import LiveInterviewAnalyzer
from app.services.google_ai_resume_service import GoogleAIResumeService

class EnhancedInterviewService:
    def __init__(self):
        """Initialize the enhanced interview service"""
        self.question_generator = DynamicQuestionGenerator()
        self.interview_analyzer = LiveInterviewAnalyzer()
        self.resume_service = GoogleAIResumeService()

    async def create_interview_session(self, user_id: int, resume_id: int, 
                                     job_role: str, difficulty: str = 'intermediate',
                                     db: Session = None) -> Dict:
        """
        Create a new interview session with dynamic questions
        
        Args:
            user_id: User ID
            resume_id: Resume ID for skill extraction
            job_role: Target job role
            difficulty: Interview difficulty level
            db: Database session
            
        Returns:
            Interview session details with generated questions
        """
        print(f"🎯 Creating enhanced interview session for user {user_id}")
        
        try:
            # Get resume analysis for skill extraction
            resume_analysis = await self.resume_service.get_resume_analysis(resume_id, user_id, db)
            
            if not resume_analysis['is_eligible']:
                raise HTTPException(
                    status_code=400, 
                    detail="Resume does not meet interview criteria (score < 60%)"
                )
            
            # Extract skills from resume
            skills = resume_analysis['skills_detected']
            
            # Generate dynamic questions
            questions_data = self.question_generator.generate_questions(
                resume_skills=skills,
                job_role=job_role,
                difficulty=difficulty,
                question_count=10
            )
            
            # Create interview record
            interview = Interview(
                user_id=user_id,
                interview_type=InterviewType.TECHNICAL,
                difficulty=DifficultyLevel(difficulty),
                duration_minutes=30,
                questions_count=len(questions_data['questions']),
                questions=questions_data['questions'],
                status=InterviewStatus.PENDING,
                scheduled_at=datetime.now() + timedelta(minutes=5)  # Start in 5 minutes
            )
            
            db.add(interview)
            db.commit()
            db.refresh(interview)
            
            # Prepare response
            response = {
                'id': interview.id,
                'interview_id': interview.id,
                'status': 'created',
                'job_role': job_role,
                'difficulty': difficulty,
                'total_questions': len(questions_data['questions']),
                'questions': questions_data['questions'],  # Include the actual questions
                'question_types': questions_data['metadata']['question_types'],
                'skills_targeted': questions_data['metadata']['skills_targeted'],
                'scheduled_at': interview.scheduled_at.isoformat(),
                'estimated_duration': interview.duration_minutes,
                'preparation_tips': self._get_preparation_tips(difficulty, job_role),
                'message': 'Interview session created successfully. Get ready for your AI interview!'
            }
            
            print(f"✅ Enhanced interview session created - ID: {interview.id}")
            return response
            
        except Exception as e:
            print(f"❌ Error creating interview session: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to create interview session: {str(e)}")

    async def start_interview(self, interview_id: int, user_id: int, db: Session) -> Dict:
        """
        Start the interview session
        
        Args:
            interview_id: Interview ID
            user_id: User ID
            db: Database session
            
        Returns:
            Interview start confirmation and first question
        """
        print(f"🎬 Starting interview {interview_id} for user {user_id}")
        
        try:
            # Get interview details
            interview = db.query(Interview).filter(
                Interview.id == interview_id,
                Interview.user_id == user_id
            ).first()
            
            if not interview:
                raise HTTPException(status_code=404, detail="Interview not found")
            
            if interview.status != InterviewStatus.PENDING:
                raise HTTPException(status_code=400, detail="Interview cannot be started")
            
            # Update interview status
            interview.status = InterviewStatus.IN_PROGRESS
            interview.start_time = datetime.now()
            interview.current_question = 0
            
            db.commit()
            
            # Start live analysis
            analysis_start = self.interview_analyzer.start_interview_analysis(str(interview_id))
            
            # Get first question
            first_question = interview.questions[0] if interview.questions else None
            
            response = {
                'interview_id': interview.id,
                'status': 'started',
                'current_question_index': 0,
                'total_questions': len(interview.questions),
                'current_question': first_question,
                'time_limit': first_question['time_limit'] if first_question else 120,
                'analysis_started': analysis_start['status'] == 'started',
                'message': 'Interview started successfully. Good luck!',
                'instructions': [
                    "Speak clearly and maintain eye contact",
                    "Take your time to think before answering",
                    "Provide specific examples when possible",
                    "Ask for clarification if needed"
                ]
            }
            
            print(f"✅ Interview {interview_id} started successfully")
            return response
            
        except Exception as e:
            print(f"❌ Error starting interview: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to start interview: {str(e)}")

    async def submit_answer(self, interview_id: int, user_id: int, 
                          answer_text: str, voice_analysis: Dict = None,
                          facial_analysis: Dict = None, db: Session = None) -> Dict:
        """
        Submit answer for current question
        
        Args:
            interview_id: Interview ID
            user_id: User ID
            answer_text: Text answer
            voice_analysis: Voice analysis data
            facial_analysis: Facial analysis data
            db: Database session
            
        Returns:
            Answer evaluation and next question
        """
        print(f"📝 Processing answer for interview {interview_id}")
        
        try:
            # Get interview details
            interview = db.query(Interview).filter(
                Interview.id == interview_id,
                Interview.user_id == user_id
            ).first()
            
            if not interview:
                raise HTTPException(status_code=404, detail="Interview not found")
            
            if interview.status != InterviewStatus.IN_PROGRESS:
                raise HTTPException(status_code=400, detail="Interview is not in progress")
            
            # Get current question
            current_question = interview.questions[interview.current_question]
            
            # Evaluate answer
            answer_evaluation = self.interview_analyzer.evaluate_answer(
                question=current_question,
                answer_text=answer_text,
                voice_analysis=voice_analysis or {},
                facial_analysis=facial_analysis or {}
            )
            
            # Store answer and evaluation
            if not interview.answers:
                interview.answers = []
            
            interview.answers.append({
                'question_id': current_question['id'],
                'answer_text': answer_text,
                'evaluation': answer_evaluation,
                'timestamp': datetime.now().isoformat()
            })
            
            # Update current question
            interview.current_question += 1
            
            # Check if interview is complete
            if interview.current_question >= len(interview.questions):
                await self._complete_interview(interview, db)
                return self._prepare_completion_response(interview, answer_evaluation)
            
            # Get next question
            next_question = interview.questions[interview.current_question]
            
            # Generate follow-up question if needed
            follow_up = None
            if answer_evaluation['overall_score'] < 60:
                follow_up = self.question_generator.generate_follow_up_question(
                    current_question, answer_text
                )
            
            db.commit()
            
            response = {
                'interview_id': interview.id,
                'answer_evaluation': answer_evaluation,
                'next_question': next_question,
                'follow_up_question': follow_up,
                'current_question_index': interview.current_question,
                'total_questions': len(interview.questions),
                'progress_percentage': (interview.current_question / len(interview.questions)) * 100,
                'real_time_feedback': self.interview_analyzer.get_real_time_feedback(str(interview_id)),
                'message': self._get_answer_feedback_message(answer_evaluation)
            }
            
            return response
            
        except Exception as e:
            print(f"❌ Error submitting answer: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to submit answer: {str(e)}")

    async def get_interview_status(self, interview_id: int, user_id: int, db: Session) -> Dict:
        """
        Get current interview status and progress
        
        Args:
            interview_id: Interview ID
            user_id: User ID
            db: Database session
            
        Returns:
            Interview status and progress information
        """
        try:
            interview = db.query(Interview).filter(
                Interview.id == interview_id,
                Interview.user_id == user_id
            ).first()
            
            if not interview:
                raise HTTPException(status_code=404, detail="Interview not found")
            
            # Get real-time feedback
            real_time_feedback = self.interview_analyzer.get_real_time_feedback(str(interview_id))
            
            response = {
                'interview_id': interview.id,
                'status': interview.status.value,
                'current_question_index': interview.current_question,
                'total_questions': len(interview.questions),
                'progress_percentage': (interview.current_question / len(interview.questions)) * 100 if interview.questions else 0,
                'start_time': interview.start_time.isoformat() if interview.start_time else None,
                'end_time': interview.end_time.isoformat() if interview.end_time else None,
                'real_time_feedback': real_time_feedback,
                'current_scores': self._calculate_current_scores(interview)
            }
            
            return response
            
        except Exception as e:
            print(f"❌ Error getting interview status: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to get interview status: {str(e)}")

    async def get_interview_results(self, interview_id: int, user_id: int, db: Session) -> Dict:
        """
        Get comprehensive interview results
        
        Args:
            interview_id: Interview ID
            user_id: User ID
            db: Database session
            
        Returns:
            Complete interview results and analysis
        """
        try:
            interview = db.query(Interview).filter(
                Interview.id == interview_id,
                Interview.user_id == user_id
            ).first()
            
            if not interview:
                raise HTTPException(status_code=404, detail="Interview not found")
            
            if interview.status != InterviewStatus.COMPLETED:
                raise HTTPException(status_code=400, detail="Interview not completed")
            
            # Get final analysis results
            final_analysis = self.interview_analyzer.stop_interview_analysis(str(interview_id))
            
            # Calculate comprehensive results
            results = self._calculate_comprehensive_results(interview, final_analysis)
            
            return results
            
        except Exception as e:
            print(f"❌ Error getting interview results: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to get interview results: {str(e)}")

    async def _complete_interview(self, interview: Interview, db: Session):
        """Complete the interview session"""
        interview.status = InterviewStatus.COMPLETED
        interview.end_time = datetime.now()
        
        # Stop live analysis
        self.interview_analyzer.stop_interview_analysis(str(interview.id))
        
        db.commit()

    def _prepare_completion_response(self, interview: Interview, last_evaluation: Dict) -> Dict:
        """Prepare interview completion response"""
        return {
            'interview_id': interview.id,
            'status': 'completed',
            'message': '🎉 Interview completed successfully!',
            'final_evaluation': last_evaluation,
            'next_steps': [
                "Review your interview results",
                "Check detailed feedback and scores",
                "Identify areas for improvement",
                "Practice for future interviews"
            ],
            'results_available': True
        }

    def _calculate_current_scores(self, interview: Interview) -> Dict:
        """Calculate current scores from interview answers"""
        if not interview.answers:
            return {
                'technical_score': 0.0,
                'communication_score': 0.0,
                'confidence_score': 0.0,
                'overall_score': 0.0
            }
        
        scores = []
        for answer in interview.answers:
            if 'evaluation' in answer:
                scores.append(answer['evaluation'])
        
        if not scores:
            return {
                'technical_score': 0.0,
                'communication_score': 0.0,
                'confidence_score': 0.0,
                'overall_score': 0.0
            }
        
        avg_technical = sum(s['technical_score'] for s in scores) / len(scores)
        avg_communication = sum(s['communication_score'] for s in scores) / len(scores)
        avg_confidence = sum(s['confidence_score'] for s in scores) / len(scores)
        avg_overall = sum(s['overall_score'] for s in scores) / len(scores)
        
        return {
            'technical_score': round(avg_technical, 2),
            'communication_score': round(avg_communication, 2),
            'confidence_score': round(avg_confidence, 2),
            'overall_score': round(avg_overall, 2)
        }

    def _calculate_comprehensive_results(self, interview: Interview, final_analysis: Dict) -> Dict:
        """Calculate comprehensive interview results"""
        # Calculate scores from answers
        answer_scores = self._calculate_current_scores(interview)
        
        # Combine with live analysis results
        live_results = final_analysis.get('final_results', {})
        
        comprehensive_results = {
            'interview_id': interview.id,
            'completion_date': interview.end_time.isoformat(),
            'duration_minutes': (interview.end_time - interview.start_time).total_seconds() / 60,
            'total_questions': len(interview.questions),
            'questions_answered': len(interview.answers),
            
            # Scores
            'technical_knowledge_score': answer_scores['technical_score'],
            'communication_skill_score': live_results.get('communication_skill_score', answer_scores['communication_score']),
            'confidence_level': live_results.get('confidence_level', answer_scores['confidence_score']),
            'overall_performance': live_results.get('overall_performance', 'Good'),
            
            # Detailed analysis
            'strengths': live_results.get('strengths', []),
            'weak_areas': live_results.get('weak_areas', []),
            'improvement_suggestions': live_results.get('improvement_suggestions', []),
            
            # Question-by-question analysis
            'question_analysis': [
                {
                    'question_id': answer['question_id'],
                    'question_text': self._get_question_text(interview.questions, answer['question_id']),
                    'evaluation': answer['evaluation']
                }
                for answer in interview.answers
            ],
            
            # Performance insights
            'performance_insights': self._generate_performance_insights(interview, answer_scores),
            'recommendations': self._generate_recommendations(answer_scores, live_results)
        }
        
        return comprehensive_results

    def _get_question_text(self, questions: List[Dict], question_id: int) -> str:
        """Get question text by ID"""
        for question in questions:
            if question['id'] == question_id:
                return question['question']
        return "Question not found"

    def _generate_performance_insights(self, interview: Interview, scores: Dict) -> List[str]:
        """Generate performance insights"""
        insights = []
        
        if scores['technical_score'] > 80:
            insights.append("Excellent technical knowledge demonstrated")
        elif scores['technical_score'] < 60:
            insights.append("Technical knowledge needs improvement")
        
        if scores['communication_score'] > 80:
            insights.append("Strong communication skills throughout the interview")
        elif scores['communication_score'] < 60:
            insights.append("Communication skills need development")
        
        if scores['confidence_score'] > 80:
            insights.append("High confidence level maintained")
        elif scores['confidence_score'] < 60:
            insights.append("Confidence level could be improved")
        
        return insights

    def _generate_recommendations(self, scores: Dict, live_results: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        if scores['technical_score'] < 70:
            recommendations.append("Practice technical concepts and problem-solving")
            recommendations.append("Review fundamental programming concepts")
        
        if scores['communication_score'] < 70:
            recommendations.append("Practice speaking clearly and concisely")
            recommendations.append("Work on structuring your responses")
        
        if scores['confidence_score'] < 70:
            recommendations.append("Practice mock interviews to build confidence")
            recommendations.append("Focus on positive body language and eye contact")
        
        return recommendations

    def _get_preparation_tips(self, difficulty: str, job_role: str) -> List[str]:
        """Get preparation tips based on difficulty and job role"""
        tips = [
            "Find a quiet environment with good lighting",
            "Test your microphone and camera",
            "Have a glass of water ready",
            "Take deep breaths to stay calm"
        ]
        
        if difficulty == 'advanced':
            tips.extend([
                "Prepare for system design questions",
                "Review advanced algorithms and data structures",
                "Practice explaining complex technical concepts"
            ])
        elif difficulty == 'intermediate':
            tips.extend([
                "Review common programming concepts",
                "Prepare examples from your experience",
                "Practice behavioral questions using STAR method"
            ])
        else:  # beginner
            tips.extend([
                "Focus on basic programming concepts",
                "Prepare simple project examples",
                "Practice speaking clearly and confidently"
            ])
        
        return tips

    def _get_answer_feedback_message(self, evaluation: Dict) -> str:
        """Get feedback message based on answer evaluation"""
        score = evaluation['overall_score']
        
        if score >= 90:
            return "🎉 Excellent answer! Keep up the great work!"
        elif score >= 80:
            return "👍 Great answer! You're doing well."
        elif score >= 70:
            return "✅ Good answer. Consider adding more detail."
        elif score >= 60:
            return "⚠️ Fair answer. Try to be more specific."
        else:
            return "📝 Answer needs improvement. Take your time and provide more detail."
