import random
from typing import List, Dict, Any
from datetime import datetime, timedelta

from app.models.interview_mongodb import Interview
from app.models.resume_mongodb import Resume
from app.schemas.ai import (
    AIInsightsResponse, Recommendation, PerformanceTrend, 
    SkillGap, PerformanceAnalysis
)

class AIAnalyticsService:
    def __init__(self):
        self.skill_areas = [
            "Technical Skills", "Communication", "Problem Solving", 
            "System Design", "Data Structures", "Algorithms",
            "Behavioral Questions", "Coding Speed", "Code Quality"
        ]
        
        self.recommendation_templates = {
            "skill": {
                "high": [
                    {"title": "Master System Design", "description": "Focus on distributed systems and scalability patterns"},
                    {"title": "Improve Data Structures", "description": "Practice advanced data structures and algorithms"},
                    {"title": "Enhance Problem Solving", "description": "Work on complex algorithmic challenges"}
                ],
                "medium": [
                    {"title": "Practice Behavioral Questions", "description": "Prepare STAR method responses for common scenarios"},
                    {"title": "Improve Coding Speed", "description": "Practice timed coding challenges"},
                    {"title": "Learn New Technologies", "description": "Explore trending technologies in your field"}
                ],
                "low": [
                    {"title": "Review Fundamentals", "description": "Brush up on basic concepts and best practices"},
                    {"title": "Documentation Skills", "description": "Improve code documentation and commenting"},
                    {"title": "Testing Practices", "description": "Learn unit testing and test-driven development"}
                ]
            },
            "practice": {
                "high": [
                    {"title": "Daily Mock Interviews", "description": "Complete 2-3 mock interviews per day"},
                    {"title": "Timed Challenges", "description": "Practice with strict time limits"},
                    {"title": "Peer Review Sessions", "description": "Get feedback from other developers"}
                ],
                "medium": [
                    {"title": "Weekly Practice Sessions", "description": "Dedicate 3-4 hours per week to practice"},
                    {"title": "Code Review Practice", "description": "Review and improve existing code"},
                    {"title": "Interview Simulation", "description": "Simulate real interview conditions"}
                ],
                "low": [
                    {"title": "Casual Practice", "description": "Practice when convenient"},
                    {"title": "Learning Sessions", "description": "Focus on learning new concepts"},
                    {"title": "Review Sessions", "description": "Review past interviews and feedback"}
                ]
            },
            "resume": {
                "high": [
                    {"title": "Complete Resume Overhaul", "description": "Rewrite resume with recent achievements"},
                    {"title": "Add Recent Projects", "description": "Include latest projects and technologies"},
                    {"title": "Optimize for ATS", "description": "Improve keyword optimization and formatting"}
                ],
                "medium": [
                    {"title": "Update Experience Section", "description": "Add recent work experience and achievements"},
                    {"title": "Improve Skills Section", "description": "Update technical skills and certifications"},
                    {"title": "Add Quantifiable Results", "description": "Include metrics and measurable achievements"}
                ],
                "low": [
                    {"title": "Minor Updates", "description": "Update contact information and minor details"},
                    {"title": "Format Review", "description": "Check formatting and consistency"},
                    {"title": "Proofread", "description": "Review for typos and grammar"}
                ]
            }
        }

    def generate_insights(self, user_id: int, interviews: List[Interview], resumes: List[Resume], db: Session) -> AIInsightsResponse:
        """
        Generate comprehensive AI insights based on user data
        """
        # Calculate AI Score
        ai_score = self._calculate_ai_score(interviews, resumes)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(interviews, resumes)
        
        # Analyze performance trends
        performance_trends = self._analyze_performance_trends(interviews)
        
        # Identify skill gaps
        skill_gaps = self._identify_skill_gaps(interviews, resumes)
        
        # Generate next steps
        next_steps = self._generate_next_steps(recommendations, skill_gaps)
        
        # Determine confidence level
        confidence_level = self._determine_confidence_level(interviews, ai_score)
        
        # Identify improvement areas
        improvement_areas = self._identify_improvement_areas(skill_gaps, performance_trends)
        
        return AIInsightsResponse(
            recommendations=recommendations,
            performance_trends=performance_trends,
            skill_gaps=skill_gaps,
            next_steps=next_steps,
            ai_score=ai_score,
            confidence_level=confidence_level,
            improvement_areas=improvement_areas,
            generated_at=datetime.now(),
            user_id=user_id
        )

    def _calculate_ai_score(self, interviews: List[Interview], resumes: List[Resume]) -> float:
        """
        Calculate overall AI score based on interviews and resumes
        """
        if not interviews and not resumes:
            return random.uniform(30, 50)
        
        score = 0
        total_weight = 0
        
        # Resume score (30% weight)
        if resumes:
            resume_scores = [r.overall_score or 0 for r in resumes]
            avg_resume_score = sum(resume_scores) / len(resume_scores)
            score += avg_resume_score * 0.3
            total_weight += 0.3
        
        # Interview scores (70% weight)
        if interviews:
            interview_scores = []
            for interview in interviews:
                if hasattr(interview, 'overall_score') and interview.overall_score:
                    interview_scores.append(interview.overall_score)
                elif hasattr(interview, 'technical_score') and interview.technical_score:
                    interview_scores.append(interview.technical_score)
            
            if interview_scores:
                avg_interview_score = sum(interview_scores) / len(interview_scores)
                score += avg_interview_score * 0.7
                total_weight += 0.7
        
        # Normalize score
        if total_weight > 0:
            final_score = score / total_weight
        else:
            final_score = random.uniform(60, 85)
        
        return min(100, max(0, final_score))

    def _generate_recommendations(self, interviews: List[Interview], resumes: List[Resume]) -> List[Recommendation]:
        """
        Generate personalized recommendations
        """
        recommendations = []
        
        # Analyze interview performance
        if interviews:
            recent_interviews = sorted(interviews, key=lambda x: x.created_at, reverse=True)[:3]
            avg_score = sum([i.overall_score or 0 for i in recent_interviews]) / len(recent_interviews)
            
            if avg_score < 60:
                priority = "high"
            elif avg_score < 80:
                priority = "medium"
            else:
                priority = "low"
        else:
            # For new users, provide onboarding recommendations
            priority = "medium"
        
        # Generate recommendations for each type
        for rec_type in ["skill", "practice", "resume"]:
            templates = self.recommendation_templates[rec_type][priority]
            template = random.choice(templates)
            
            recommendations.append(Recommendation(
                type=rec_type,
                title=template["title"],
                description=template["description"],
                priority=priority,
                action_url=f"/{rec_type}",
                estimated_time=self._get_estimated_time(rec_type, priority)
            ))
        
        # Add onboarding recommendations for new users
        if not interviews and not resumes:
            onboarding_recommendations = [
                Recommendation(
                    type="onboarding",
                    title="Complete Your First Interview",
                    description="Start with a practice interview to get personalized feedback and recommendations",
                    priority="high",
                    action_url="/ai-interview",
                    estimated_time="15-20 minutes"
                ),
                Recommendation(
                    type="onboarding", 
                    title="Upload Your Resume",
                    description="Get AI-powered resume analysis and improvement suggestions",
                    priority="high",
                    action_url="/resume",
                    estimated_time="5-10 minutes"
                ),
                Recommendation(
                    type="onboarding",
                    title="Explore Practice Mode",
                    description="Try different interview scenarios and question types",
                    priority="medium",
                    action_url="/practice",
                    estimated_time="10-15 minutes"
                )
            ]
            recommendations.extend(onboarding_recommendations)
        
        return recommendations

    def _analyze_performance_trends(self, interviews: List[Interview]) -> List[PerformanceTrend]:
        """
        Analyze performance trends over time
        """
        trends = []
        
        if len(interviews) < 2:
            # Mock trends for new users
            trends = [
                PerformanceTrend(skill="Technical", trend="stable", percentage=5, color="blue", confidence=0.7),
                PerformanceTrend(skill="Communication", trend="up", percentage=15, color="green", confidence=0.8),
                PerformanceTrend(skill="Problem Solving", trend="down", percentage=-8, color="red", confidence=0.6)
            ]
        else:
            # Analyze actual trends
            sorted_interviews = sorted(interviews, key=lambda x: x.created_at)
            
            for skill in ["Technical", "Communication", "Problem Solving"]:
                scores = []
                for interview in sorted_interviews:
                    if hasattr(interview, f'{skill.lower()}_score'):
                        score = getattr(interview, f'{skill.lower()}_score')
                        if score:
                            scores.append(score)
                
                if len(scores) >= 2:
                    trend_percentage = ((scores[-1] - scores[0]) / scores[0]) * 100
                    if trend_percentage > 5:
                        trend = "up"
                        color = "green"
                    elif trend_percentage < -5:
                        trend = "down"
                        color = "red"
                    else:
                        trend = "stable"
                        color = "blue"
                    
                    trends.append(PerformanceTrend(
                        skill=skill,
                        trend=trend,
                        percentage=round(trend_percentage, 1),
                        color=color,
                        confidence=0.8
                    ))
        
        return trends

    def _identify_skill_gaps(self, interviews: List[Interview], resumes: List[Resume]) -> List[SkillGap]:
        """
        Identify skill gaps based on performance
        """
        gaps = []
        
        # Mock skill gaps for demonstration
        skill_gap_data = [
            {"skill": "System Design", "gap": 25, "priority": "high"},
            {"skill": "Behavioral Questions", "gap": 15, "priority": "medium"},
            {"skill": "Coding Speed", "gap": 10, "priority": "low"}
        ]
        
        for gap_data in skill_gap_data:
            gaps.append(SkillGap(
                skill=gap_data["skill"],
                gap=gap_data["gap"],
                priority=gap_data["priority"],
                improvement_suggestions=self._get_improvement_suggestions(gap_data["skill"])
            ))
        
        return gaps

    def _generate_next_steps(self, recommendations: List[Recommendation], skill_gaps: List[SkillGap]) -> List[str]:
        """
        Generate actionable next steps
        """
        next_steps = []
        
        # Add steps based on high priority skill gaps
        high_priority_gaps = [gap for gap in skill_gaps if gap.priority == "high"]
        for gap in high_priority_gaps[:2]:
            next_steps.append(f"Focus on improving {gap.skill} skills")
        
        # Add steps based on recommendations
        high_priority_recs = [rec for rec in recommendations if rec.priority == "high"]
        for rec in high_priority_recs[:2]:
            next_steps.append(rec.title)
        
        # Add general improvement steps
        if len(next_steps) < 3:
            next_steps.extend([
                "Complete daily practice sessions",
                "Review and update resume regularly",
                "Seek feedback from mentors or peers"
            ])
        
        return next_steps[:3]

    def _determine_confidence_level(self, interviews: List[Interview], ai_score: float) -> str:
        """
        Determine AI confidence level based on data quality and consistency
        """
        if len(interviews) >= 5 and ai_score > 70:
            return "high"
        elif len(interviews) >= 2 or ai_score > 50:
            return "medium"
        else:
            return "low"

    def _identify_improvement_areas(self, skill_gaps: List[SkillGap], performance_trends: List[PerformanceTrend]) -> List[str]:
        """
        Identify areas that need improvement
        """
        improvement_areas = []
        
        # Add areas from skill gaps
        for gap in skill_gaps:
            if gap.priority in ["high", "medium"]:
                improvement_areas.append(gap.skill)
        
        # Add areas from declining trends
        for trend in performance_trends:
            if trend.trend == "down":
                improvement_areas.append(trend.skill)
        
        # Remove duplicates and limit to top 3
        unique_areas = list(set(improvement_areas))
        return unique_areas[:3]

    def _get_estimated_time(self, rec_type: str, priority: str) -> str:
        """
        Get estimated time for completing a recommendation
        """
        time_estimates = {
            "skill": {"high": "2-3 weeks", "medium": "1-2 weeks", "low": "3-5 days"},
            "practice": {"high": "1-2 weeks", "medium": "3-5 days", "low": "1-2 days"},
            "resume": {"high": "2-3 days", "medium": "1 day", "low": "2-3 hours"}
        }
        return time_estimates.get(rec_type, {}).get(priority, "1 week")

    def _get_improvement_suggestions(self, skill: str) -> List[str]:
        """
        Get improvement suggestions for a specific skill
        """
        suggestions_map = {
            "System Design": [
                "Study distributed systems concepts",
                "Practice designing scalable architectures",
                "Learn about microservices patterns"
            ],
            "Behavioral Questions": [
                "Prepare STAR method responses",
                "Practice common behavioral scenarios",
                "Record and review your responses"
            ],
            "Coding Speed": [
                "Practice timed coding challenges",
                "Learn keyboard shortcuts",
                "Memorize common algorithms"
            ]
        }
        return suggestions_map.get(skill, ["Practice regularly", "Seek feedback", "Study relevant materials"])

    def analyze_performance(self, user_id: int, performance_data: Dict[str, Any], db: Session) -> PerformanceAnalysis:
        """
        Analyze detailed performance data
        """
        # Extract scores from performance data
        overall_score = performance_data.get('overall_score', 0)
        technical_score = performance_data.get('technical_score', 0)
        communication_score = performance_data.get('communication_score', 0)
        confidence_score = performance_data.get('confidence_score', 0)
        
        # Determine areas of strength and improvement
        scores = {
            'Technical': technical_score,
            'Communication': communication_score,
            'Confidence': confidence_score
        }
        
        areas_of_strength = [skill for skill, score in scores.items() if score >= 80]
        areas_for_improvement = [skill for skill, score in scores.items() if score < 70]
        
        # Generate detailed feedback
        detailed_feedback = self._generate_detailed_feedback(scores, overall_score)
        
        # Suggest resources
        suggested_resources = self._suggest_resources(areas_for_improvement)
        
        return PerformanceAnalysis(
            overall_score=overall_score,
            technical_score=technical_score,
            communication_score=communication_score,
            confidence_score=confidence_score,
            areas_of_strength=areas_of_strength,
            areas_for_improvement=areas_for_improvement,
            detailed_feedback=detailed_feedback,
            suggested_resources=suggested_resources
        )

    def _generate_detailed_feedback(self, scores: Dict[str, float], overall_score: float) -> str:
        """
        Generate detailed feedback based on scores
        """
        feedback_parts = []
        
        if overall_score >= 90:
            feedback_parts.append("Excellent overall performance! You're well-prepared for interviews.")
        elif overall_score >= 80:
            feedback_parts.append("Strong performance with room for improvement in specific areas.")
        elif overall_score >= 70:
            feedback_parts.append("Good foundation, but significant improvement needed in key areas.")
        else:
            feedback_parts.append("Considerable improvement needed across multiple skill areas.")
        
        # Add specific feedback for each area
        for skill, score in scores.items():
            if score >= 90:
                feedback_parts.append(f"{skill}: Outstanding performance!")
            elif score >= 80:
                feedback_parts.append(f"{skill}: Strong performance, minor improvements possible.")
            elif score >= 70:
                feedback_parts.append(f"{skill}: Adequate performance, focus on improvement.")
            else:
                feedback_parts.append(f"{skill}: Needs significant improvement.")
        
        return " ".join(feedback_parts)

    def _suggest_resources(self, improvement_areas: List[str]) -> List[str]:
        """
        Suggest resources for improvement areas
        """
        resource_map = {
            "Technical": [
                "LeetCode practice problems",
                "System Design course on Coursera",
                "Technical interview preparation books"
            ],
            "Communication": [
                "Public speaking workshops",
                "Communication skills courses",
                "Practice with mock interviews"
            ],
            "Confidence": [
                "Mindfulness and stress management",
                "Confidence building exercises",
                "Regular practice sessions"
            ]
        }
        
        resources = []
        for area in improvement_areas:
            if area in resource_map:
                resources.extend(resource_map[area])
        
        return resources[:5]  # Limit to top 5 resources
