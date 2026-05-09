#!/usr/bin/env python3
"""
Dynamic Question Generator Service
Generates interview questions based on resume skills and job role
"""

import json
import random
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from transformers import pipeline
import numpy as np

class DynamicQuestionGenerator:
    def __init__(self, huggingface_api_key: str = None):
        """Initialize the dynamic question generator with Hugging Face"""
        self.huggingface_api_key = huggingface_api_key
        
        # Initialize text generation pipeline with Hugging Face
        try:
            self.generator = pipeline("text-generation", model="gpt2")
            print("✅ Hugging Face pipeline initialized successfully")
        except Exception as e:
            print(f"⚠️ Warning: Could not initialize Hugging Face pipeline: {e}")
            self.generator = None
        
        # Question templates by category
        self.question_templates = {
            'technical': {
                'python': [
                    "Explain the difference between a list and a tuple in Python.",
                    "How would you implement a binary search tree in Python?",
                    "What are decorators in Python and how do you use them?",
                    "Explain the concept of generators in Python.",
                    "How do you handle exceptions in Python?"
                ],
                'java': [
                    "Explain the difference between HashMap and TreeMap in Java.",
                    "What is the difference between abstract class and interface?",
                    "How does garbage collection work in Java?",
                    "Explain the concept of polymorphism in Java.",
                    "What are the different types of exceptions in Java?"
                ],
                'javascript': [
                    "Explain the difference between var, let, and const.",
                    "What are closures in JavaScript?",
                    "How does the event loop work in JavaScript?",
                    "Explain the concept of promises and async/await.",
                    "What is the difference between == and === in JavaScript?"
                ],
                'react': [
                    "Explain the difference between state and props in React.",
                    "What are hooks in React and how do you use them?",
                    "How does React's virtual DOM work?",
                    "Explain the concept of controlled vs uncontrolled components.",
                    "What is the difference between functional and class components?"
                ],
                'sql': [
                    "Explain the difference between INNER JOIN and LEFT JOIN.",
                    "How would you optimize a slow SQL query?",
                    "What are indexes and when would you use them?",
                    "Explain the concept of normalization in databases.",
                    "How do you handle NULL values in SQL?"
                ],
                'aws': [
                    "Explain the difference between EC2 and Lambda.",
                    "How would you design a highly available system on AWS?",
                    "What is the difference between S3 and EBS?",
                    "How do you implement auto-scaling in AWS?",
                    "Explain the concept of VPC and subnets."
                ],
                'docker': [
                    "Explain the difference between Docker and virtual machines.",
                    "How do you optimize Docker image size?",
                    "What is the difference between CMD and ENTRYPOINT?",
                    "How do you handle environment variables in Docker?",
                    "Explain the concept of Docker volumes."
                ],
                'machine_learning': [
                    "Explain the difference between supervised and unsupervised learning.",
                    "How do you handle overfitting in machine learning models?",
                    "What is cross-validation and why is it important?",
                    "Explain the concept of bias-variance tradeoff.",
                    "How do you choose the right algorithm for a given problem?"
                ],
                'python': [
                    "Explain the difference between lists and tuples in Python.",
                    "What are decorators in Python and how do you use them?",
                    "Explain the concept of generators in Python.",
                    "What is the difference between __init__ and __new__?",
                    "How do you handle exceptions in Python?"
                ],
                'javascript': [
                    "Explain the difference between var, let, and const.",
                    "What are closures in JavaScript?",
                    "Explain the concept of promises and async/await.",
                    "What is the difference between == and ===?",
                    "How does the event loop work in JavaScript?"
                ],
                'react': [
                    "Explain the difference between state and props in React.",
                    "What are hooks in React and how do you use them?",
                    "How does React's virtual DOM work?",
                    "Explain the concept of controlled vs uncontrolled components.",
                    "What is the difference between functional and class components?"
                ]
            },
            'behavioral': [
                "Tell me about a time when you had to work with a difficult team member.",
                "Describe a situation where you had to learn a new technology quickly.",
                "Tell me about a project where you had to meet a tight deadline.",
                "Describe a time when you had to solve a complex problem.",
                "Tell me about a situation where you had to lead a team.",
                "Describe a time when you had to handle a conflict at work.",
                "Tell me about a project that failed and what you learned from it.",
                "Describe a time when you had to make a difficult decision.",
                "Tell me about a time when you had to adapt to a major change.",
                "Describe a situation where you had to work under pressure."
            ],
            'system_design': [
                "Design a URL shortening service like bit.ly.",
                "Design a chat application like WhatsApp.",
                "Design a recommendation system for an e-commerce platform.",
                "Design a social media feed like Twitter.",
                "Design a ride-sharing service like Uber.",
                "Design a video streaming platform like Netflix.",
                "Design a search engine like Google.",
                "Design a payment processing system.",
                "Design a real-time gaming platform.",
                "Design a content delivery network (CDN)."
            ],
            'problem_solving': [
                "How would you find the first non-repeating character in a string?",
                "Design an algorithm to detect a cycle in a linked list.",
                "How would you implement a stack using queues?",
                "Design an algorithm to find the longest palindromic substring.",
                "How would you solve the two-sum problem efficiently?",
                "Design an algorithm to merge k sorted arrays.",
                "How would you implement a LRU cache?",
                "Design an algorithm to find the median of two sorted arrays.",
                "How would you solve the coin change problem?",
                "Design an algorithm to detect if a graph is bipartite."
            ]
        }
        
        # Difficulty levels
        self.difficulty_levels = {
            'beginner': {
                'technical_weight': 0.4,
                'behavioral_weight': 0.4,
                'problem_solving_weight': 0.2,
                'system_design_weight': 0.0
            },
            'intermediate': {
                'technical_weight': 0.5,
                'behavioral_weight': 0.3,
                'problem_solving_weight': 0.2,
                'system_design_weight': 0.0
            },
            'advanced': {
                'technical_weight': 0.4,
                'behavioral_weight': 0.2,
                'problem_solving_weight': 0.2,
                'system_design_weight': 0.2
            }
        }

    def generate_questions(self, resume_skills: Dict, job_role: str, 
                          difficulty: str = 'intermediate', 
                          question_count: int = 10) -> Dict:
        """
        Generate dynamic interview questions based on resume and job role
        
        Args:
            resume_skills: Dictionary containing detected skills
            job_role: Target job role
            difficulty: Difficulty level (beginner, intermediate, advanced)
            question_count: Number of questions to generate
            
        Returns:
            Dictionary containing generated questions and metadata
        """
        print(f"🎯 Generating {question_count} questions for {job_role} role...")
        
        # Extract skills from resume
        if isinstance(resume_skills, list):
            # If resume_skills is a list, treat all as technical skills
            technical_skills = [skill.lower() for skill in resume_skills]
            soft_skills = []
        else:
            # If resume_skills is a dictionary
            technical_skills = [skill.lower() for skill in resume_skills.get('technical', [])]
            soft_skills = [skill.lower() for skill in resume_skills.get('soft', [])]
        
        # Get difficulty weights
        weights = self.difficulty_levels.get(difficulty, self.difficulty_levels['intermediate'])
        
        # Generate questions based on weights
        questions = []
        
        # Technical questions based on skills
        technical_count = max(1, int(question_count * weights['technical_weight']))
        technical_questions = self._generate_technical_questions(
            technical_skills, technical_count, difficulty
        )
        questions.extend(technical_questions)
        
        # Behavioral questions
        behavioral_count = max(1, int(question_count * weights['behavioral_weight'])) if question_count >= 3 else 0
        if behavioral_count > 0:
            behavioral_questions = self._generate_behavioral_questions(behavioral_count)
            questions.extend(behavioral_questions)
        
        # Problem solving questions
        problem_solving_count = max(1, int(question_count * weights['problem_solving_weight'])) if question_count >= 3 else 0
        if problem_solving_count > 0:
            problem_questions = self._generate_problem_solving_questions(problem_solving_count, difficulty)
            questions.extend(problem_questions)
        
        # System design questions (for advanced level)
        if weights['system_design_weight'] > 0:
            system_design_count = int(question_count * weights['system_design_weight'])
            system_questions = self._generate_system_design_questions(system_design_count)
            questions.extend(system_questions)
        
        # Shuffle questions and take the required count
        random.shuffle(questions)
        questions = questions[:question_count]
        
        # Add metadata
        result = {
            'questions': questions,
            'metadata': {
                'job_role': job_role,
                'difficulty': difficulty,
                'total_questions': len(questions),
                'question_types': self._count_question_types(questions),
                'skills_targeted': technical_skills[:5],  # Top 5 skills
                'generated_at': datetime.now().isoformat()
            }
        }
        
        print(f"✅ Generated {len(questions)} questions successfully")
        return result

    def _generate_technical_questions(self, skills: List[str], count: int, 
                                    difficulty: str) -> List[Dict]:
        """Generate technical questions based on skills"""
        questions = []
        
        # Get questions for each skill
        for skill in skills:
            if skill in self.question_templates['technical']:
                skill_questions = self.question_templates['technical'][skill]
                
                # Select questions based on difficulty
                if difficulty == 'beginner':
                    selected_questions = skill_questions[:2]  # First 2 questions
                elif difficulty == 'intermediate':
                    selected_questions = skill_questions[1:4]  # Middle questions
                else:  # advanced
                    selected_questions = skill_questions[2:]  # Last questions
                
                for question in selected_questions:
                    questions.append({
                        'id': len(questions) + 1,
                        'question': question,
                        'type': 'technical',
                        'category': skill,
                        'difficulty': difficulty,
                        'expected_answer_points': self._get_expected_points(difficulty),
                        'time_limit': self._get_time_limit(difficulty, 'technical')
                    })
        
        # If not enough skill-specific questions, add general technical questions
        if len(questions) < count:
            general_technical = [
                "Explain the concept of object-oriented programming.",
                "What is the difference between a stack and a queue?",
                "Explain the concept of recursion.",
                "What is the difference between a process and a thread?",
                "Explain the concept of caching and its benefits."
            ]
            
            for question in general_technical:
                if len(questions) >= count:
                    break
                questions.append({
                    'id': len(questions) + 1,
                    'question': question,
                    'type': 'technical',
                    'category': 'general',
                    'difficulty': difficulty,
                    'expected_answer_points': self._get_expected_points(difficulty),
                    'time_limit': self._get_time_limit(difficulty, 'technical')
                })
        
        return questions[:count]

    def _generate_behavioral_questions(self, count: int) -> List[Dict]:
        """Generate behavioral questions"""
        questions = []
        behavioral_templates = self.question_templates['behavioral']
        
        # Randomly select behavioral questions
        selected_questions = random.sample(behavioral_templates, min(count, len(behavioral_templates)))
        
        for i, question in enumerate(selected_questions):
            questions.append({
                'id': len(questions) + 1,
                'question': question,
                'type': 'behavioral',
                'category': 'leadership',
                'difficulty': 'intermediate',
                'expected_answer_points': 5,  # Behavioral questions have standard points
                'time_limit': 120  # 2 minutes for behavioral questions
            })
        
        return questions

    def _generate_problem_solving_questions(self, count: int, difficulty: str) -> List[Dict]:
        """Generate problem solving questions"""
        questions = []
        problem_templates = self.question_templates['problem_solving']
        
        # Select questions based on difficulty
        if difficulty == 'beginner':
            selected_questions = problem_templates[:3]
        elif difficulty == 'intermediate':
            selected_questions = problem_templates[2:6]
        else:  # advanced
            selected_questions = problem_templates[5:]
        
        for question in selected_questions[:count]:
            questions.append({
                'id': len(questions) + 1,
                'question': question,
                'type': 'problem_solving',
                'category': 'algorithms',
                'difficulty': difficulty,
                'expected_answer_points': self._get_expected_points(difficulty),
                'time_limit': self._get_time_limit(difficulty, 'problem_solving')
            })
        
        return questions

    def _generate_system_design_questions(self, count: int) -> List[Dict]:
        """Generate system design questions"""
        questions = []
        system_templates = self.question_templates['system_design']
        
        selected_questions = random.sample(system_templates, min(count, len(system_templates)))
        
        for question in selected_questions:
            questions.append({
                'id': len(questions) + 1,
                'question': question,
                'type': 'system_design',
                'category': 'architecture',
                'difficulty': 'advanced',
                'expected_answer_points': 10,  # System design questions have higher points
                'time_limit': 300  # 5 minutes for system design
            })
        
        return questions

    def _get_expected_points(self, difficulty: str) -> int:
        """Get expected points based on difficulty"""
        points_map = {
            'beginner': 3,
            'intermediate': 5,
            'advanced': 8
        }
        return points_map.get(difficulty, 5)

    def _get_time_limit(self, difficulty: str, question_type: str) -> int:
        """Get time limit in seconds based on difficulty and type"""
        base_limits = {
            'technical': {'beginner': 60, 'intermediate': 90, 'advanced': 120},
            'behavioral': {'beginner': 90, 'intermediate': 120, 'advanced': 150},
            'problem_solving': {'beginner': 120, 'intermediate': 180, 'advanced': 240},
            'system_design': {'beginner': 180, 'intermediate': 240, 'advanced': 300}
        }
        
        return base_limits.get(question_type, {}).get(difficulty, 120)

    def _count_question_types(self, questions: List[Dict]) -> Dict:
        """Count questions by type"""
        type_counts = {}
        for question in questions:
            q_type = question['type']
            type_counts[q_type] = type_counts.get(q_type, 0) + 1
        return type_counts

    def generate_follow_up_question(self, original_question: Dict, 
                                   candidate_answer: str) -> Optional[Dict]:
        """
        Generate a follow-up question based on the candidate's answer
        
        Args:
            original_question: The original question
            candidate_answer: The candidate's answer
            
        Returns:
            Follow-up question or None
        """
        if not self.huggingface_api_key:
            return None
        
        try:
            # Analyze the answer and generate follow-up
            prompt = f"""
            Original Question: {original_question['question']}
            Candidate Answer: {candidate_answer}
            
            Based on this answer, generate a follow-up question that:
            1. Probes deeper into the topic
            2. Tests understanding of related concepts
            3. Is appropriate for {original_question['difficulty']} level
            4. Is specific and actionable
            
            Follow-up Question:
            """
            
            # Use Hugging Face instead of OpenAI
            follow_up_text = self._generate_followup_with_huggingface(prompt)
            
            if follow_up_text:
                return {
                    'id': f"{original_question['id']}_followup",
                    'question': follow_up_text,
                    'type': original_question['type'],
                    'category': original_question['category'],
                    'difficulty': original_question['difficulty'],
                    'is_followup': True,
                    'original_question_id': original_question['id'],
                    'expected_answer_points': original_question['expected_answer_points'],
                    'time_limit': original_question['time_limit']
                }
        
        except Exception as e:
            print(f"Error generating follow-up question: {e}")
        
        return None

    def get_question_hints(self, question: Dict) -> List[str]:
        """Get hints for a specific question"""
        hints_map = {
            'technical': {
                'python': [
                    "Think about data structures and their characteristics",
                    "Consider memory usage and mutability",
                    "Remember Python's built-in functions"
                ],
                'java': [
                    "Consider object-oriented principles",
                    "Think about memory management",
                    "Remember Java's type system"
                ],
                'javascript': [
                    "Think about scope and hoisting",
                    "Consider asynchronous programming",
                    "Remember JavaScript's type coercion"
                ]
            },
            'behavioral': [
                "Use the STAR method (Situation, Task, Action, Result)",
                "Be specific with examples and outcomes",
                "Show your problem-solving approach"
            ],
            'problem_solving': [
                "Start with a simple example",
                "Consider edge cases",
                "Think about time and space complexity"
            ]
        }
        
        category = question.get('category', 'general')
        q_type = question.get('type', 'technical')
        
        if q_type in hints_map and category in hints_map[q_type]:
            return hints_map[q_type][category]
        elif q_type in hints_map:
            return hints_map[q_type]
        
        return ["Think through the problem step by step", "Consider multiple approaches"]
    
    def _generate_followup_with_huggingface(self, prompt: str) -> str:
        """Generate follow-up question using Hugging Face"""
        try:
            if self.generator:
                # Use Hugging Face pipeline
                response = self.generator(prompt, max_length=100, temperature=0.7, do_sample=True)
                if response and len(response) > 0:
                    return response[0]['generated_text'].replace(prompt, '').strip()
            
            # Fallback to template questions
            fallback_questions = [
                "Can you elaborate on that point?",
                "How would you apply this in a real-world scenario?",
                "What challenges did you face while implementing this?",
                "Can you provide a specific example?",
                "How would you improve upon this approach?"
            ]
            return random.choice(fallback_questions)
            
        except Exception as e:
            print(f"Error in Hugging Face follow-up generation: {e}")
            return "Can you provide more details about your experience?"
