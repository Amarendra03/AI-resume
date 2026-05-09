import api from '../api/axios';

/**
 * Interview Service - Handles all interview-related API calls
 */

class InterviewService {
  /**
   * Create a new interview session
   * @param {Object} params - Interview configuration
   * @param {string} params.interview_type - Type of interview (technical, behavioral, mixed)
   * @param {string} params.difficulty - Difficulty level (beginner, intermediate, advanced)
   * @param {number} params.duration_minutes - Interview duration in minutes
   * @param {number} params.questions_count - Number of questions
   * @returns {Promise} Interview session data
   */
  async createInterview({ 
    interview_type = 'mixed', 
    difficulty = 'intermediate', 
    duration_minutes = 30,
    questions_count = 5 
  }) {
    try {
      const response = await api.post('/interview/', {
        interview_type,
        difficulty,
        duration_minutes,
        questions_count
      });
      
      return response.data;
    } catch (error) {
      console.error('Error creating interview:', error);
      throw error;
    }
  }

  /**
   * Submit interview results
   * @param {string} interviewId - Interview ID
   * @param {Object} data - Interview results data
   * @returns {Promise} Submission response
   */
  async submitInterview(interviewId, data) {
    try {
      const payload = {
        answers: data.answers || [],
        overall_score: data.overall_score ?? 0,
        technical_score: data.technical_score ?? 0,
        communication_score: data.communication_score ?? 0,
        confidence_score: data.confidence_score ?? 0,
        body_language_score: data.body_language_score ?? 0,
        duration_seconds: data.duration_seconds ?? 0,
        job_role: data.job_role || '',
        ai_feedback: data.ai_feedback || {},
        facial_expression_analysis: data.facial_expression_analysis || {},
        voice_tone_analysis: data.voice_tone_analysis || {},
        confidence_indicators: data.confidence_indicators || {},
        improvement_suggestions: data.improvement_suggestions || []
      };
      
      console.log('📤 Submitting interview payload:', JSON.stringify(payload, null, 2));
      
      const response = await api.post(`/interview/${interviewId}/submit`, payload);
      
      return response.data;
    } catch (error) {
      console.error('❌ Error submitting interview:', error);
      if (error.response) {
        console.error('❌ Response status:', error.response.status);
        console.error('❌ Response data:', JSON.stringify(error.response.data, null, 2));
        console.error('❌ Response headers:', error.response.headers);
      }
      throw error;
    }
  }

  /**
   * Get all interviews for the current user
   * @param {Object} params - Query parameters
   * @param {string} params.status - Filter by status (optional)
   * @param {number} params.limit - Limit number of results
   * @returns {Promise} List of interviews
   */
  async getInterviews({ status = null, limit = 10 } = {}) {
    try {
      const params = new URLSearchParams();
      if (status) params.append('status', status);
      if (limit) params.append('limit', limit);
      
      const response = await api.get(`/interview/?${params.toString()}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching interviews:', error);
      throw error;
    }
  }

  /**
   * Get specific interview by ID
   * @param {string} interviewId - Interview ID
   * @returns {Promise} Interview details
   */
  async getInterview(interviewId) {
    try {
      const response = await api.get(`/interview/${interviewId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching interview:', error);
      throw error;
    }
  }

  /**
   * Start interview (legacy endpoint support)
   * Creates interview session and returns questions
   * @param {Object} params - Interview start parameters
   * @returns {Promise} Interview session data
   */
  async startInterview(params = {}) {
    // For backward compatibility, create interview and return session
    return this.createInterview(params);
  }

  /**
   * Submit interview answers (legacy endpoint support)
   * @param {Object} data - Interview submission data
   * @returns {Promise} Submission response
   */
  async submit(data) {
    const interviewId = data.interview_id || data.interviewId;
    
    if (!interviewId) {
      throw new Error('Interview ID is required for submission');
    }
    
    // Calculate scores from answers if not provided
    const answers = data.answers || [];
    const overall_score = data.overall_score || this.calculateOverallScore(answers);
    
    return this.submitInterview(interviewId, {
      answers: answers.map(answer => ({
        question: answer.question || '',
        answer: answer.answer || '',
        duration_seconds: answer.duration_seconds || 0,
        confidence_score: answer.confidence_score || 0,
        timestamp: answer.timestamp || new Date().toISOString()
      })),
      overall_score,
      technical_score: data.technical_score,
      communication_score: data.communication_score,
      confidence_score: data.confidence_score,
      body_language_score: data.body_language_score,
      ai_feedback: data.ai_feedback,
      facial_expression_analysis: data.facial_expression_analysis,
      voice_tone_analysis: data.voice_tone_analysis,
      confidence_indicators: data.confidence_indicators,
      improvement_suggestions: data.improvement_suggestions
    });
  }

  /**
   * Calculate overall score from answers
   * @private
   * @param {Array} answers - Interview answers
   * @returns {number} Overall score (0-10)
   */
  calculateOverallScore(answers) {
    if (!answers || answers.length === 0) return 0;
    
    const avgConfidence = answers.reduce((sum, ans) => 
      sum + (ans.confidence_score || 0), 0) / answers.length;
    
    // Convert to 0-10 scale
    return Math.min(10, Math.max(0, avgConfidence));
  }
}

// Export singleton instance
export default new InterviewService();
