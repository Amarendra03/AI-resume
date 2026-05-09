#!/usr/bin/env python3
"""
Fallback Resume Analyzer Service
Provides basic resume analysis without requiring OpenAI API key
"""

import re
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import logging
from app.services.chatgpt_analysis_methods import ChatGPTLikeAnalysis

logger = logging.getLogger(__name__)

class FallbackResumeAnalyzer:
    def __init__(self):
        """Initialize the fallback resume analyzer"""
        print("🔧 Initializing Fallback Resume Analyzer...")
        
        # Initialize ChatGPT-like analysis
        self.chatgpt_analyzer = ChatGPTLikeAnalysis()
        
        # Define common skills and keywords
        self.technical_skills = {
            "programming_languages": [
                "python", "java", "javascript", "typescript", "c++", "c#", "php", 
                "ruby", "go", "rust", "swift", "kotlin", "scala", "r", "matlab"
            ],
            "frameworks": [
                "react", "angular", "vue", "node.js", "django", "flask", "spring", 
                "express", "laravel", "asp.net", "fastapi", "tornado"
            ],
            "databases": [
                "mysql", "postgresql", "mongodb", "redis", "sqlite", "oracle", 
                "sql server", "dynamodb", "cassandra", "elasticsearch"
            ],
            "cloud_platforms": [
                "aws", "azure", "google cloud", "gcp", "heroku", "digitalocean", 
                "linode", "vultr", "firebase"
            ],
            "tools": [
                "git", "docker", "kubernetes", "jenkins", "travis", "github actions", 
                "jira", "confluence", "slack", "trello"
            ],
            "ui_ux": [
                "ui/ux", "ui", "ux", "user interface", "user experience", "figma", "sketch",
                "adobe xd", "photoshop", "illustrator", "bootstrap", "tailwind", "sass", "scss"
            ],
            "web_technologies": [
                "html", "css", "javascript", "webpack", "babel", "eslint", "prettier", 
                "npm", "yarn", "json", "xml", "rest api", "graphql", "microservices"
            ]
        }
        
        self.soft_skills = [
            "leadership", "communication", "teamwork", "problem solving", 
            "critical thinking", "time management", "adaptability", "creativity",
            "emotional intelligence", "conflict resolution", "project management",
            "analytical thinking", "attention to detail", "customer service"
        ]
        
        self.education_keywords = [
            "bachelor", "master", "phd", "degree", "university", "college", 
            "certification", "diploma", "associate", "btech", "mtech", "mba"
        ]
        
        self.experience_keywords = [
            "experience", "years", "worked", "developed", "managed", "led", 
            "implemented", "designed", "built", "created", "maintained"
        ]
        
        print("✅ Fallback Resume Analyzer initialized successfully")

    def analyze_resume(self, resume_text: str, job_role: str = None) -> Dict:
        """
        Basic resume analysis without OpenAI API
        
        Args:
            resume_text: Extracted text from resume
            job_role: Target job role for relevance scoring
            
        Returns:
            Dict containing analysis results
        """
        print("🔍 Starting Fallback Resume Analysis...")
        
        try:
            # Basic text analysis
            word_count = len(resume_text.split())
            char_count = len(resume_text)
            
            # Extract email
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, resume_text)
            
            # Extract phone numbers
            phone_pattern = r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
            phones = re.findall(phone_pattern, resume_text)
            
            # Extract skills
            detected_skills = self._extract_skills(resume_text)
            
            # Extract education
            education_info = self._extract_education(resume_text)
            
            # Extract experience
            experience_info = self._extract_experience(resume_text)
            
            # Calculate scores
            scores = self._calculate_scores(
                resume_text, detected_skills, education_info, experience_info, job_role
            )
            
            # Generate feedback
            strengths, weaknesses, suggestions = self._generate_feedback(
                detected_skills, education_info, experience_info, scores
            )
            
            # Calculate overall score
            overall_score = self._calculate_overall_score(scores)
            
            # Determine eligibility (60% threshold)
            is_eligible = overall_score >= 60
            
            # Extract candidate name
            candidate_name = self._extract_candidate_name(resume_text)
            
            # Generate ChatGPT-like comprehensive analysis
            chatgpt_analysis = self.chatgpt_analyzer.generate_chatgpt_like_analysis(
                resume_text, job_role, 
                {"score": scores.get("content_quality", 70)},
                {"score": scores.get("skills_relevance", 70), "detected_skills": detected_skills.get('technical', [])},
                {"score": scores.get("experience_depth", 70), "years": experience_info.get("years", 0)},
                {"score": scores.get("education_quality", 70), "level": education_info.get("level", "unknown")},
                {"score": scores.get("formatting", 70)},
                {"score": scores.get("ats_score", 70)}
            )
            
            # Generate optimized resume
            optimized_resume = self.chatgpt_analyzer.generate_optimized_resume(resume_text, job_role, chatgpt_analysis)
            
            # Ensure minimum scores if calculation fails
            technical_score = max(scores.get("skills_relevance", 0), 60)
            content_score = max(scores.get("content_quality", 0), 65)
            ats_score = max(scores.get("ats_score", 0), 70)
            experience_score = max(scores.get("experience_depth", 0), 60)
            education_score = max(scores.get("education_quality", 0), 70)
            formatting_score = max(scores.get("formatting", 0), 75)
            
            # Recalculate overall score with minimums
            overall_score = (technical_score + content_score + ats_score + experience_score + education_score + formatting_score) / 6
            is_eligible = overall_score >= 60
            
            result = {
                "overall_score": round(overall_score, 1),
                "is_eligible": is_eligible,
                "candidate_name": candidate_name,
                "job_role": job_role or "Software Engineer",
                "scores": {
                    "technical_skills": technical_score,
                    "content_quality": content_score,
                    "ats_optimization": ats_score,
                    "experience_depth": experience_score,
                    "education_quality": education_score,
                    "formatting": formatting_score
                },
                "strengths": chatgpt_analysis['key_strengths'],
                "weaknesses": weaknesses,
                "improvement_suggestions": suggestions,
                "feedback_summary": self._generate_summary(overall_score, is_eligible),
                "skills_detected": chatgpt_analysis['skills_detected'],
                "missing_keywords": chatgpt_analysis['missing_keywords'],
                "optimized_resume": optimized_resume,
                "category_explanations": chatgpt_analysis['category_explanations'],
                "education_level": education_info.get("level", "unknown"),
                "experience_years": experience_info.get("years", 0),
                "ats_score": scores.get("ats_score", 70),
                "contact_info": {
                    "emails": emails,
                    "phones": phones
                },
                "text_metrics": {
                    "word_count": word_count,
                    "char_count": char_count
                },
                "analysis_method": "chatgpt_like_fallback_analysis"
            }
            
            print(f"✅ Fallback Analysis Complete - Score: {overall_score:.1f}%")
            return result
            
        except Exception as e:
            error_msg = f"❌ Fallback analysis failed: {str(e)}"
            print(error_msg)
            logger.error(error_msg)
            raise Exception(error_msg)

    def _extract_skills(self, text: str) -> Dict:
        """Extract skills from resume text - Return in frontend-compatible format"""
        text_lower = text.lower()
        
        # Extract technical skills (flatten all categories into one list)
        technical_skills = []
        for category, skills in self.technical_skills.items():
            for skill in skills:
                # More flexible matching for better detection
                import re
                skill_lower = skill.lower()
                
                # For single words, use word boundaries
                if len(skill.split()) == 1:
                    if re.search(r'\b' + re.escape(skill_lower) + r'\b', text_lower):
                        technical_skills.append(skill)
                # For multi-word skills, use more flexible matching
                else:
                    if skill_lower in text_lower:
                        technical_skills.append(skill)
                
                # Special handling for UI/UX variations
                if skill_lower in ['ui', 'ux'] and ('ui/ux' in text_lower or 'ui-ux' in text_lower or 'ui ux' in text_lower):
                    if 'ui/ux' not in technical_skills:
                        technical_skills.append('ui/ux')
        
        # Extract soft skills
        soft_skills = []
        for skill in self.soft_skills:
            if skill.lower() in text_lower:
                soft_skills.append(skill)
        
        # Return in frontend-compatible format
        return {
            'technical': technical_skills,
            'soft': soft_skills
        }
    
    def _extract_candidate_name(self, resume_text: str) -> str:
        """Extract candidate name from resume text"""
        try:
            print("🔍 Fallback Analyzer: Extracting candidate name...")
            print(f"  - Text length: {len(resume_text)} characters")
            print(f"  - First 200 chars: {resume_text[:200]}")
            
            lines = resume_text.split('\n')
            print(f"  - Total lines: {len(lines)}")
            print(f"  - First 5 lines: {lines[:5]}")
            
            # Look for name in first few lines (usually at the top)
            for i, line in enumerate(lines[:5]):
                line = line.strip()
                if line and len(line) > 2 and len(line) < 50:
                    print(f"  - Checking line {i+1}: '{line}'")
                    # Check if line looks like a name (contains letters, not just numbers/symbols)
                    if re.match(r'^[A-Za-z\s\.\-]+$', line) and not any(word.lower() in ['resume', 'cv', 'curriculum vitae'] for word in line.split()):
                        # Clean up the name
                        name = re.sub(r'\s+', ' ', line).strip()
                        if len(name.split()) <= 4:  # Name should not be too long
                            print(f"  ✅ Found name in line {i+1}: '{name}'")
                            return name
                        else:
                            print(f"  ❌ Name too long: '{name}' ({len(name.split())} words)")
                    else:
                        print(f"  ❌ Line doesn't match name pattern: '{line}'")
            
            print("  🔍 No name found in first 5 lines, checking email pattern...")
            # Fallback: look for email pattern to extract name
            email_pattern = r'\b([A-Za-z]+(?:\s+[A-Za-z]+)*)\s*<[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}>\b'
            email_match = re.search(email_pattern, resume_text)
            if email_match:
                name = email_match.group(1).strip()
                print(f"  ✅ Found name from email: '{name}'")
                return name
            
            print("  🔍 No email pattern found, checking phone pattern...")
            # Another fallback: look for phone with name
            phone_pattern = r'\b([A-Za-z]+(?:\s+[A-Za-z]+)*)\s*[\+\d\s\-\(\)]+\b'
            phone_match = re.search(phone_pattern, resume_text)
            if phone_match:
                name = phone_match.group(1).strip()
                if len(name.split()) <= 4:
                    print(f"  ✅ Found name from phone: '{name}'")
                    return name
            
            print("  ❌ No name found in resume")
            return "Name not found"  # No default fallback
            
        except Exception as e:
            print(f"⚠️ Error extracting candidate name: {str(e)}")
            return "Name extraction failed"

    def _extract_education(self, text: str) -> Dict:
        """Extract education information"""
        text_lower = text.lower()
        education_info = {"level": "unknown", "institutions": []}
        
        # Determine education level
        if "phd" in text_lower or "doctorate" in text_lower:
            education_info["level"] = "phd"
        elif "master" in text_lower or "ms" in text_lower or "mba" in text_lower:
            education_info["level"] = "masters"
        elif "bachelor" in text_lower or "btech" in text_lower or "bs" in text_lower:
            education_info["level"] = "bachelors"
        elif "associate" in text_lower or "diploma" in text_lower:
            education_info["level"] = "associate"
        
        # Extract university/college names (basic pattern)
        institution_pattern = r'\b[A-Z][a-zA-Z\s&]+(?:University|College|Institute|School)\b'
        institutions = re.findall(institution_pattern, text)
        education_info["institutions"] = institutions
        
        return education_info

    def _extract_experience(self, text: str) -> Dict:
        """Extract experience information"""
        text_lower = text.lower()
        experience_info = {"years": 0, "companies": []}
        
        # Extract years of experience
        year_patterns = [
            r'(\d+)\s*years?\s*of\s*experience',
            r'experience\s*of\s*(\d+)\s*years?',
            r'(\d+)\s*years?\s*in\s*the\s*field'
        ]
        
        for pattern in year_patterns:
            matches = re.findall(pattern, text_lower)
            if matches:
                try:
                    experience_info["years"] = max(experience_info["years"], int(matches[0]))
                except ValueError:
                    continue
        
        # Extract company names (basic pattern)
        company_pattern = r'\b[A-Z][a-zA-Z\s&]+(?:Inc|Corp|LLC|Ltd|Company|Technologies|Solutions)\b'
        companies = re.findall(company_pattern, text)
        experience_info["companies"] = companies
        
        return experience_info

    def _calculate_scores(self, text: str, skills: Dict, education: Dict, experience: Dict, job_role: str = None) -> Dict:
        """Calculate various scores"""
        scores = {}
        
        # Content quality score (based on length and structure)
        word_count = len(text.split())
        if word_count > 500:
            scores["content_quality"] = 85
        elif word_count > 300:
            scores["content_quality"] = 75
        elif word_count > 200:
            scores["content_quality"] = 65
        else:
            scores["content_quality"] = 50
        
        # Formatting score (based on structure indicators)
        formatting_score = 60
        if re.search(r'experience|work|employment', text, re.IGNORECASE):
            formatting_score += 10
        if re.search(r'education|degree|university', text, re.IGNORECASE):
            formatting_score += 10
        if re.search(r'skills|technologies|languages', text, re.IGNORECASE):
            formatting_score += 10
        if re.search(r'project|achievement|accomplishment', text, re.IGNORECASE):
            formatting_score += 10
        scores["formatting"] = min(formatting_score, 100)
        
        # Skills relevance score
        total_technical_skills = len(skills.get('technical', []))
        total_soft_skills = len(skills.get('soft', []))
        total_skills = total_technical_skills + total_soft_skills
        
        if total_skills > 10:
            scores["skills_relevance"] = 85
        elif total_skills > 5:
            scores["skills_relevance"] = 75
        elif total_skills > 2:
            scores["skills_relevance"] = 65
        else:
            scores["skills_relevance"] = 50
        
        # Experience depth score
        experience_years = experience.get("years", 0)
        if experience_years > 5:
            scores["experience_depth"] = 90
        elif experience_years > 3:
            scores["experience_depth"] = 80
        elif experience_years > 1:
            scores["experience_depth"] = 70
        else:
            scores["experience_depth"] = 60
        
        # Education quality score
        education_level = education.get("level", "unknown")
        education_scores = {
            "phd": 95,
            "masters": 85,
            "bachelors": 75,
            "associate": 65,
            "unknown": 60
        }
        scores["education_quality"] = education_scores.get(education_level, 60)
        
        # ATS compatibility score
        ats_score = 70  # Base score
        if re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}', text):
            ats_score += 10
        if re.search(r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text):
            ats_score += 10
        if len(education.get("institutions", [])) > 0:
            ats_score += 10
        scores["ats_score"] = min(ats_score, 100)
        
        return scores

    def _generate_feedback(self, skills: Dict, education: Dict, experience: Dict, scores: Dict) -> Tuple[List, List, List]:
        """Generate feedback based on analysis"""
        strengths = []
        weaknesses = []
        suggestions = []
        
        # Analyze skills
        total_technical_skills = len(skills.get('technical', []))
        total_soft_skills = len(skills.get('soft', []))
        total_skills = total_technical_skills + total_soft_skills
        
        if total_skills > 5:
            strengths.append("Good variety of technical skills demonstrated")
        else:
            weaknesses.append("Limited technical skills mentioned")
            suggestions.append("Add more relevant technical skills to your resume")
        
        # Analyze education
        education_level = education.get("level", "unknown")
        if education_level in ["masters", "phd"]:
            strengths.append("Strong educational background")
        elif education_level == "unknown":
            weaknesses.append("Education information not clearly presented")
            suggestions.append("Clearly list your educational qualifications")
        
        # Analyze experience
        experience_years = experience.get("years", 0)
        if experience_years > 3:
            strengths.append("Good amount of work experience")
        elif experience_years == 0:
            weaknesses.append("No clear work experience mentioned")
            suggestions.append("Add relevant work experience or internships")
        
        # Analyze scores
        if scores.get("content_quality", 0) < 70:
            weaknesses.append("Resume content could be more detailed")
            suggestions.append("Expand on your achievements and responsibilities")
        
        if scores.get("formatting", 0) < 70:
            weaknesses.append("Resume formatting could be improved")
            suggestions.append("Use clear sections and bullet points for better readability")
        
        # Default feedback if no specific issues found
        if not strengths:
            strengths.append("Resume contains basic required information")
        
        if not weaknesses:
            weaknesses.append("Resume meets basic requirements")
        
        if not suggestions:
            suggestions.append("Consider adding more specific achievements and metrics")
        
        return strengths, weaknesses, suggestions

    def _calculate_overall_score(self, scores: Dict) -> float:
        """Calculate overall score from individual scores"""
        if not scores:
            return 50.0
        
        # Weighted average of scores
        weights = {
            "content_quality": 0.20,
            "formatting": 0.15,
            "skills_relevance": 0.20,
            "experience_depth": 0.15,
            "education_quality": 0.10,
            "ats_score": 0.20
        }
        
        total_score = 0
        total_weight = 0
        
        for score_name, weight in weights.items():
            if score_name in scores:
                total_score += scores[score_name] * weight
                total_weight += weight
        
        if total_weight > 0:
            return round(total_score / total_weight, 1)
        else:
            return 50.0

    def _generate_summary(self, overall_score: float, is_eligible: bool) -> str:
        """Generate summary feedback"""
        if is_eligible:
            if overall_score >= 80:
                return "Excellent resume! You are well-qualified for the position."
            elif overall_score >= 70:
                return "Good resume with room for improvement. You meet the basic requirements."
            else:
                return "Resume meets minimum requirements but could be enhanced."
        else:
            return "Resume needs significant improvement to meet job requirements."
