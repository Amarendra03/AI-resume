from typing import Dict, Any, List, Optional
from app.models.user_mongodb import User
from app.models.interview_mongodb import Interview
from app.models.resume_mongodb import Resume
from app.models.report import Report
from app.models.gamification import Badge, UserBadge
from datetime import datetime, timedelta
import json

class ProgressService:
    def __init__(self):
        pass
    
    def get_user_progress(self, db: Session, user_id: int) -> Dict[str, Any]:
        """Get comprehensive user progress data"""
        try:
            # Get user's interview history (handle missing difficulty column gracefully)
            try:
                interviews = db.query(Interview).filter(
                    Interview.user_id == user_id
                ).order_by(desc(Interview.created_at)).all()
            except Exception as e:
                print(f"Error fetching interviews, using empty list: {str(e)}")
                interviews = []
            
            # Get user's resume history (handle missing columns gracefully)
            try:
                resumes = db.query(Resume).filter(
                    Resume.user_id == user_id
                ).order_by(desc(Resume.created_at)).all()
            except Exception as e:
                print(f"Error fetching resumes, using empty list: {str(e)}")
                resumes = []
            
            # Get user's badges (handle missing columns gracefully)
            try:
                user_badges = db.query(UserBadge).filter(
                    UserBadge.user_id == user_id
                ).all()
            except Exception as e:
                print(f"Error fetching user badges, using empty list: {str(e)}")
                user_badges = []
            
            # Calculate skill progress based on interview performance
            skill_progress = self._calculate_skill_progress(interviews)
            
            # Calculate overall progress metrics
            overall_progress = self._calculate_overall_progress(interviews, resumes, user_badges)
            
            # Get progress trends over time
            progress_trends = self._calculate_progress_trends(interviews, resumes)
            
            # Get recent achievements
            recent_achievements = self._get_recent_achievements(user_badges, interviews, resumes)
            
            return {
                "skill_progress": skill_progress,
                "overall_progress": overall_progress,
                "progress_trends": progress_trends,
                "recent_achievements": recent_achievements,
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting user progress: {str(e)}")
            return {}
    
    def _calculate_skill_progress(self, interviews: List[Interview]) -> List[Dict[str, Any]]:
        """Calculate skill progress based on interview performance"""
        if not interviews:
            return []
        
        # Define skill categories and their weights
        skill_categories = {
            "Technical Skills": {
                "weight": 0.4,
                "indicators": ["technical_score", "problem_solving_score", "code_quality_score"]
            },
            "Communication": {
                "weight": 0.3,
                "indicators": ["communication_score", "clarity_score", "confidence_score"]
            },
            "Problem Solving": {
                "weight": 0.2,
                "indicators": ["problem_solving_score", "logic_score", "creativity_score"]
            },
            "Leadership": {
                "weight": 0.1,
                "indicators": ["leadership_score", "teamwork_score", "initiative_score"]
            }
        }
        
        skill_progress = []
        
        for skill_name, skill_config in skill_categories.items():
            total_score = 0
            valid_interviews = 0
            
            for interview in interviews:
                if hasattr(interview, 'scores') and interview.scores:
                    try:
                        scores = interview.scores if isinstance(interview.scores, dict) else json.loads(interview.scores)
                        
                        # Calculate weighted score for this skill
                        skill_score = 0
                        for indicator in skill_config["indicators"]:
                            if indicator in scores:
                                skill_score += scores[indicator] * 0.1  # Normalize to 0-1
                        
                        if skill_score > 0:
                            total_score += skill_score
                            valid_interviews += 1
                            
                    except (json.JSONDecodeError, AttributeError):
                        continue
            
            # Calculate average progress percentage
            if valid_interviews > 0:
                avg_score = (total_score / valid_interviews) * 100
                progress_percentage = min(avg_score, 100)  # Cap at 100%
            else:
                progress_percentage = 0
            
            skill_progress.append({
                "skill": skill_name,
                "progress": round(progress_percentage, 1),
                "weight": skill_config["weight"],
                "interviews_count": valid_interviews,
                "last_assessed": self._get_last_assessment_date(interviews, skill_config["indicators"])
            })
        
        return skill_progress
    
    def _calculate_overall_progress(self, interviews: List[Interview], resumes: List[Resume], user_badges: List[UserBadge]) -> Dict[str, Any]:
        """Calculate overall progress metrics"""
        total_interviews = len(interviews)
        completed_interviews = len([i for i in interviews if i.status == "completed"])
        
        # Calculate average interview score
        total_score = 0
        scored_interviews = 0
        for interview in interviews:
            if hasattr(interview, 'overall_score') and interview.overall_score:
                total_score += interview.overall_score
                scored_interviews += 1
        
        avg_interview_score = (total_score / scored_interviews) if scored_interviews > 0 else 0
        
        # Calculate resume improvement
        resume_improvement = 0
        if len(resumes) >= 2:
            latest_score = resumes[0].score if resumes[0].score else 0
            previous_score = resumes[1].score if resumes[1].score else 0
            if previous_score > 0:
                resume_improvement = ((latest_score - previous_score) / previous_score) * 100
        
        # Calculate badge progress
        total_badges = len(user_badges)
        badge_levels = {
            "beginner": 0,
            "intermediate": 0,
            "advanced": 0,
            "expert": 0
        }
        
        for badge in user_badges:
            if badge.badge and badge.badge.level:
                badge_levels[badge.badge.level] += 1
        
        # Calculate confidence trend
        confidence_trend = self._calculate_confidence_trend(interviews)
        
        return {
            "total_interviews": total_interviews,
            "completed_interviews": completed_interviews,
            "completion_rate": (completed_interviews / total_interviews * 100) if total_interviews > 0 else 0,
            "average_interview_score": round(avg_interview_score, 1),
            "resume_improvement": round(resume_improvement, 1),
            "total_badges": total_badges,
            "badge_distribution": badge_levels,
            "confidence_trend": confidence_trend,
            "overall_progress_percentage": self._calculate_overall_percentage(
                avg_interview_score, resume_improvement, total_badges, completed_interviews
            )
        }
    
    def _calculate_progress_trends(self, interviews: List[Interview], resumes: List[Resume]) -> Dict[str, Any]:
        """Calculate progress trends over time"""
        if not interviews:
            return {}
        
        # Group interviews by month
        monthly_data = {}
        for interview in interviews:
            if interview.created_at:
                month_key = interview.created_at.strftime("%Y-%m")
                if month_key not in monthly_data:
                    monthly_data[month_key] = {
                        "interviews": 0,
                        "total_score": 0,
                        "scores": []
                    }
                
                monthly_data[month_key]["interviews"] += 1
                if hasattr(interview, 'overall_score') and interview.overall_score:
                    monthly_data[month_key]["total_score"] += interview.overall_score
                    monthly_data[month_key]["scores"].append(interview.overall_score)
        
        # Calculate monthly averages
        trends = []
        for month, data in sorted(monthly_data.items()):
            avg_score = (data["total_score"] / data["interviews"]) if data["interviews"] > 0 else 0
            trends.append({
                "month": month,
                "interviews_count": data["interviews"],
                "average_score": round(avg_score, 1),
                "score_variance": self._calculate_variance(data["scores"]) if data["scores"] else 0
            })
        
        return {
            "monthly_trends": trends,
            "improvement_rate": self._calculate_improvement_rate(trends),
            "consistency_score": self._calculate_consistency_score(trends)
        }
    
    def _get_recent_achievements(self, user_badges: List[UserBadge], interviews: List[Interview], resumes: List[Resume]) -> List[Dict[str, Any]]:
        """Get recent achievements and milestones"""
        achievements = []
        
        # Add badge achievements
        for user_badge in user_badges:
            if user_badge.earned_at:
                achievements.append({
                    "type": "badge",
                    "title": f"Earned {user_badge.badge.name if user_badge.badge else 'Badge'}",
                    "description": f"Achieved {user_badge.badge.level if user_badge.badge else 'level'} level",
                    "date": user_badge.earned_at.isoformat(),
                    "icon": "🏆"
                })
        
        # Add interview milestones
        if len(interviews) >= 5:
            achievements.append({
                "type": "milestone",
                "title": "Interview Veteran",
                "description": f"Completed {len(interviews)} interviews",
                "date": interviews[4].created_at.isoformat(),
                "icon": "🎯"
            })
        
        # Add resume improvement milestones
        if len(resumes) >= 2:
            latest = resumes[0]
            previous = resumes[1]
            if latest.score and previous.score and latest.score > previous.score:
                improvement = ((latest.score - previous.score) / previous.score) * 100
                if improvement >= 20:
                    achievements.append({
                        "type": "improvement",
                        "title": "Resume Master",
                        "description": f"Improved resume score by {round(improvement, 1)}%",
                        "date": latest.updated_at.isoformat() if latest.updated_at else latest.created_at.isoformat(),
                        "icon": "📈"
                    })
        
        # Sort by date (most recent first)
        achievements.sort(key=lambda x: x["date"], reverse=True)
        return achievements[:10]  # Return top 10 achievements
    
    def _calculate_confidence_trend(self, interviews: List[Interview]) -> Dict[str, Any]:
        """Calculate confidence trend over time"""
        if not interviews:
            return {"trend": "stable", "change": 0, "confidence_level": "low"}
        
        # Get confidence scores from recent interviews
        confidence_scores = []
        for interview in interviews[:10]:  # Last 10 interviews
            if hasattr(interview, 'scores') and interview.scores:
                try:
                    scores = interview.scores if isinstance(interview.scores, dict) else json.loads(interview.scores)
                    if 'confidence_score' in scores:
                        confidence_scores.append(scores['confidence_score'])
                except (json.JSONDecodeError, AttributeError):
                    continue
        
        if len(confidence_scores) < 2:
            return {"trend": "insufficient_data", "change": 0, "confidence_level": "low"}
        
        # Calculate trend
        recent_avg = sum(confidence_scores[:5]) / len(confidence_scores[:5])
        older_avg = sum(confidence_scores[5:]) / len(confidence_scores[5:])
        
        change = ((recent_avg - older_avg) / older_avg) * 100 if older_avg > 0 else 0
        
        # Determine trend
        if change > 10:
            trend = "improving"
        elif change < -10:
            trend = "declining"
        else:
            trend = "stable"
        
        # Determine confidence level
        overall_confidence = sum(confidence_scores) / len(confidence_scores)
        if overall_confidence >= 8:
            level = "high"
        elif overall_confidence >= 6:
            level = "medium"
        else:
            level = "low"
        
        return {
            "trend": trend,
            "change": round(change, 1),
            "confidence_level": level,
            "overall_score": round(overall_confidence, 1)
        }
    
    def _calculate_overall_percentage(self, interview_score: float, resume_improvement: float, 
                                    total_badges: int, completed_interviews: int) -> float:
        """Calculate overall progress percentage"""
        # Weighted calculation
        interview_weight = 0.4
        resume_weight = 0.3
        badge_weight = 0.2
        experience_weight = 0.1
        
        # Normalize scores
        interview_component = min(interview_score / 10, 1) * interview_weight
        resume_component = min(max(resume_improvement + 100, 0) / 200, 1) * resume_weight
        badge_component = min(total_badges / 20, 1) * badge_weight
        experience_component = min(completed_interviews / 50, 1) * experience_weight
        
        total_percentage = (interview_component + resume_component + badge_component + experience_component) * 100
        
        return round(total_percentage, 1)
    
    def _get_last_assessment_date(self, interviews: List[Interview], indicators: List[str]) -> Optional[str]:
        """Get the date of last assessment for specific skill indicators"""
        for interview in interviews:
            if hasattr(interview, 'scores') and interview.scores:
                try:
                    scores = interview.scores if isinstance(interview.scores, dict) else json.loads(interview.scores)
                    if any(indicator in scores for indicator in indicators):
                        return interview.created_at.isoformat()
                except (json.JSONDecodeError, AttributeError):
                    continue
        return None
    
    def _calculate_variance(self, scores: List[float]) -> float:
        """Calculate variance of scores"""
        if len(scores) < 2:
            return 0
        
        mean = sum(scores) / len(scores)
        variance = sum((x - mean) ** 2 for x in scores) / len(scores)
        return round(variance, 2)
    
    def _calculate_improvement_rate(self, trends: List[Dict[str, Any]]) -> float:
        """Calculate overall improvement rate"""
        if len(trends) < 2:
            return 0
        
        first_avg = trends[0]["average_score"]
        last_avg = trends[-1]["average_score"]
        
        if first_avg == 0:
            return 0
        
        improvement = ((last_avg - first_avg) / first_avg) * 100
        return round(improvement, 1)
    
    def _calculate_consistency_score(self, trends: List[Dict[str, Any]]) -> float:
        """Calculate consistency score based on variance"""
        if len(trends) < 2:
            return 0
        
        scores = [trend["average_score"] for trend in trends]
        variance = self._calculate_variance(scores)
        
        # Lower variance = higher consistency
        max_variance = 100  # Assuming max score is 10, so max variance could be 100
        consistency = max(0, (max_variance - variance) / max_variance * 100)
        
        return round(consistency, 1)
    
    def export_progress_data(self, db: Session, user_id: int, format: str = "json") -> Dict[str, Any]:
        """Export user progress data in specified format"""
        try:
            progress_data = self.get_user_progress(db, user_id)
            
            if format.lower() == "csv":
                return self._format_as_csv(progress_data)
            else:
                return {
                    "format": "json",
                    "data": progress_data,
                    "exported_at": datetime.now().isoformat(),
                    "user_id": user_id
                }
                
        except Exception as e:
            print(f"Error exporting progress data: {str(e)}")
            return {"error": str(e)}
    
    def _format_as_csv(self, progress_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format progress data as CSV"""
        csv_lines = []
        
        # Add header
        csv_lines.append("Metric,Value,Details")
        
        # Add skill progress
        for skill in progress_data.get("skill_progress", []):
            csv_lines.append(f"{skill['skill']},{skill['progress']}%,Weight: {skill['weight']}, Interviews: {skill['interviews_count']}")
        
        # Add overall progress
        overall = progress_data.get("overall_progress", {})
        csv_lines.append(f"Overall Progress,{overall.get('overall_progress_percentage', 0)}%,Total Interviews: {overall.get('total_interviews', 0)}")
        csv_lines.append(f"Average Interview Score,{overall.get('average_interview_score', 0)}/10,Completion Rate: {overall.get('completion_rate', 0)}%")
        csv_lines.append(f"Resume Improvement,{overall.get('resume_improvement', 0)}%,Total Badges: {overall.get('total_badges', 0)}")
        
        # Add trends
        trends = progress_data.get("progress_trends", {})
        csv_lines.append(f"Improvement Rate,{trends.get('improvement_rate', 0)}%,Consistency: {trends.get('consistency_score', 0)}%")
        
        csv_content = "\n".join(csv_lines)
        
        return {
            "format": "csv",
            "content": csv_content,
            "filename": f"progress_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "exported_at": datetime.now().isoformat()
        }
