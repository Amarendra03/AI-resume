"""
TRENDS ANALYSIS SERVICE
Analyzes historical interview and assessment data to determine:
- Performance direction (Upward, Downward, Stable)
- Most improved areas
- Weakest areas
- Performance trends summary
"""

from typing import Dict, List, Any, Optional, Tuple
from app.models.interview_mongodb import Interview, InterviewStatus
from datetime import datetime, timedelta
import statistics
from enum import Enum


class TrendDirection(str, Enum):
    UPWARD = "Upward"
    DOWNWARD = "Downward"
    STABLE = "Stable"


class TrendStrength(str, Enum):
    STRONG = "Strong"
    MODERATE = "Moderate"
    WEAK = "Weak"


class TrendsAnalysisService:
    """Service to analyze interview performance trends over time"""
    
    # Performance metrics to track
    PERFORMANCE_METRICS = [
        "overall_score",
        "technical_score",
        "communication_score",
        "confidence_score",
        "body_language_score"
    ]
    
    # Threshold for significant improvement/decline (%)
    SIGNIFICANT_CHANGE_THRESHOLD = 10
    
    def __init__(self):
        pass
    
    async def get_trends_analysis(self, user_id: str) -> Dict[str, Any]:
        """
        Main method to get comprehensive trends analysis
        Compares current performance with historical data
        user_id: MongoDB ObjectId as string (e.g., '6982164a085d6ad55aaa7de9')
        """
        try:
            # Get completed interviews ordered by date using MongoDB
            interviews = await Interview.find(
                Interview.user_id == user_id,
                Interview.status == InterviewStatus.COMPLETED
            ).sort("+created_at").to_list()
            
            if len(interviews) < 2:
                return self._generate_insufficient_data_response(len(interviews))
            
            # Extract performance metrics
            latest_metrics = self._extract_metrics(interviews[-1])
            previous_metrics = self._extract_metrics(interviews[-2])
            all_metrics = [self._extract_metrics(i) for i in interviews]
            
            # Calculate trends
            trend_direction = self._calculate_trend_direction(all_metrics)
            trend_strength = self._calculate_trend_strength(all_metrics)
            improving_areas = self._identify_improving_areas(latest_metrics, previous_metrics, all_metrics)
            weak_areas = self._identify_weak_areas(latest_metrics)
            summary = self._generate_summary(
                trend_direction, trend_strength, improving_areas, 
                weak_areas, latest_metrics, interviews
            )
            
            return {
                "trend_direction": trend_direction.value,
                "trend_strength": trend_strength.value,
                "improving_areas": improving_areas,
                "weak_areas": weak_areas,
                "summary": summary,
                "metrics": {
                    "total_interviews": len(interviews),
                    "latest_score": latest_metrics.get("overall_score", 0),
                    "average_score": self._calculate_average_score(all_metrics),
                    "highest_score": self._calculate_highest_score(all_metrics),
                    "lowest_score": self._calculate_lowest_score(all_metrics)
                },
                "performance_by_metric": self._get_metric_trends(all_metrics),
                "interview_history": [
                    {
                        "date": interview.created_at.isoformat() if interview.created_at else None,
                        "score": interview.overall_score,
                        "type": interview.interview_type.value if interview.interview_type else "mixed",
                        "difficulty": interview.difficulty.value if interview.difficulty else "intermediate"
                    }
                    for interview in interviews[-5:]  # Last 5 interviews
                ]
            }
            
        except Exception as e:
            print(f"Error in get_trends_analysis: {str(e)}")
            return {
                "trend_direction": "Stable",
                "trend_strength": "Weak",
                "improving_areas": [],
                "weak_areas": [],
                "summary": "Unable to analyze trends at this time.",
                "metrics": {},
                "performance_by_metric": {},
                "interview_history": [],
                "error": str(e)
            }
    
    def _extract_metrics(self, interview: Interview) -> Dict[str, float]:
        """Extract performance metrics from an interview"""
        metrics = {}
        for metric in self.PERFORMANCE_METRICS:
            value = getattr(interview, metric, None)
            metrics[metric] = float(value) if value is not None else 0.0
        metrics["created_at"] = interview.created_at
        return metrics
    
    def _calculate_trend_direction(self, all_metrics: List[Dict[str, float]]) -> TrendDirection:
        """
        Determine if performance is trending upward, downward, or stable
        Analyzes overall scores across all interviews
        """
        if len(all_metrics) < 2:
            return TrendDirection.STABLE
        
        # Get overall scores
        scores = [m.get("overall_score", 0) for m in all_metrics]
        
        # Calculate trend using linear regression concept
        # Simple approach: divide into two halves and compare average
        midpoint = len(scores) // 2
        first_half_avg = statistics.mean(scores[:midpoint]) if midpoint > 0 else scores[0]
        second_half_avg = statistics.mean(scores[midpoint:]) if len(scores) > midpoint else scores[-1]
        
        diff_percent = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg != 0 else 0
        
        if diff_percent > self.SIGNIFICANT_CHANGE_THRESHOLD:
            return TrendDirection.UPWARD
        elif diff_percent < -self.SIGNIFICANT_CHANGE_THRESHOLD:
            return TrendDirection.DOWNWARD
        else:
            return TrendDirection.STABLE
    
    def _calculate_trend_strength(self, all_metrics: List[Dict[str, float]]) -> TrendStrength:
        """Determine strength of the trend"""
        if len(all_metrics) < 2:
            return TrendStrength.WEAK
        
        # Calculate variance in scores
        scores = [m.get("overall_score", 0) for m in all_metrics]
        
        if not scores or len(scores) < 2:
            return TrendStrength.WEAK
        
        try:
            variance = statistics.variance(scores)
            std_dev = statistics.stdev(scores)
            
            # Higher variance = stronger trend
            if std_dev > 15:
                return TrendStrength.STRONG
            elif std_dev > 8:
                return TrendStrength.MODERATE
            else:
                return TrendStrength.WEAK
        except:
            return TrendStrength.WEAK
    
    def _identify_improving_areas(
        self,
        latest_metrics: Dict[str, float],
        previous_metrics: Dict[str, float],
        all_metrics: List[Dict[str, float]]
    ) -> List[Dict[str, Any]]:
        """Identify areas showing improvement"""
        improving_areas = []
        
        for metric in self.PERFORMANCE_METRICS:
            if metric not in latest_metrics or metric not in previous_metrics:
                continue
            
            latest = latest_metrics[metric]
            previous = previous_metrics[metric]
            
            if latest == 0:  # Skip if no data
                continue
            
            improvement = latest - previous
            improvement_percent = (improvement / previous * 100) if previous != 0 else 0
            
            # Check if improvement > threshold
            if improvement_percent > self.SIGNIFICANT_CHANGE_THRESHOLD:
                improving_areas.append({
                    "area": self._metric_to_label(metric),
                    "improvement_percentage": round(improvement_percent, 1),
                    "previous_score": round(previous, 1),
                    "current_score": round(latest, 1),
                    "trend": "Improving"
                })
        
        # Sort by improvement percentage
        improving_areas.sort(key=lambda x: x["improvement_percentage"], reverse=True)
        
        return improving_areas[:3]  # Top 3 improving areas
    
    def _identify_weak_areas(self, latest_metrics: Dict[str, float]) -> List[Dict[str, Any]]:
        """Identify areas needing attention (lowest scores)"""
        weak_areas = []
        
        for metric in self.PERFORMANCE_METRICS:
            if metric not in latest_metrics:
                continue
            
            score = latest_metrics[metric]
            
            if score == 0:  # Skip if no data
                continue
            
            weak_areas.append({
                "area": self._metric_to_label(metric),
                "current_score": round(score, 1),
                "recommendation": self._get_recommendation_for_metric(metric, score)
            })
        
        # Sort by score (lowest first)
        weak_areas.sort(key=lambda x: x["current_score"])
        
        return weak_areas[:3]  # Top 3 weakest areas
    
    def _metric_to_label(self, metric: str) -> str:
        """Convert metric name to readable label"""
        mapping = {
            "overall_score": "Overall Performance",
            "technical_score": "Technical Skills",
            "communication_score": "Communication",
            "confidence_score": "Confidence Level",
            "body_language_score": "Body Language"
        }
        return mapping.get(metric, metric.replace("_", " ").title())
    
    def _get_recommendation_for_metric(self, metric: str, score: float) -> str:
        """Get recommendation based on metric type and score"""
        recommendations = {
            "technical_score": {
                "low": "Practice coding problems and system design",
                "medium": "Review advanced algorithms and data structures",
                "high": "Explore specialized domains in your field"
            },
            "communication_score": {
                "low": "Practice clear articulation of ideas",
                "medium": "Work on structuring answers (STAR method)",
                "high": "Great communication - maintain consistency"
            },
            "confidence_score": {
                "low": "Do more mock interviews to build confidence",
                "medium": "Prepare more thoroughly before interviews",
                "high": "Confidence is strong - focus on substance"
            },
            "body_language_score": {
                "low": "Practice maintaining good posture and eye contact",
                "medium": "Work on reducing nervous habits",
                "high": "Maintain your excellent body language"
            },
            "overall_score": {
                "low": "Comprehensive practice across all areas",
                "medium": "Targeted practice on weak areas",
                "high": "You're doing great - maintain momentum"
            }
        }
        
        # Determine level
        if score < 50:
            level = "low"
        elif score < 75:
            level = "medium"
        else:
            level = "high"
        
        metric_type = metric
        if metric_type in recommendations:
            return recommendations[metric_type][level]
        else:
            return "Focus on consistent practice"
    
    def _generate_summary(
        self,
        trend_direction: TrendDirection,
        trend_strength: TrendStrength,
        improving_areas: List[Dict],
        weak_areas: List[Dict],
        latest_metrics: Dict[str, float],
        interviews: List[Interview]
    ) -> str:
        """Generate a professional summary for the dashboard"""
        
        latest_score = latest_metrics.get("overall_score", 0)
        interview_count = len(interviews)
        
        # Build summary based on trend
        if trend_direction == TrendDirection.UPWARD:
            if trend_strength == TrendStrength.STRONG:
                summary = f"Excellent momentum! Your performance is improving significantly across interviews. "
            else:
                summary = f"Positive progress detected. You're showing improvement in your interview skills. "
        elif trend_direction == TrendDirection.DOWNWARD:
            if trend_strength == TrendStrength.STRONG:
                summary = f"Performance is declining. Focus on reviewing recent feedback and practice more. "
            else:
                summary = f"Slight performance decline detected. Revisit your preparation strategy. "
        else:
            summary = f"Your performance is relatively stable. Keep practicing to improve further. "
        
        # Add metrics context
        summary += f"After {interview_count} interview(s), your current score is {latest_score:.0f}/100. "
        
        # Add recommendation
        if improving_areas:
            best_area = improving_areas[0]["area"]
            summary += f"Great work improving {best_area}! "
        
        if weak_areas:
            weakest_area = weak_areas[0]["area"]
            summary += f"Focus on {weakest_area} for your next attempt."
        else:
            summary += "Keep up the consistent practice!"
        
        return summary
    
    def _calculate_average_score(self, all_metrics: List[Dict[str, float]]) -> float:
        """Calculate average overall score"""
        scores = [m.get("overall_score", 0) for m in all_metrics if m.get("overall_score", 0) > 0]
        if not scores:
            return 0
        return round(statistics.mean(scores), 1)
    
    def _calculate_highest_score(self, all_metrics: List[Dict[str, float]]) -> float:
        """Calculate highest overall score"""
        scores = [m.get("overall_score", 0) for m in all_metrics if m.get("overall_score", 0) > 0]
        if not scores:
            return 0
        return round(max(scores), 1)
    
    def _calculate_lowest_score(self, all_metrics: List[Dict[str, float]]) -> float:
        """Calculate lowest overall score"""
        scores = [m.get("overall_score", 0) for m in all_metrics if m.get("overall_score", 0) > 0]
        if not scores:
            return 0
        return round(min(scores), 1)
    
    def _get_metric_trends(self, all_metrics: List[Dict[str, float]]) -> Dict[str, List[float]]:
        """Get trend data for each metric"""
        trends = {}
        
        for metric in self.PERFORMANCE_METRICS:
            trends[metric] = [
                round(m.get(metric, 0), 1) for m in all_metrics
            ]
        
        return trends
    
    def _generate_insufficient_data_response(self, interview_count: int) -> Dict[str, Any]:
        """Generate response when there's insufficient data"""
        return {
            "trend_direction": "Insufficient Data",
            "trend_strength": "Weak",
            "improving_areas": [],
            "weak_areas": [],
            "summary": f"Complete at least 2 interviews to see trends analysis. You have {interview_count} interview(s) so far.",
            "metrics": {
                "total_interviews": interview_count,
                "latest_score": 0,
                "average_score": 0,
                "highest_score": 0,
                "lowest_score": 0
            },
            "performance_by_metric": {},
            "interview_history": []
        }
