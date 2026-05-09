import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Square, CheckCircle, Volume2, Sparkles, Clock } from 'lucide-react';
import FloatingCamera from './FloatingCamera';
import VoiceWaveform from './VoiceWaveform';
import CircularTimer from './CircularTimer';
import StateIndicator from './StateIndicator';

const ModernInterviewSession = ({
  videoRef, isCameraOn, selectedJobRole, currentQuestionIndex, getTotalQuestions,
  interviewTimer, formatTime, getCurrentQuestion, getCurrentQuestionData,
  currentAnswer, interimTranscript, isRecording, isSpeaking, questionTimer,
  realTimeMetrics, interviewAnswers, error, loading, currentUIState, showMetrics,
  stopInterview, completeInterview, speakText, renderError, setIsCameraOn,
  startMediaStream, startRecording
}) => {
  return (
    <div className="h-screen bg-gradient-to-br from-gray-900 via-black to-gray-900 relative overflow-hidden flex flex-col">
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute w-96 h-96 bg-primary-500/5 rounded-full blur-3xl top-20 left-20 animate-pulse"></div>
        <div className="absolute w-96 h-96 bg-purple-500/5 rounded-full blur-3xl bottom-20 right-20 animate-pulse" style={{ animationDelay: '1s' }}></div>
      </div>

      <FloatingCamera videoRef={videoRef} isCameraOn={isCameraOn} onClose={() => setIsCameraOn(false)} />

      {/* Debug: Camera status indicator */}
      <div className="fixed top-4 left-4 z-50 bg-black/90 text-white px-4 py-2 rounded-lg text-xs space-y-1 border border-gray-700">
        <div>📹 Camera: {isCameraOn ? '✅ ON' : '❌ OFF'}</div>
        <div>🎬 Video Element: {videoRef?.current ? '✅ Ready' : '❌ Not Ready'}</div>
        <div>🎥 Stream: {videoRef?.current?.srcObject ? '✅ Connected' : '❌ No Stream'}</div>
        <div>🎤 Recording: {isRecording ? '✅ Active' : '⏸️ Idle'}</div>
      </div>

      <div className="relative z-10 max-w-6xl mx-auto px-6 py-4 flex-1 flex flex-col overflow-hidden">
        <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex items-center justify-between mb-4 flex-shrink-0">
          <div className="flex items-center gap-4">
            <div>
              <h1 className="text-xl font-bold text-white">AI Interview</h1>
              <p className="text-gray-400 text-xs">{selectedJobRole}</p>
            </div>
            <StateIndicator state={currentUIState} />
          </div>
          <div className="flex items-center gap-4">
            <div className="text-center">
              <div className="text-xs text-gray-400">Question</div>
              <div className="text-lg font-bold text-primary-400">{currentQuestionIndex + 1} / {getTotalQuestions()}</div>
            </div>
            <div className="text-center">
              <div className="text-xs text-gray-400">Duration</div>
              <div className="text-lg font-bold text-white flex items-center gap-1">
                <Clock className="w-3 h-3" />{formatTime(interviewTimer)}
              </div>
            </div>
          </div>
        </motion.div>

        <div className="grid grid-cols-3 gap-4 flex-1 min-h-0">
          <div className="col-span-2 flex flex-col gap-3">
            <AnimatePresence mode="wait">
              <motion.div key={currentQuestionIndex} initial={{ opacity: 0, x: -50 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 50 }} transition={{ duration: 0.3 }} className="flex-shrink-0">
                <div className="bg-gradient-to-br from-gray-800/50 to-gray-900/50 backdrop-blur-xl rounded-2xl p-4 border border-gray-700/50">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary-500 to-purple-500 flex items-center justify-center flex-shrink-0">
                      <Sparkles className="w-5 h-5 text-white" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-xs font-medium text-gray-400">AI Interviewer</span>
                        {getCurrentQuestionData() && typeof getCurrentQuestionData() === 'object' && (
                          <span className="px-2 py-0.5 bg-purple-500/20 text-purple-300 text-xs rounded-full border border-purple-500/30">
                            {getCurrentQuestionData().type}
                          </span>
                        )}
                      </div>
                      <p className="text-base text-white leading-relaxed">{getCurrentQuestion()}</p>
                      <button onClick={() => speakText(getCurrentQuestion())} disabled={isSpeaking} className="mt-2 text-xs text-primary-400 hover:text-primary-300 flex items-center gap-1 transition-colors disabled:opacity-50">
                        <Volume2 className="w-3 h-3" />{isSpeaking ? 'Playing...' : 'Replay'}
                      </button>
                    </div>
                  </div>
                </div>
              </motion.div>
            </AnimatePresence>

            <div className="flex-shrink-0">
              <VoiceWaveform isRecording={isRecording} isSpeaking={isRecording} isAISpeaking={isSpeaking} />
            </div>

            <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} className="bg-gray-800/30 backdrop-blur-sm rounded-2xl p-4 border border-gray-700/50 flex-1 min-h-0 overflow-y-auto">
              <h3 className="text-xs font-medium text-gray-400 mb-2">Your Response</h3>
              <div className="space-y-2">
                {currentAnswer && <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}><p className="text-white text-sm leading-relaxed">{currentAnswer}</p></motion.div>}
                {interimTranscript && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-purple-300 text-sm italic">{interimTranscript}</motion.p>}
                {!currentAnswer && !interimTranscript && <p className="text-gray-500 text-sm italic">{isRecording ? 'Listening...' : 'Waiting for response...'}</p>}
              </div>
              <div className="mt-3 pt-3 border-t border-gray-700/50">
                <span className="text-xs text-gray-500">{currentAnswer.split(/\s+/).filter(w => w).length} words</span>
              </div>
            </motion.div>
          </div>

          <div className="flex flex-col gap-3">
            <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} className="flex flex-col items-center justify-center bg-gray-800/30 backdrop-blur-sm rounded-2xl p-4 border border-gray-700/50">
              <CircularTimer currentTime={questionTimer} maxTime={40} isActive={isRecording} />
              <p className="text-xs text-gray-400 mt-2">Auto-submit</p>
            </motion.div>

            <AnimatePresence>
              {showMetrics ? (
                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 20 }} className="bg-gray-800/30 backdrop-blur-sm rounded-2xl p-3 border border-gray-700/50 flex-1 overflow-y-auto">
                  <h3 className="text-xs font-semibold text-white mb-3 flex items-center gap-1">
                    <span className="w-1 h-4 bg-primary-500 rounded-full"></span>Metrics
                  </h3>
                  <div className="space-y-2">
                    {[
                      { label: 'Confidence', value: realTimeMetrics.confidence },
                      { label: 'Clarity', value: realTimeMetrics.clarity },
                      { label: 'Eye Contact', value: realTimeMetrics.eyeContact },
                      { label: 'Pace', value: realTimeMetrics.speechPace },
                      { label: 'Tone', value: realTimeMetrics.voiceTone }
                    ].map((metric) => (
                      <div key={metric.label} className="flex items-center gap-2">
                        <span className="text-xs text-gray-400 w-20">{metric.label}</span>
                        <div className="flex-1 bg-gray-700/50 rounded-full h-1.5">
                          <motion.div initial={{ width: 0 }} animate={{ width: `${metric.value}%` }} transition={{ duration: 0.5 }} className={`h-1.5 rounded-full ${metric.value >= 80 ? 'bg-green-500' : metric.value >= 60 ? 'bg-yellow-500' : 'bg-red-500'}`} />
                        </div>
                        <span className="text-xs font-medium text-white w-8">{metric.value}</span>
                      </div>
                    ))}
                  </div>
                </motion.div>
              ) : (
                <div className="bg-gray-800/20 backdrop-blur-sm rounded-2xl p-3 border border-gray-700/30 flex-1 flex items-center justify-center">
                  <p className="text-xs text-gray-500 text-center">Metrics will appear<br/>after answering</p>
                </div>
              )}
            </AnimatePresence>
          </div>
        </div>

        <AnimatePresence>
          {error && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 20 }} className="mt-3 p-3 bg-red-500/10 border border-red-500/30 rounded-xl flex-shrink-0">
              <p className="text-red-300 text-xs">{renderError(error)}</p>
            </motion.div>
          )}
        </AnimatePresence>

        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="flex items-center justify-between gap-3 mt-3 flex-shrink-0">
          <div className="flex gap-2">
            <button onClick={stopInterview} className="px-4 py-2 bg-accent-600/20 hover:bg-accent-600/30 text-accent-400 rounded-lg border border-accent-500/30 transition-all flex items-center gap-2 text-sm font-medium">
              <CheckCircle className="w-3 h-3" />Submit
            </button>
            {currentQuestionIndex + 1 >= getTotalQuestions() && (
              <motion.button initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} onClick={completeInterview} disabled={loading} className="px-4 py-2 bg-gradient-to-r from-primary-600 to-purple-600 hover:from-primary-500 hover:to-purple-500 text-white rounded-lg transition-all flex items-center gap-2 text-sm font-medium disabled:opacity-50">
                <CheckCircle className="w-3 h-3" />Complete
              </motion.button>
            )}
          </div>
          {interviewAnswers.length > 0 && (
            <div className="text-xs text-gray-400">{interviewAnswers.length} answer{interviewAnswers.length > 1 ? 's' : ''} recorded</div>
          )}
        </motion.div>
      </div>
    </div>
  );
};

export default ModernInterviewSession;
