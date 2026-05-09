/**
 * Trends Analysis Service
 * Fetches and manages interview performance trends data
 */

import api from '../api/axios';

const trendsService = {
  /**
   * Fetch trends analysis for current user
   * @returns {Promise} Trends data with direction, areas, and summary
   */
  getTrendsAnalysis: async () => {
    try {
      const response = await api.get('/interview/trends-analysis');
      return response.data?.data || null;
    } catch (error) {
      console.error('Error fetching trends analysis:', error);
      throw error;
    }
  },

  /**
   * Format trend direction for display
   * @param {string} direction - 'Upward', 'Downward', 'Stable', or 'Insufficient Data'
   * @returns {object} Icon and color configuration
   */
  getTrendIcon: (direction) => {
    const icons = {
      'Upward': {
        icon: 'TrendingUp',
        color: 'text-green-500',
        bgColor: 'bg-green-50',
        label: 'Performance Improving'
      },
      'Downward': {
        icon: 'TrendingDown',
        color: 'text-red-500',
        bgColor: 'bg-red-50',
        label: 'Performance Declining'
      },
      'Stable': {
        icon: 'Activity',
        color: 'text-blue-500',
        bgColor: 'bg-blue-50',
        label: 'Performance Stable'
      },
      'Insufficient Data': {
        icon: 'AlertTriangle',
        color: 'text-gray-500',
        bgColor: 'bg-gray-50',
        label: 'More Data Needed'
      }
    };
    return icons[direction] || icons['Stable'];
  },

  /**
   * Get color for strength indicator
   * @param {string} strength - 'Strong', 'Moderate', or 'Weak'
   * @returns {string} Tailwind color class
   */
  getStrengthColor: (strength) => {
    const colors = {
      'Strong': 'text-green-600 bg-green-100',
      'Moderate': 'text-yellow-600 bg-yellow-100',
      'Weak': 'text-orange-600 bg-orange-100'
    };
    return colors[strength] || colors['Weak'];
  }
};

export default trendsService;
