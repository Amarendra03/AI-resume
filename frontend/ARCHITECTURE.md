# AI Resume Rating - Production Frontend

## Architecture Overview

### Authentication System
- **AuthContext**: Centralized authentication state management using React Context API
- **Session Management**: Uses sessionStorage for tab-isolated authentication
- **Protected Routes**: Route guards that automatically redirect unauthenticated users
- **Axios Interceptors**: Automatic request/response handling for authentication

### Key Components

#### Context Providers
- `AuthContext.jsx`: Manages user authentication state, login/logout, session management
- `ContentContext.jsx`: Application-wide content and state management

#### Route Guards
- `ProtectedRoute.jsx`: Wraps private routes, redirects to login if not authenticated
- `PublicRoute.jsx`: Wraps public routes (login/signup), redirects to dashboard if already authenticated
- `ProtectedAdminRoute.jsx`: Admin-specific route protection

#### Custom Hooks
- `useAuth()`: Access authentication state and methods from any component
- `useApi()`: Simplified API calls with automatic error handling and authentication

### Authentication Flow

1. **Login**:
   ```
   User enters credentials → API call → Receive session_id → 
   Store in AuthContext → Store in sessionStorage → Redirect to dashboard
   ```

2. **Protected Pages**:
   ```
   User accesses protected route → ProtectedRoute checks AuthContext → 
   If authenticated: Show page | If not: Redirect to login
   ```

3. **API Requests**:
   ```
   Component makes API call → Axios interceptor adds session header → 
   API responds → If 401: Auto logout → If success: Return data
   ```

4. **Logout**:
   ```
   User clicks logout → Clear AuthContext → Clear sessionStorage → 
   Redirect to login
   ```

### Project Structure

```
src/
├── api/
│   └── axios.js              # Axios instance configuration
├── components/
│   ├── ProtectedRoute.jsx    # Route guard for authenticated routes
│   ├── PublicRoute.jsx       # Route guard for public routes
│   └── ...                   # Other UI components
├── context/
│   ├── AuthContext.jsx       # Authentication context provider
│   └── ContentContext.jsx    # Application content context
├── hooks/
│   └── useApi.js             # Custom hook for API calls
├── pages/
│   ├── Login.jsx             # Login page
│   ├── Signup.jsx            # Signup page
│   ├── Dashboard.jsx         # Main user dashboard
│   └── ...                   # Other pages
├── config/
│   ├── environment.js        # Environment configuration
│   └── logger.js             # Production-ready logger
├── utils/
│   └── errorUtils.js         # Error handling utilities
└── App.js                    # Main app with routing

```

### State Management

#### Authentication State (AuthContext)
```javascript
{
  user: object | null,          // Current user data
  sessionId: string | null,     // Session identifier
  loading: boolean,             // Auth initialization loading
  isAuthenticated: boolean,     // Authentication status
  login: function,              // Login method
  logout: function,             // Logout method
  updateUser: function,         // Update user data
  refreshUser: function         // Refresh user from API
}
```

### API Integration

#### Axios Configuration
- Base URL configured via environment variables
- Automatic session header injection
- Automatic 401 handling (logout on auth failure)
- Centralized error handling

#### Making API Calls
```javascript
// Using useApi hook (recommended)
const { get, post, loading, error } = useApi();

const fetchData = async () => {
  const result = await get('/endpoint');
  if (result.success) {
    // Handle success
  }
};

// Direct axios usage
import api from '../api/axios';
const response = await api.get('/endpoint'); // Session header auto-added
```

### Environment Configuration

#### Development (.env)
```
REACT_APP_API_URL=http://localhost:8000
NODE_ENV=development
REACT_APP_ENABLE_DEBUG=true
```

#### Production (.env.production)
```
REACT_APP_API_URL=https://api.yourproductiondomain.com
NODE_ENV=production
REACT_APP_ENABLE_DEBUG=false
```

### Security Features

1. **Session Isolation**: Each browser tab has its own session (sessionStorage)
2. **Automatic Logout**: Invalid/expired sessions automatically log out
3. **Route Protection**: All sensitive routes protected with route guards
4. **Token Refresh**: Planned for future implementation
5. **XSS Protection**: React's built-in XSS protection
6. **CORS**: Configured on backend

### Performance Optimizations

1. **Code Splitting**: Routes lazy-loaded (can be implemented)
2. **Memoization**: useCallback/useMemo for expensive operations
3. **Lazy Loading**: Components loaded on demand
4. **Production Build**: Minified and optimized

### Error Handling

1. **API Errors**: Caught and displayed with toast notifications
2. **Network Errors**: Graceful degradation with user feedback
3. **Auth Errors**: Automatic redirect to login
4. **Form Validation**: Client-side validation before API calls

### Deployment

#### Build for Production
```bash
cd frontend
npm run build
```

#### Environment Setup
1. Copy `.env.example` to `.env.production`
2. Update `REACT_APP_API_URL` to your production API URL
3. Set `NODE_ENV=production`

#### Serve Production Build
```bash
# Using serve
npm install -g serve
serve -s build -l 3000

# Or use nginx, Apache, etc.
```

### Best Practices Implemented

1. ✅ Centralized authentication with Context API
2. ✅ Protected routes with route guards
3. ✅ Automatic API authentication via interceptors
4. ✅ Proper error handling and user feedback
5. ✅ Environment-based configuration
6. ✅ Production-ready logging
7. ✅ No setTimeout hacks or race conditions
8. ✅ Consistent state management
9. ✅ Type-safe API calls
10. ✅ Security best practices

### Future Enhancements

- [ ] JWT token refresh mechanism
- [ ] Remember me functionality
- [ ] Multi-factor authentication
- [ ] Session timeout warnings
- [ ] Offline support with service workers
- [ ] Analytics integration
- [ ] Error boundary implementation
- [ ] Performance monitoring
- [ ] A/B testing framework
- [ ] Internationalization (i18n)

### Troubleshooting

#### Login redirects back to login page
- Check AuthContext is properly initialized
- Verify sessionStorage is enabled
- Check API returns proper session_id
- Check browser console for errors

#### API calls fail with 401
- Check session is stored in sessionStorage
- Verify backend session validation
- Check session hasn't expired

#### Protected routes accessible without login
- Ensure routes wrapped in ProtectedRoute component
- Check isAuthenticated state in AuthContext
- Verify App.js routing configuration

### Development Commands

```bash
# Install dependencies
npm install

# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test

# Check for updates
npm outdated
```

### Dependencies

**Core:**
- react (UI library)
- react-router-dom (routing)
- axios (HTTP client)

**UI:**
- framer-motion (animations)
- lucide-react (icons)
- react-hot-toast (notifications)

**Dev:**
- tailwindcss (styling)
- postcss (CSS processing)

### Support

For issues or questions:
1. Check this documentation
2. Review console errors
3. Check network tab for API failures
4. Review backend logs
