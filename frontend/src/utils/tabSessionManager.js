

class TabSessionManager {
  constructor() {
    this.tabId = this.generateTabId();
    this.sessionKey = `tab_session_${this.tabId}`;
    this.userKey = `tab_user_${this.tabId}`;
    
    console.log('🚀 TabSessionManager initialized for tab:', this.tabId);
    
    // Listen for tab close to cleanup
    window.addEventListener('beforeunload', () => {
      this.cleanup();
    });
  }

  generateTabId() {
    
    return `tab_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  // Session Management
  setSession(sessionId, userData) {
    const sessionData = {
      sessionId,
      userData,
      timestamp: Date.now(),
      tabId: this.tabId
    };
    
    sessionStorage.setItem(this.sessionKey, JSON.stringify(sessionData));
    console.log('💾 Session stored for tab:', this.tabId, 'Session:', sessionId);
  }

  getSession() {
    try {
      const sessionData = sessionStorage.getItem(this.sessionKey);
      if (!sessionData) {
        console.log('❌ No session found for tab:', this.tabId);
        return null;
      }
      
      const parsed = JSON.parse(sessionData);
      console.log('✅ Session found for tab:', this.tabId, 'Session:', parsed.sessionId);
      return parsed;
    } catch (error) {
      console.error('❌ Error getting session:', error);
      return null;
    }
  }

  clearSession() {
    sessionStorage.removeItem(this.sessionKey);
    sessionStorage.removeItem(this.userKey);
    console.log('🧹 Session cleared for tab:', this.tabId);
  }

  // User Data Management
  setUser(userData) {
    sessionStorage.setItem(this.userKey, JSON.stringify(userData));
    console.log('👤 User data stored for tab:', this.tabId, 'User:', userData.email);
  }

  getUser() {
    try {
      const userData = sessionStorage.getItem(this.userKey);
      if (!userData) {
        console.log('❌ No user data found for tab:', this.tabId);
        return null;
      }
      
      const parsed = JSON.parse(userData);
      console.log('✅ User data found for tab:', this.tabId, 'User:', parsed.email);
      return parsed;
    } catch (error) {
      console.error('❌ Error getting user data:', error);
      return null;
    }
  }

  // Authentication Check
  isAuthenticated() {
    const session = this.getSession();
    return session && session.sessionId && session.sessionId !== 'null' && session.sessionId !== 'undefined';
  }

  // Get Session ID for API calls
  getSessionId() {
    const session = this.getSession();
    return session ? session.sessionId : null;
  }

  // Cleanup on tab close
  cleanup() {
    console.log('🧹 Cleaning up session for tab:', this.tabId);
    this.clearSession();
  }

  // Get all active sessions (for debugging)
  getAllSessions() {
    const sessions = [];
    for (let i = 0; i < sessionStorage.length; i++) {
      const key = sessionStorage.key(i);
      if (key && key.startsWith('tab_session_')) {
        try {
          const sessionData = JSON.parse(sessionStorage.getItem(key));
          sessions.push(sessionData);
        } catch (error) {
          console.error('Error parsing session:', key, error);
        }
      }
    }
    return sessions;
  }

  // Debug info
  getDebugInfo() {
    return {
      tabId: this.tabId,
      sessionKey: this.sessionKey,
      userKey: this.userKey,
      isAuthenticated: this.isAuthenticated(),
      sessionId: this.getSessionId(),
      allSessions: this.getAllSessions()
    };
  }
}

// Create singleton instance
const tabSessionManager = new TabSessionManager();

export default tabSessionManager;
