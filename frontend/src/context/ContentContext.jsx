import React, { createContext, useContext, useState, useEffect, useCallback, useMemo } from 'react';
import api from '../api/axios';

const ContentContext = createContext();

export const useContent = () => {
  const context = useContext(ContentContext);
  if (!context) {
    throw new Error('useContent must be used within a ContentProvider');
  }
  return context;
};

export const ContentProvider = ({ children }) => {
  
  const [content, setContent] = useState({
    homepage: {
      hero: {
        title: 'Master Your Interview Skills',
        subtitle: 'Transform your career with our AI-powered resume analysis and interview coaching platform. Get personalized feedback, practice with confidence, and land your dream job.',
        ctaText: 'Get Started Free'
      },
      features: [
        {
          title: 'AI Resume Analysis',
          description: 'Get instant feedback on your resume with AI-powered analysis and improvement suggestions.',
          icon: 'Brain'
        },
        {
          title: 'AI Interview Coach',
          description: 'Practice interviews with our AI coach that analyzes your confidence and communication skills.',
          icon: 'Camera'
        },
        {
          title: 'Gamification',
          description: 'Earn badges, track progress, and compete with others in a fun learning environment.',
          icon: 'Trophy'
        },
        {
          title: 'Community Learning',
          description: 'Connect with peers, share experiences, and learn from success stories.',
          icon: 'Users'
        }
      ]
    },
    demo: {
      videoUrl: 'https://www.youtube.com/embed/dQw4w9WgXcQ',
      title: 'Platform Demo',
      description: 'Watch how our AI-powered platform can transform your interview preparation'
    },
    about: {
      title: 'About Our Platform',
      content: 'We help students and job seekers improve their skills through AI-powered analysis and personalized coaching.'
    }
  });

  const [loading, setLoading] = useState(true);
  const [isFetching, setIsFetching] = useState(false);
  const [lastFetchTime, setLastFetchTime] = useState(0);

  // Function to validate content structure
  const isValidContentStructure = (data) => {
    if (!data || typeof data !== 'object') return false;
    
    // Check if required sections exist
    if (!data.homepage || !data.demo || !data.about) return false;
    
    // Check homepage structure
    if (!data.homepage.hero || !data.homepage.features) return false;
    if (!data.homepage.hero.title || !data.homepage.hero.subtitle || !data.homepage.hero.ctaText) return false;
    if (!Array.isArray(data.homepage.features) || data.homepage.features.length === 0) return false;
    
    // Check demo structure
    if (!data.demo.videoUrl || !data.demo.title || !data.demo.description) return false;
    
    // Check about structure
    if (!data.about.title || !data.about.content) return false;
    
    return true;
  };

  // Function to get safe content (with fallbacks)
  const getSafeContent = useCallback(() => {
    return {
      homepage: {
        hero: {
          title: content.homepage?.hero?.title || 'Master Your Interview Skills',
          subtitle: content.homepage?.hero?.subtitle || 'Transform your career with our AI-powered resume analysis and interview coaching platform. Get personalized feedback, practice with confidence, and land your dream job.',
          ctaText: content.homepage?.hero?.ctaText || 'Get Started Free'
        },
        features: content.homepage?.features || [
          {
            title: 'AI Resume Analysis',
            description: 'Get instant feedback on your resume with AI-powered analysis and improvement suggestions.',
            icon: 'Brain'
          },
          {
            title: 'AI Interview Coach',
            description: 'Practice interviews with our AI coach that analyzes your confidence and communication skills.',
            icon: 'Camera'
          },
          {
            title: 'Gamification',
            description: 'Earn badges, track progress, and compete with others in a fun learning environment.',
            icon: 'Trophy'
          },
          {
            title: 'Community Learning',
            description: 'Connect with peers, share experiences, and learn from success stories.',
            icon: 'Users'
          }
        ]
      },
      demo: {
        videoUrl: content.demo?.videoUrl || 'https://www.youtube.com/embed/dQw4w9WgXcQ',
        title: content.demo?.title || 'Platform Demo',
        description: content.demo?.description || 'Watch how our AI-powered platform can transform your interview preparation'
      },
      about: {
        title: content.about?.title || 'About Our Platform',
        content: content.about?.content || 'We help students and job seekers improve their skills through AI-powered analysis and personalized coaching.'
      }
    };
  }, [content]); // Depend on content state

  const fetchContent = useCallback(async () => {
    
    // Prevent multiple simultaneous calls
    if (isFetching) {
      return;
    }
    
    // Prevent rapid successive calls (debounce)
    const now = Date.now();
    if (now - lastFetchTime < 5000) { // 5 seconds minimum between calls
      return;
    }
    
    setIsFetching(true);
    setLastFetchTime(now);
    try {
             // First, check if there's updated content in localStorage (from admin dashboard)
             const updatedContent = localStorage.getItem('updated_content');
             if (updatedContent) {
               try {
                 const parsedContent = JSON.parse(updatedContent);
                 // Validate the parsed content structure
                 if (isValidContentStructure(parsedContent)) {
                   setContent(parsedContent);
                   setLoading(false);
                   return;
                 } else {
                   console.error('Invalid content structure in localStorage');
                   localStorage.removeItem('updated_content');
                 }
               } catch (parseError) {
                 console.error('Error parsing updated content:', parseError);
                 localStorage.removeItem('updated_content');
               }
             }
             
             // If no updated content, fetch from API
             try {
               const response = await api.get('/admin/public/content');
               if (response.status === 200 && response.data) {
                 // Validate the API response structure
                 if (isValidContentStructure(response.data)) {
                   setContent(response.data);
                 } else {
                   console.error('Invalid content structure from API:', response.data);
                   // Keep default content
                 }
               }
             } catch (apiError) {
               console.error('Error fetching content from API:', apiError);
               // Keep default content if API fails
             }
           } catch (error) {
             console.error('Error in fetchContent:', error);
             // Keep default content if everything fails
           } finally {
             setLoading(false);
             setIsFetching(false);
           }
         }, []); // Empty dependency array for useCallback

  const updateContent = useCallback(async (newContent) => {
    try {
      // Validate the new content before updating
      if (!isValidContentStructure(newContent)) {
        console.error('Invalid content structure provided');
        return false;
      }
      
      // Update local state immediately for instant feedback
      setContent(newContent);
      
      // Try to update on server (admin only)
      try {
        const response = await api.put('/admin/content', newContent);
        if (response.status === 200) {
          // Success
        }
      } catch (serverError) {
        // Silent fail - content updated locally
      }
      
      return true;
    } catch (error) {
      console.error('Error updating content:', error);
      return false;
    }
  }, []); // Empty dependency array for updateContent

  useEffect(() => {
    fetchContent();
  }, []); // Empty dependency array to run only once

  const value = useMemo(() => ({
    content: getSafeContent(),
    loading,
    updateContent,
    fetchContent
  }), [getSafeContent, loading, updateContent, fetchContent]);

  return (
    <ContentContext.Provider value={value}>
      {children}
    </ContentContext.Provider>
  );
};
