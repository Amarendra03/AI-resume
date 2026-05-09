#!/usr/bin/env python3
"""
Live Interview Analyzer Service
Analyzes voice, facial expressions, and provides real-time feedback during interviews
"""

import cv2
import numpy as np
import speech_recognition as sr
from typing import Dict, List, Optional, Tuple
import json
import time
from datetime import datetime
import threading
import queue
from transformers import pipeline
import librosa
import soundfile as sf
from scipy import signal
import wave

# Optional imports for advanced features
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("Warning: MediaPipe not available. Facial analysis will be limited.")

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    print("Warning: DeepFace not available. Advanced facial analysis will be limited.")

class LiveInterviewAnalyzer:
    def __init__(self):
        """Initialize the live interview analyzer"""
        print("🔧 Initializing Live Interview Analyzer...")
        
        # Initialize computer vision components
        try:
            import cv2
            self.cv2 = cv2
            print("✅ OpenCV initialized")
        except ImportError:
            print("⚠️ OpenCV not available. Video analysis will be limited.")
            self.cv2 = None
        
        # Initialize MediaPipe for facial analysis
        try:
            import mediapipe as mp
            self.mp = mp
            self.mp_face_detection = mp.solutions.face_detection
            self.mp_face_mesh = mp.solutions.face_mesh
            print("✅ MediaPipe initialized")
        except ImportError:
            print("⚠️ MediaPipe not available. Facial analysis will be limited.")
            self.mp = None
        
        # Initialize DeepFace for advanced facial analysis
        try:
            from deepface import DeepFace
            self.deepface = DeepFace
            print("✅ DeepFace initialized")
        except ImportError:
            print("⚠️ DeepFace not available. Advanced facial analysis will be limited.")
            self.deepface = None
        
        # Initialize speech recognition
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            print("✅ Speech recognition initialized")
        except ImportError:
            print("⚠️ Speech recognition not available.")
            self.recognizer = None
            self.microphone = None
        
        # Initialize sentiment analysis (commented out to avoid memory issues)
        try:
            from transformers import pipeline
            # self.sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
            print("✅ Sentiment analysis pipeline available (disabled for memory)")
            self.sentiment_analyzer = None
        except ImportError:
            print("⚠️ Transformers not available. Sentiment analysis will be limited.")
            self.sentiment_analyzer = None
        
        # Initialize text classification for answer evaluation (commented out to avoid memory issues)
        try:
            from transformers import pipeline
            # self.classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
            print("✅ Text classification pipeline available (disabled for memory)")
            self.classifier = None
        except ImportError:
            print("⚠️ Transformers not available. Text classification will be limited.")
            self.classifier = None
        
        # Analysis queues
        self.voice_queue = queue.Queue()
        self.video_queue = queue.Queue()
        self.analysis_results = {}
        
        # Real-time analysis flags
        self.is_analyzing = False
        self.analysis_thread = None
        
        # Confidence thresholds
        self.confidence_thresholds = {
            'eye_contact': 0.7,
            'facial_confidence': 0.6,
            'voice_clarity': 0.8,
            'speech_fluency': 0.7
        }

    def start_interview_analysis(self, interview_id: str) -> Dict:
        """
        Start real-time interview analysis
        
        Args:
            interview_id: Unique identifier for the interview
            
        Returns:
            Dictionary with analysis status and initial setup
        """
        print(f"🎥 Starting live interview analysis for interview {interview_id}")
        
        # Initialize analysis results
        self.analysis_results[interview_id] = {
            'interview_id': interview_id,
            'start_time': datetime.now().isoformat(),
            'voice_analysis': {
                'clarity_score': 0.0,
                'fluency_score': 0.0,
                'confidence_score': 0.0,
                'filler_words_count': 0,
                'speech_rate': 0.0,
                'volume_consistency': 0.0
            },
            'facial_analysis': {
                'eye_contact_score': 0.0,
                'facial_confidence': 0.0,
                'expression_analysis': [],
                'head_movement': 0.0,
                'smile_frequency': 0.0
            },
            'communication_analysis': {
                'overall_communication_score': 0.0,
                'technical_knowledge_score': 0.0,
                'confidence_level': 0.0,
                'improvement_areas': [],
                'strengths': []
            },
            'real_time_feedback': [],
            'question_analysis': {}
        }
        
        # Start analysis thread
        self.is_analyzing = True
        self.analysis_thread = threading.Thread(
            target=self._run_analysis_loop,
            args=(interview_id,)
        )
        self.analysis_thread.start()
        
        return {
            'status': 'started',
            'interview_id': interview_id,
            'message': 'Live interview analysis started successfully'
        }

    def stop_interview_analysis(self, interview_id: str) -> Dict:
        """
        Stop real-time interview analysis
        
        Args:
            interview_id: Unique identifier for the interview
            
        Returns:
            Dictionary with final analysis results
        """
        print(f"🛑 Stopping interview analysis for {interview_id}")
        
        self.is_analyzing = False
        if self.analysis_thread:
            self.analysis_thread.join()
        
        # Calculate final scores
        final_results = self._calculate_final_scores(interview_id)
        
        return {
            'status': 'completed',
            'interview_id': interview_id,
            'final_results': final_results,
            'message': 'Interview analysis completed'
        }

    def process_voice_input(self, audio_data: bytes, interview_id: str) -> Dict:
        """
        Process voice input and analyze speech patterns
        
        Args:
            audio_data: Raw audio data
            interview_id: Interview identifier
            
        Returns:
            Voice analysis results
        """
        try:
            # Convert audio data to numpy array
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            
            # Analyze voice characteristics
            voice_analysis = self._analyze_voice_characteristics(audio_array)
            
            # Perform speech-to-text
            text_result = self._speech_to_text(audio_data)
            
            # Analyze speech content
            content_analysis = self._analyze_speech_content(text_result['text'])
            
            # Combine results
            result = {
                'clarity_score': voice_analysis['clarity'],
                'fluency_score': voice_analysis['fluency'],
                'confidence_score': voice_analysis['confidence'],
                'filler_words_count': content_analysis['filler_words'],
                'speech_rate': voice_analysis['speech_rate'],
                'volume_consistency': voice_analysis['volume_consistency'],
                'transcribed_text': text_result['text'],
                'sentiment': content_analysis['sentiment'],
                'technical_keywords': content_analysis['technical_keywords']
            }
            
            # Update analysis results
            if interview_id in self.analysis_results:
                self.analysis_results[interview_id]['voice_analysis'].update(result)
            
            return result
            
        except Exception as e:
            print(f"Error processing voice input: {e}")
            return {
                'error': str(e),
                'clarity_score': 0.0,
                'fluency_score': 0.0,
                'confidence_score': 0.0
            }

    def _analyze_voice_characteristics(self, audio_array: np.ndarray) -> Dict:
        """Analyze voice characteristics for confidence and clarity"""
        try:
            # Convert to float and normalize
            audio_float = audio_array.astype(np.float32) / 32768.0
            
            # Calculate speech rate
            speech_rate = self._calculate_speech_rate(audio_float)
            
            # Calculate volume consistency
            volume_consistency = self._calculate_volume_consistency(audio_float)
            
            # Calculate clarity (based on spectral features)
            clarity = self._calculate_clarity(audio_float)
            
            # Calculate fluency (based on pauses and rhythm)
            fluency = self._calculate_fluency(audio_float)
            
            # Calculate confidence (based on voice characteristics)
            confidence = self._calculate_voice_confidence(audio_float)
            
            return {
                'clarity': clarity,
                'fluency': fluency,
                'confidence': confidence,
                'speech_rate': speech_rate,
                'volume_consistency': volume_consistency
            }
            
        except Exception as e:
            print(f"Error analyzing voice characteristics: {e}")
            return {
                'clarity': 0.5,
                'fluency': 0.5,
                'confidence': 0.5,
                'speech_rate': 0.0,
                'volume_consistency': 0.5
            }

    def _speech_to_text(self, audio_data: bytes) -> Dict:
        """Convert speech to text using speech recognition"""
        try:
            # Create audio source from bytes
            audio_source = sr.AudioData(audio_data, 16000, 2)
            
            # Perform speech recognition
            text = self.recognizer.recognize_google(audio_source)
            
            return {
                'text': text,
                'confidence': 0.8  # Placeholder confidence
            }
            
        except sr.UnknownValueError:
            return {'text': '', 'confidence': 0.0}
        except sr.RequestError as e:
            return {'text': '', 'confidence': 0.0, 'error': str(e)}

    def _analyze_speech_content(self, text: str) -> Dict:
        """Analyze speech content for technical keywords and sentiment"""
        if not text:
            return {
                'filler_words': 0,
                'sentiment': 'neutral',
                'technical_keywords': []
            }
        
        # Count filler words
        filler_words = ['um', 'uh', 'like', 'you know', 'basically', 'actually', 'sort of', 'kind of']
        filler_count = sum(text.lower().count(word) for word in filler_words)
        
        # Analyze sentiment
        try:
            sentiment_result = self.sentiment_analyzer(text)
            sentiment = sentiment_result[0]['label']
        except:
            sentiment = 'neutral'
        
        # Extract technical keywords
        technical_keywords = self._extract_technical_keywords(text)
        
        return {
            'filler_words': filler_count,
            'sentiment': sentiment,
            'technical_keywords': technical_keywords
        }

    def _extract_technical_keywords(self, text: str) -> List[str]:
        """Extract technical keywords from text"""
        technical_keywords = [
            'algorithm', 'data structure', 'database', 'api', 'framework',
            'library', 'function', 'class', 'object', 'method', 'variable',
            'loop', 'condition', 'exception', 'thread', 'process', 'memory',
            'optimization', 'performance', 'scalability', 'security'
        ]
        
        found_keywords = []
        text_lower = text.lower()
        
        for keyword in technical_keywords:
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        return found_keywords

    # Helper methods for voice analysis
    def _calculate_speech_rate(self, audio: np.ndarray) -> float:
        """Calculate speech rate (words per minute)"""
        # Placeholder implementation
        return 150.0  # Average words per minute

    def _calculate_volume_consistency(self, audio: np.ndarray) -> float:
        """Calculate volume consistency"""
        # Calculate RMS (Root Mean Square) for volume
        rms = np.sqrt(np.mean(audio**2))
        return min(1.0, rms * 10)  # Normalize to 0-1

    def _calculate_clarity(self, audio: np.ndarray) -> float:
        """Calculate speech clarity"""
        # Placeholder implementation
        return 0.8

    def _calculate_fluency(self, audio: np.ndarray) -> float:
        """Calculate speech fluency"""
        # Placeholder implementation
        return 0.7

    def _calculate_voice_confidence(self, audio: np.ndarray) -> float:
        """Calculate voice confidence"""
        # Placeholder implementation
        return 0.75

    def _run_analysis_loop(self, interview_id: str):
        """Main analysis loop for real-time processing"""
        while self.is_analyzing:
            try:
                # Process queued data
                self._process_queued_data(interview_id)
                
                # Generate real-time feedback
                self._update_real_time_feedback(interview_id)
                
                time.sleep(0.1)  # 100ms delay
                
            except Exception as e:
                print(f"Error in analysis loop: {e}")
                time.sleep(1)

    def _process_queued_data(self, interview_id: str):
        """Process queued voice and video data"""
        # Process voice queue
        while not self.voice_queue.empty():
            try:
                voice_data = self.voice_queue.get_nowait()
                self.process_voice_input(voice_data, interview_id)
            except queue.Empty:
                break

    def _update_real_time_feedback(self, interview_id: str):
        """Update real-time feedback"""
        if interview_id in self.analysis_results:
            feedback = self.get_real_time_feedback(interview_id)
            self.analysis_results[interview_id]['real_time_feedback'].append(feedback)

    def get_real_time_feedback(self, interview_id: str) -> Dict:
        """Get real-time feedback for the current interview"""
        if interview_id not in self.analysis_results:
            return {'error': 'Interview not found'}
        
        analysis = self.analysis_results[interview_id]
        
        # Calculate current scores
        current_scores = self._calculate_current_scores(analysis)
        
        # Generate real-time suggestions
        suggestions = self._generate_real_time_suggestions(current_scores, analysis)
        
        # Check for immediate concerns
        concerns = self._identify_immediate_concerns(current_scores)
        
        return {
            'current_scores': current_scores,
            'suggestions': suggestions,
            'concerns': concerns,
            'overall_performance': self._get_performance_level(current_scores['overall']),
            'timestamp': datetime.now().isoformat()
        }

    def _calculate_current_scores(self, analysis: Dict) -> Dict:
        """Calculate current scores from analysis"""
        voice = analysis.get('voice_analysis', {})
        facial = analysis.get('facial_analysis', {})
        
        return {
            'communication': np.mean([
                voice.get('clarity_score', 0.5),
                voice.get('fluency_score', 0.5),
                facial.get('eye_contact_score', 0.5)
            ]) * 100,
            'confidence': np.mean([
                voice.get('confidence_score', 0.5),
                facial.get('facial_confidence', 0.5)
            ]) * 100,
            'overall': 75.0  # Placeholder
        }

    def _generate_real_time_suggestions(self, scores: Dict, analysis: Dict) -> List[str]:
        """Generate real-time suggestions"""
        suggestions = []
        
        if scores['communication'] < 70:
            suggestions.append("Try to speak more clearly and maintain eye contact")
        
        if scores['confidence'] < 70:
            suggestions.append("Speak with more confidence and conviction")
        
        return suggestions

    def _identify_immediate_concerns(self, scores: Dict) -> List[str]:
        """Identify immediate concerns"""
        concerns = []
        
        if scores['communication'] < 50:
            concerns.append("Communication skills need immediate attention")
        
        if scores['confidence'] < 50:
            concerns.append("Confidence level is very low")
        
        return concerns

    def _get_performance_level(self, score: float) -> str:
        """Get performance level based on score"""
        if score >= 90:
            return "Excellent"
        elif score >= 80:
            return "Very Good"
        elif score >= 70:
            return "Good"
        elif score >= 60:
            return "Satisfactory"
        else:
            return "Needs Improvement"

    def _calculate_final_scores(self, interview_id: str) -> Dict:
        """Calculate final scores for the interview"""
        if interview_id not in self.analysis_results:
            return {}
        
        analysis = self.analysis_results[interview_id]
        
        # Calculate averages
        voice_avg = np.mean([
            analysis['voice_analysis']['clarity_score'],
            analysis['voice_analysis']['fluency_score'],
            analysis['voice_analysis']['confidence_score']
        ])
        
        facial_avg = np.mean([
            analysis['facial_analysis']['eye_contact_score'],
            analysis['facial_analysis']['facial_confidence']
        ])
        
        # Overall scores
        overall_communication = (voice_avg * 0.6 + facial_avg * 0.4) * 100
        overall_confidence = facial_avg * 100
        
        return {
            'communication_skill_score': round(overall_communication, 2),
            'confidence_level': round(overall_confidence, 2),
            'technical_knowledge_score': 75.0,  # Placeholder
            'overall_performance': self._get_performance_level(overall_communication),
            'weak_areas': self._identify_weak_areas(analysis),
            'strengths': self._identify_strengths(analysis),
            'improvement_suggestions': self._generate_improvement_suggestions(analysis)
        }

    def _identify_weak_areas(self, analysis: Dict) -> List[str]:
        """Identify weak areas from analysis"""
        weak_areas = []
        
        voice_analysis = analysis.get('voice_analysis', {})
        facial_analysis = analysis.get('facial_analysis', {})
        
        if voice_analysis.get('clarity_score', 1.0) < 0.7:
            weak_areas.append("Voice clarity needs improvement")
        
        if facial_analysis.get('eye_contact_score', 1.0) < 0.7:
            weak_areas.append("Eye contact could be improved")
        
        if voice_analysis.get('filler_words_count', 0) > 5:
            weak_areas.append("Reduce use of filler words")
        
        return weak_areas

    def _identify_strengths(self, analysis: Dict) -> List[str]:
        """Identify strengths from analysis"""
        strengths = []
        
        voice_analysis = analysis.get('voice_analysis', {})
        facial_analysis = analysis.get('facial_analysis', {})
        
        if voice_analysis.get('clarity_score', 0.0) > 0.8:
            strengths.append("Clear and articulate speech")
        
        if facial_analysis.get('eye_contact_score', 0.0) > 0.8:
            strengths.append("Good eye contact maintained")
        
        if voice_analysis.get('confidence_score', 0.0) > 0.8:
            strengths.append("Confident speaking style")
        
        return strengths

    def _generate_improvement_suggestions(self, analysis: Dict) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = [
            "Practice speaking at a steady pace",
            "Work on maintaining consistent eye contact",
            "Reduce use of filler words like 'um' and 'uh'",
            "Practice technical explanations with friends or family",
            "Record yourself answering questions to identify areas for improvement"
        ]
        
        return suggestions[:3]
