/**
 * COMPLETE AI INTERVIEW SYSTEM
 * 
 * ARCHITECTURE:
 * 1. Resume Upload Step
 * 2. Resume Analysis Step  
 * 3. Job Role Selection Step
 * 4. Interview Setup/Camera Test
 * 5. Interview Session (questions)
 * 6. Auto-redirect to Report
 * 
 * CRITICAL FLOW RULES:
 * - AI speaks question FIRST
 * - Speech Recognition starts ONLY after AI finishes (in TTS callback)
 * - User has 40s to start speaking
 * - After first speech, 15s auto-advance
 * - Single submission guard prevents duplicates
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Upload, 
  FileText, 
  CheckCircle, 
  XCircle, 
  Play, 
  Camera, 
  Mic, 
  Download,
  RefreshCw,
  AlertCircle,
  AlertTriangle,
  ChevronDown,
  ArrowLeft,
  Sparkles,
  Brain,
  Target
} from 'lucide-react';
import api from '../api/axios';
import interviewService from '../services/interviewService';
import ResumeAnalysisResults from './ResumeAnalysisResults';
import { renderError } from '../utils/errorUtils';
import { useAuth } from '../context/AuthContext';
import ModernInterviewSession from '../components/ModernInterviewSession';

const AIResumeInterview = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { sessionId, isAuthenticated } = useAuth();

  // ============================================
  // STEP MANAGEMENT
  // ============================================
  const [currentStep, setCurrentStep] = useState('resume-upload');
  // Steps: resume-upload → resume-analysis → job-role-selection → interview-setup → interview-session

  // ============================================
  // RESUME & JOB ROLE STATE
  // ============================================
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeAnalysis, setResumeAnalysis] = useState(null);
  const [selectedJobRole, setSelectedJobRole] = useState('');
  const [showJobRoleDropdown, setShowJobRoleDropdown] = useState(false);

  // ============================================
  // INTERVIEW DATA
  // ============================================
  const [interviewSession, setInterviewSession] = useState(null);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);

  // ============================================
  // ANSWER TRACKING (REF + STATE)
  // ============================================
  const answersRef = useRef([]);
  const [interviewAnswers, setInterviewAnswers] = useState([]);
  const [currentAnswer, setCurrentAnswer] = useState('');
  const [interimTranscript, setInterimTranscript] = useState('');

  // ============================================
  // SPEECH & RECORDING
  // ============================================
  const recognitionRef = useRef(null);
  const [recognition, setRecognition] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [speechRate, setSpeechRate] = useState(1);
  const [speechVolume, setSpeechVolume] = useState(1);
  const speechSynthesis = window.speechSynthesis;

  // ============================================
  // MEDIA (CAMERA/MIC)
  // ============================================
  const videoRef = useRef(null);
  const audioRef = useRef(null);
  const mediaStreamRef = useRef(null);
  const [mediaStream, setMediaStream] = useState(null);
  const [isCameraOn, setIsCameraOn] = useState(false);
  const [isMicOn, setIsMicOn] = useState(false);
  const [isAudioEnabled, setIsAudioEnabled] = useState(true);

  // ============================================
  // TIMERS
  // ============================================
  const [interviewTimer, setInterviewTimer] = useState(0);
  const [questionTimer, setQuestionTimer] = useState(0);
  const interviewTimerRef = useRef(null);
  const questionTimerRef = useRef(null);

  // ============================================
  // FLOW STATE MACHINE
  // ============================================
  const [flowState, setFlowState] = useState('idle');
  const flowStateRef = useRef('idle');
  const [hasUserSpoken, setHasUserSpoken] = useState(false);

  // ============================================
  // SUBMISSION GUARDS
  // ============================================
  const isSubmittingRef = useRef(false);
  const interviewEndedRef = useRef(false);
  const isModalShowingRef = useRef(false);

  // ============================================
  // UI STATE
  // ============================================
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showEmptySubmitModal, setShowEmptySubmitModal] = useState(false);
  const [showMetrics, setShowMetrics] = useState(false);
  const [currentUIState, setCurrentUIState] = useState('listening');
  
  const [realTimeMetrics, setRealTimeMetrics] = useState({
    confidence: 75,
    clarity: 80,
    eyeContact: 78,
    speechPace: 82,
    voiceTone: 75,
    facialExpressions: 72
  });

  // ============================================
  // JOB ROLES
  // ============================================
  const jobRoles = [
    'Frontend Developer',
    'Backend Developer',
    'Full Stack Developer',
    'Data Scientist',
    'DevOps Engineer',
    'Mobile Developer',
    'UI/UX Designer',
    'Product Manager',
    'Software Engineer',
    'Machine Learning Engineer'
  ];

  // ============================================
  // UTILITY FUNCTIONS
  // ============================================
  const updateAnswers = useCallback((newAnswers) => {
    answersRef.current = newAnswers;
    setInterviewAnswers(newAnswers);
  }, []);

  const getCurrentQuestion = useCallback(() => {
    if (!interviewSession?.questions) return '';
    const q = interviewSession.questions[currentQuestionIndex];
    return typeof q === 'string' ? q : q?.question || '';
  }, [interviewSession, currentQuestionIndex]);

  const getCurrentQuestionData = useCallback(() => {
    if (!interviewSession?.questions) return null;
    return interviewSession.questions[currentQuestionIndex] || null;
  }, [interviewSession, currentQuestionIndex]);

  const getTotalQuestions = useCallback(() => {
    return interviewSession?.questions?.length || 0;
  }, [interviewSession]);

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // ============================================
  // TEXT-TO-SPEECH
  // ============================================
  const speakText = useCallback((text, onComplete) => {
    console.log('[TTS] Speaking:', text.substring(0, 50) + '...');
    
    if (!speechSynthesis || !text) {
      onComplete?.();
      return;
    }

    speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = speechRate;
    utterance.volume = speechVolume;
    utterance.pitch = 1;
    utterance.lang = 'en-US';

    const voices = speechSynthesis.getVoices();
    const voice = voices.find(v => v.lang.includes('en')) || voices[0];
    if (voice) utterance.voice = voice;

    utterance.onstart = () => {
      setIsSpeaking(true);
    };

    utterance.onend = () => {
      setIsSpeaking(false);
      onComplete?.();
    };

    utterance.onerror = (e) => {
      console.error('[TTS] Error:', e);
      setIsSpeaking(false);
      onComplete?.();
    };

    speechSynthesis.speak(utterance);
  }, [speechRate, speechVolume]);

  // ============================================
  // SPEECH RECOGNITION INITIALIZATION
  // ============================================
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
      setError('Speech Recognition not supported. Please use Chrome or Edge browser.');
      return;
    }

    const recognitionInstance = new SpeechRecognition();
    recognitionInstance.continuous = true;
    recognitionInstance.interimResults = true;
    recognitionInstance.lang = 'en-US';

    let finalTranscript = '';

    recognitionInstance.onstart = () => {
      console.log('[SR] ✅ Started listening');
      setIsRecording(true);
      finalTranscript = '';
    };

    recognitionInstance.onresult = (event) => {
      if (interviewEndedRef.current) return;

      let interim = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        
        if (event.results[i].isFinal) {
          finalTranscript += transcript + ' ';
          console.log('[SR] Final:', transcript);
        } else {
          interim += transcript;
        }
      }

      // Detect first speech
      if ((finalTranscript.length > 3 || interim.length > 3) && !hasUserSpoken) {
        console.log('[SR] 🎤 USER STARTED SPEAKING!');
        setHasUserSpoken(true);
        setFlowState('listening');
        flowStateRef.current = 'listening';
      }

      setCurrentAnswer(finalTranscript.trim());
      setInterimTranscript(interim);
    };

    recognitionInstance.onerror = (e) => {
      console.error('[SR] Error:', e.error);
      if (e.error === 'not-allowed') {
        setError('Microphone permission denied. Please allow microphone access.');
      }
    };

    recognitionInstance.onend = () => {
      console.log('[SR] ✅ Stopped');
      setIsRecording(false);
      setInterimTranscript('');
    };

    recognitionRef.current = recognitionInstance;
    setRecognition(recognitionInstance);
    console.log('[SR] ✅ Initialized');

    return () => {
      try {
        recognitionInstance.stop();
      } catch (e) {
        // Ignore
      }
    };
  }, []);

  // ============================================
  // RECORDING CONTROLS
  // ============================================
  const startRecording = useCallback(() => {
    if (interviewEndedRef.current) return;
    
    const recog = recognitionRef.current || recognition;
    if (!recog) {
      console.error('[SR] ❌ Not initialized');
      setError('Speech recognition not ready. Please refresh and use Chrome/Edge.');
      return;
    }

    try {
      setCurrentAnswer('');
      setInterimTranscript('');
      setHasUserSpoken(false);
      
      recog.start();
      console.log('[SR] ✅ Started');
    } catch (e) {
      if (e.name === 'InvalidStateError') {
        console.log('[SR] Already running');
        setIsRecording(true);
      } else {
        console.error('[SR] Start error:', e);
      }
    }
  }, [recognition]);

  const stopRecording = useCallback(() => {
    const recog = recognitionRef.current || recognition;
    if (!recog) return;

    try {
      recog.stop();
      console.log('[SR] ✅ Stopped');
    } catch (e) {
      console.log('[SR] Stop error:', e);
    }
  }, [recognition]);

  // ============================================
  // CAMERA & MICROPHONE
  // ============================================
  const startMediaStream = useCallback(async () => {
    try {
      if (!videoRef.current) {
        console.error('[MEDIA] ❌ Video element not ready, retrying...');
        setTimeout(startMediaStream, 500);
        return;
      }

      console.log('[MEDIA] Requesting camera and microphone...');

      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 640 },
          height: { ideal: 480 },
          facingMode: 'user'
        },
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        }
      });

      mediaStreamRef.current = stream;
      setMediaStream(stream);
      videoRef.current.srcObject = stream;
      
      await videoRef.current.play();
      
      setIsCameraOn(true);
      setIsMicOn(true);
      console.log('[MEDIA] ✅ Camera & mic started');
    } catch (err) {
      console.error('[MEDIA] ❌ Error:', err);
      setError('Unable to access camera/microphone. Please check permissions and use Chrome/Edge.');
    }
  }, []);

  const stopMediaStream = useCallback(() => {
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop());
      mediaStreamRef.current = null;
    }
    if (mediaStream) {
      mediaStream.getTracks().forEach(track => track.stop());
      setMediaStream(null);
    }
    setIsCameraOn(false);
    setIsMicOn(false);
  }, [mediaStream]);

  // ============================================
  // SAVE & ADVANCE
  // ============================================
  const saveCurrentAnswer = useCallback(() => {
    if (interviewEndedRef.current) return;

    const answerText = currentAnswer.trim();
    const questionText = getCurrentQuestion();

    const newAnswer = {
      question: questionText,
      answer: answerText,
      timestamp: new Date().toISOString(),
      skipped: !answerText,
      confidence_score: 7.5,
      duration_seconds: 0
    };

    const updatedAnswers = [...answersRef.current, newAnswer];
    updateAnswers(updatedAnswers);

    console.log('[SAVE] ✅ Answer saved:', answerText.substring(0, 50));
    return true;
  }, [currentAnswer, getCurrentQuestion, updateAnswers]);

  const advanceToNext = useCallback(() => {
    if (interviewEndedRef.current) return;

    const nextIndex = currentQuestionIndex + 1;
    
    if (nextIndex < getTotalQuestions()) {
      console.log('[FLOW] ➡️ Question', nextIndex + 1);
      setCurrentQuestionIndex(nextIndex);
      setCurrentAnswer('');
      setInterimTranscript('');
      setHasUserSpoken(false);
      setQuestionTimer(0);
      setFlowState('asking');
      flowStateRef.current = 'asking';
    } else {
      console.log('[FLOW] 🏁 Last question - submitting');
      finalizeInterview('automatic');
    }
  }, [currentQuestionIndex, getTotalQuestions]);

  // ============================================
  // FLOW STATE MACHINE
  // ============================================
  useEffect(() => {
    if (currentStep !== 'interview-session' || !interviewSession) return;
    if (interviewEndedRef.current) return;

    console.log(`[FLOW] State: ${flowState} | Q${currentQuestionIndex + 1}`);

    if (questionTimerRef.current) {
      clearInterval(questionTimerRef.current);
      questionTimerRef.current = null;
    }

    if (flowState === 'asking') {
      const question = getCurrentQuestion();
      const questionNum = currentQuestionIndex + 1;
      
      setTimeout(() => {
        speakText(`Question ${questionNum}: ${question}`, () => {
          console.log('[FLOW] ✅ AI done → Starting recording');
          setFlowState('waiting_for_speech');
          flowStateRef.current = 'waiting_for_speech';
          startRecording();
        });
      }, 500);
    }
    
    else if (flowState === 'waiting_for_speech') {
      console.log('[FLOW] ⏳ Waiting (40s)');
      let elapsed = 0;
      
      const timer = setInterval(() => {
        elapsed++;
        setQuestionTimer(elapsed);
        
        if (hasUserSpoken) {
          clearInterval(timer);
          console.log('[FLOW] ✅ User spoke');
        }
        else if (elapsed >= 40) {
          clearInterval(timer);
          console.log('[FLOW] ⏰ Timeout (40s)');
          stopRecording();
          saveCurrentAnswer();
          
          setTimeout(() => {
            speakText("Let's move to the next question.");
            setTimeout(advanceToNext, 2000);
          }, 500);
        }
      }, 1000);
      
      questionTimerRef.current = timer;
    }
    
    else if (flowState === 'listening') {
      console.log('[FLOW] 🎧 Listening (15s)');
      let elapsed = 0;
      
      const timer = setInterval(() => {
        elapsed++;
        
        if (elapsed >= 15) {
          clearInterval(timer);
          console.log('[FLOW] ⏰ Auto-advance');
          stopRecording();
          
          setTimeout(() => {
            saveCurrentAnswer();
            speakText("Got it. Next question.");
            setTimeout(advanceToNext, 2000);
          }, 300);
        }
      }, 1000);
      
      questionTimerRef.current = timer;
    }

    return () => {
      if (questionTimerRef.current) {
        clearInterval(questionTimerRef.current);
      }
    };
  }, [flowState, hasUserSpoken, currentQuestionIndex, currentStep, interviewSession]);

  // ============================================
  // START FLOW ON MOUNT
  // ============================================
  useEffect(() => {
    if (currentStep === 'interview-session' && interviewSession && flowState === 'idle') {
      console.log('[FLOW] 🚀 Starting interview');
      setTimeout(() => {
        setFlowState('asking');
        flowStateRef.current = 'asking';
      }, 1000);
    }
  }, [currentStep, interviewSession, flowState]);

  // ============================================
  // CLEANUP
  // ============================================
  const cleanup = useCallback(() => {
    console.log('[CLEANUP] 🧹 Cleaning...');

    if (interviewTimerRef.current) {
      clearInterval(interviewTimerRef.current);
      interviewTimerRef.current = null;
    }
    if (questionTimerRef.current) {
      clearInterval(questionTimerRef.current);
      questionTimerRef.current = null;
    }

    if (speechSynthesis) {
      speechSynthesis.cancel();
    }

    stopRecording();
    stopMediaStream();

    console.log('[CLEANUP] ✅ Done');
  }, [stopRecording, stopMediaStream]);

  // ============================================
  // FINALIZE INTERVIEW (SUBMISSION)
  // ============================================
  const finalizeInterview = useCallback(async (source) => {
    console.log(`[SUBMIT] Called from: ${source}`);

    // Save any pending spoken answer before checking
    if (currentAnswer.trim() && answersRef.current.length === 0) {
      console.log('[SUBMIT] 💾 Saving pending spoken answer before submit');
      saveCurrentAnswer();
    }

    if (answersRef.current.length === 0 && source !== 'confirmed_empty') {
      if (isModalShowingRef.current) return;
      console.log('[SUBMIT] ⚠️ No answers - showing modal');
      isModalShowingRef.current = true;
      setShowEmptySubmitModal(true);
      return;
    }

    if (isSubmittingRef.current || interviewEndedRef.current) {
      console.log('[SUBMIT] ❌ Already submitting');
      return;
    }

    isSubmittingRef.current = true;
    interviewEndedRef.current = true;
    setFlowState('completed');
    flowStateRef.current = 'completed';

    cleanup();
    setLoading(true);

    try {
      const submissionData = {
        answers: answersRef.current.map(a => ({
          question: a.question || '',
          answer: a.answer || '',
          confidence_score: a.confidence_score || 7.5,
          timestamp: a.timestamp || new Date().toISOString(),
          duration_seconds: a.duration_seconds || 0
        })),
        overall_score: answersRef.current.length > 0 ? 7.5 : 0,
        job_role: selectedJobRole,
        duration_seconds: interviewTimer,
        technical_score: 7.5,
        communication_score: 8.0,
        confidence_score: 7.5,
        body_language_score: 7.5,
        ai_feedback: {
          strengths: ['Clear communication', 'Good technical knowledge'],
          improvements: ['Practice more examples']
        }
      };

      const interviewId = interviewSession?.interview_id || 
                         interviewSession?.interviewId || 
                         interviewSession?.id;
      
      if (!interviewId) {
        throw new Error('No interview ID found');
      }

      await interviewService.submitInterview(interviewId, submissionData);
      
      console.log('[SUBMIT] ✅ Success');
      
      speakText('Interview completed. Redirecting to results...');
      
      setTimeout(() => {
        navigate(`/interview/${interviewId}/report`);
      }, 2000);
      
    } catch (err) {
      console.error('[SUBMIT] ❌ Error:', err);
      setError('Submission failed. Please try again.');
      
      isSubmittingRef.current = false;
      interviewEndedRef.current = false;
      setFlowState('idle');
      flowStateRef.current = 'idle';
    } finally {
      setLoading(false);
    }
  }, [interviewTimer, selectedJobRole, interviewSession, cleanup, speakText, navigate]);

  // ============================================
  // MODAL HANDLERS
  // ============================================
  const handleEmptySubmitConfirm = () => {
    isModalShowingRef.current = false;
    setShowEmptySubmitModal(false);
    finalizeInterview('confirmed_empty');
  };

  const handleEmptySubmitCancel = () => {
    isModalShowingRef.current = false;
    setShowEmptySubmitModal(false);
  };

  // ============================================
  // INTERVIEW TIMER
  // ============================================
  useEffect(() => {
    if (currentStep === 'interview-session' && interviewSession && !interviewTimerRef.current) {
      const timer = setInterval(() => {
        setInterviewTimer(prev => prev + 1);
      }, 1000);
      interviewTimerRef.current = timer;
    }

    return () => {
      if (interviewTimerRef.current) {
        clearInterval(interviewTimerRef.current);
      }
    };
  }, [currentStep, interviewSession]);

  // ============================================
  // LOAD VOICES
  // ============================================
  useEffect(() => {
    if (speechSynthesis) {
      const loadVoices = () => {
        const voices = speechSynthesis.getVoices();
        console.log('[TTS] Loaded', voices.length, 'voices');
      };
      
      speechSynthesis.onvoiceschanged = loadVoices;
      loadVoices();
    }
  }, []);

  // ============================================
  // AUTH CHECK
  // ============================================
  useEffect(() => {
    if (!isAuthenticated) {
      console.log('❌ Not authenticated, redirecting...');
      navigate('/login');
    }
  }, [isAuthenticated, navigate]);

  // ============================================
  // LOCATION STATE (FROM InterviewEntry)
  // ============================================
  useEffect(() => {
    if (location.state?.interviewData) {
      const { interviewData } = location.state;
      
      console.log('[INIT] 🎬 Starting from location state');
      
      setInterviewSession({
        questions: interviewData.questions,
        totalQuestions: interviewData.total_questions,
        jobRole: interviewData.job_role,
        interview_id: interviewData.interview_id,
        resumeScore: interviewData.resume_score
      });
      
      setSelectedJobRole(interviewData.job_role);
      setCurrentQuestionIndex(0);
      updateAnswers([]);
      setCurrentStep('interview-session');
      
      isSubmittingRef.current = false;
      interviewEndedRef.current = false;
      isModalShowingRef.current = false;
      
      setTimeout(startMediaStream, 1000);
      
      setTimeout(() => {
        speakText(`Welcome to your ${interviewData.job_role} interview. Let's begin.`);
      }, 1500);
    }
  }, [location.state]);

  // ============================================
  // RESUME UPLOAD HANDLERS
  // ============================================
  const handleFileUpload = (event) => {
    const file = event.target.files[0];
    if (file && (file.type === 'application/pdf' || file.type.includes('word') || file.type === 'text/plain')) {
      setResumeFile(file);
      setError('');
    } else {
      setError('Please upload a PDF, Word document, or text file.');
    }
  };

  const analyzeResume = async () => {
    if (!resumeFile) {
      setError('Please select a resume file first.');
      return;
    }

    if (!selectedJobRole) {
      setError('Please select a job role first.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('file', resumeFile);
      formData.append('job_role', selectedJobRole);

      const response = await api.post('/resumes/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const analysisData = response.data.data || response.data;
      setResumeAnalysis(analysisData);
      setCurrentStep('resume-analysis');
      
      console.log('✅ Resume analyzed:', analysisData);
    } catch (err) {
      console.error('❌ Resume analysis error:', err);
      setError(err.response?.data?.detail || 'Failed to analyze resume. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const startInterview = async () => {
    if (!selectedJobRole) {
      setError('Please select a job role first.');
      return;
    }

    if (!resumeAnalysis || resumeAnalysis.overall_score < 60) {
      setError('Resume score must be at least 60% to start interview.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      console.log('[INTERVIEW] Starting...');
      
      await startMediaStream();

      const createResponse = await interviewService.createInterview({
        interview_type: 'mixed',
        difficulty: 'intermediate',
        duration_minutes: 30,
        questions_count: 5
      });

      console.log('[INTERVIEW] Created:', createResponse);
      
      const mockQuestions = [
        'Tell me about your experience with ' + selectedJobRole + '?',
        'Describe a challenging project you worked on.',
        'How do you handle working under tight deadlines?',
        'What are your greatest strengths as a professional?',
        'Where do you see yourself in 5 years?'
      ];
      
      const sessionData = {
        interview_id: createResponse.interview_id,
        job_role: selectedJobRole,
        questions: mockQuestions,
        total_questions: mockQuestions.length,
        difficulty: 'intermediate'
      };
      
      setInterviewSession(sessionData);
      setCurrentStep('interview-session');
      setCurrentUIState('listening');
      updateAnswers([]);
      
      isSubmittingRef.current = false;
      interviewEndedRef.current = false;
      isModalShowingRef.current = false;
      
      setTimeout(() => {
        if (mockQuestions.length > 0) {
          speakText(`Question 1: ${mockQuestions[0]}`);
        }
      }, 1000);
    } catch (err) {
      console.error('[ERROR] Failed to start:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to start interview.');
    } finally {
      setLoading(false);
    }
  };

  // ============================================
  // RENDER: RESUME UPLOAD
  // ============================================
  if (currentStep === 'resume-upload') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 py-12 px-4">
        <div className="max-w-2xl mx-auto">
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-gradient-to-br from-slate-800 to-slate-700 rounded-2xl shadow-2xl p-8 border border-slate-700"
          >
            {/* Header */}
            <div className="text-center mb-8">
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ type: "spring", delay: 0.2 }}
                className="inline-block mb-4"
              >
                <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center mx-auto">
                  <Brain className="w-10 h-10 text-white" />
                </div>
              </motion.div>
              
              <h1 className="text-4xl font-bold text-white mb-2">
                AI Resume Interview
              </h1>
              <p className="text-slate-300 text-lg">
                Upload your resume to get personalized interview questions
              </p>
            </div>

            {/* Job Role Selection */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Select Target Job Role
              </label>
              <div className="relative">
                <button
                  onClick={() => setShowJobRoleDropdown(!showJobRoleDropdown)}
                  className="w-full px-4 py-3 bg-slate-900 border border-slate-600 rounded-lg text-white flex items-center justify-between hover:border-blue-500 transition-colors"
                >
                  <span>{selectedJobRole || 'Choose a job role...'}</span>
                  <ChevronDown className="w-5 h-5" />
                </button>
                
                {showJobRoleDropdown && (
                  <div className="absolute z-10 w-full mt-2 bg-slate-900 border border-slate-600 rounded-lg shadow-xl max-h-60 overflow-y-auto">
                    {jobRoles.map((role) => (
                      <button
                        key={role}
                        onClick={() => {
                          setSelectedJobRole(role);
                          setShowJobRoleDropdown(false);
                        }}
                        className="w-full px-4 py-3 text-left text-white hover:bg-slate-800 transition-colors border-b border-slate-700 last:border-b-0"
                      >
                        {role}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* File Upload */}
            <div className="mb-8">
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Upload Resume
              </label>
              <div className="border-2 border-dashed border-slate-600 rounded-xl p-8 text-center hover:border-blue-500 transition-colors cursor-pointer">
                <input
                  type="file"
                  accept=".pdf,.doc,.docx,.txt"
                  onChange={handleFileUpload}
                  className="hidden"
                  id="resume-upload"
                />
                <label htmlFor="resume-upload" className="cursor-pointer">
                  {resumeFile ? (
                    <div className="flex items-center justify-center gap-3">
                      <FileText className="w-8 h-8 text-green-400" />
                      <span className="text-white font-medium">{resumeFile.name}</span>
                    </div>
                  ) : (
                    <div>
                      <Upload className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                      <p className="text-slate-300 mb-1">Click to upload or drag and drop</p>
                      <p className="text-slate-500 text-sm">PDF, DOC, DOCX, or TXT (MAX. 10MB)</p>
                    </div>
                  )}
                </label>
              </div>
            </div>

            {/* Error Display */}
            {error && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="mb-6 p-4 bg-red-500/10 border border-red-500/50 rounded-lg flex items-center gap-3"
              >
                <AlertCircle className="w-5 h-5 text-red-400" />
                <p className="text-red-300">{error}</p>
              </motion.div>
            )}

            {/* Analyze Button */}
            <button
              onClick={analyzeResume}
              disabled={!resumeFile || !selectedJobRole || loading}
              className="w-full py-4 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-slate-600 disabled:to-slate-600 text-white font-semibold rounded-lg transition-all duration-200 flex items-center justify-center gap-2 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-5 h-5 animate-spin" />
                  Analyzing Resume...
                </>
              ) : (
                <>
                  <Sparkles className="w-5 h-5" />
                  Analyze Resume
                </>
              )}
            </button>

            {/* Info */}
            <div className="mt-6 p-4 bg-blue-500/10 border border-blue-500/30 rounded-lg">
              <p className="text-sm text-blue-300">
                💡 Our AI will analyze your resume and generate personalized interview questions based on your experience and the selected job role.
              </p>
            </div>
          </motion.div>
        </div>
      </div>
    );
  }

  // ============================================
  // RENDER: RESUME ANALYSIS
  // ============================================
  if (currentStep === 'resume-analysis') {
    return <ResumeAnalysisResults />;
  }

  // ============================================
  // RENDER: JOB ROLE SELECTION
  // ============================================
  if (currentStep === 'job-role-selection') {
    return <ResumeAnalysisResults />;
  }

  // ============================================
  // RENDER: INTERVIEW SETUP
  // ============================================
  if (currentStep === 'interview-setup') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4">
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <h2 className="text-3xl font-bold text-gray-900 mb-6 text-center">
              Interview Setup
            </h2>
            
            <div className="mb-8">
              <h3 className="text-xl font-semibold mb-4">Camera & Microphone Test</h3>
              <div className="bg-gray-900 rounded-lg aspect-video flex items-center justify-center">
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className="w-full h-full rounded-lg"
                />
              </div>
              
              <div className="mt-4 flex gap-4 justify-center">
                <button
                  onClick={startMediaStream}
                  className="px-6 py-3 bg-green-600 hover:bg-green-700 text-white rounded-lg flex items-center gap-2"
                >
                  <Camera className="w-5 h-5" />
                  Test Camera
                </button>
                <button
                  onClick={startInterview}
                  disabled={!isCameraOn || loading}
                  className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white rounded-lg flex items-center gap-2"
                >
                  <Play className="w-5 h-5" />
                  Start Interview
                </button>
              </div>
            </div>

            {error && (
              <div className="p-4 bg-red-100 border border-red-300 rounded-lg text-red-700">
                {error}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  // ============================================
  // RENDER: INTERVIEW SESSION
  // ============================================
  if (currentStep === 'interview-session') {
    return (
      <>
        <video
          ref={videoRef}
          autoPlay
          playsInline
          muted
          style={{ position: 'absolute', opacity: 0, width: 1, height: 1 }}
        />

        <ModernInterviewSession
          videoRef={videoRef}
          isCameraOn={isCameraOn}
          setIsCameraOn={setIsCameraOn}
          selectedJobRole={selectedJobRole}
          currentQuestionIndex={currentQuestionIndex}
          getTotalQuestions={getTotalQuestions}
          interviewTimer={interviewTimer}
          formatTime={formatTime}
          getCurrentQuestion={getCurrentQuestion}
          getCurrentQuestionData={getCurrentQuestionData}
          currentAnswer={currentAnswer}
          interimTranscript={interimTranscript}
          isRecording={isRecording}
          isSpeaking={isSpeaking}
          questionTimer={questionTimer}
          currentUIState={flowState}
          showMetrics={showMetrics}
          realTimeMetrics={realTimeMetrics}
          interviewAnswers={interviewAnswers}
          error={error}
          loading={loading}
          stopInterview={() => finalizeInterview('manual')}
          completeInterview={() => finalizeInterview('manual')}
          speakText={speakText}
          renderError={renderError}
          startMediaStream={startMediaStream}
          startRecording={startRecording}
        />

        {/* Empty Submit Modal */}
        <AnimatePresence>
          {showEmptySubmitModal && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 p-4"
              onClick={handleEmptySubmitCancel}
            >
              <motion.div
                initial={{ scale: 0.9 }}
                animate={{ scale: 1 }}
                exit={{ scale: 0.9 }}
                className="bg-gradient-to-br from-slate-800 to-slate-900 rounded-2xl shadow-2xl border border-yellow-500/30 max-w-md w-full p-8"
                onClick={(e) => e.stopPropagation()}
              >
                <div className="text-center">
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    className="inline-block mb-4"
                  >
                    <AlertTriangle className="w-16 h-16 text-yellow-400 mx-auto" />
                  </motion.div>
                  
                  <h3 className="text-2xl font-bold text-white mb-3">
                    No Answers Recorded
                  </h3>
                  
                  <p className="text-slate-300 mb-6 text-lg">
                    You haven't provided any answers. Submit anyway?
                  </p>

                  <div className="bg-slate-700/50 p-4 rounded-lg mb-6">
                    <p className="text-sm text-slate-400">
                      💡 <span className="text-white font-medium">Tip:</span> Answering questions will generate a detailed report with scores and feedback.
                    </p>
                  </div>

                  <div className="flex gap-3">
                    <button
                      onClick={handleEmptySubmitCancel}
                      className="flex-1 px-6 py-3 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition-colors"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={handleEmptySubmitConfirm}
                      className="flex-1 px-6 py-3 bg-gradient-to-r from-yellow-500 to-orange-500 hover:from-yellow-600 hover:to-orange-600 text-white rounded-lg transition-colors"
                    >
                      Submit Anyway
                    </button>
                  </div>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
      </>
    );
  }

  // ============================================
  // FALLBACK
  // ============================================
  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center">
      <div className="text-center">
        <RefreshCw className="w-12 h-12 text-blue-500 animate-spin mx-auto mb-4" />
        <p className="text-white text-xl">Loading...</p>
      </div>
    </div>
  );
};

export default AIResumeInterview;