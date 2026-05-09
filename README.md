# AI-Powered Smart Resume & Interview Platform

A comprehensive, production-ready platform that combines AI-powered resume analysis with intelligent interview coaching to help students and job seekers boost their confidence and improve their career prospects.

## 🌟 Features

### 🤖 AI-Powered Resume Analysis
- **Smart Resume Parser**: Extracts text from PDF, DOC, DOCX files
- **Comprehensive Scoring**: Content, format, skills, experience, and education scores
- **ATS Optimization**: Analyzes compatibility with Applicant Tracking Systems
- **Keyword Analysis**: Matches resume against job descriptions
- **Personalized Feedback**: AI-generated improvement suggestions

### 🎥 AI Interview Coach
- **Technical Interviews**: Programming, algorithms, system design questions
- **Behavioral Interviews**: Soft skills and situational questions
- **Real-time Analysis**: Video/audio processing for confidence assessment
- **Facial Expression Analysis**: Eye contact, body language, confidence indicators
- **Speech Analysis**: Clarity, pace, and voice confidence evaluation
- **Confidence Booster Mode**: Practice sessions with real-time feedback

### 🏆 Gamification & Progress Tracking
- **Achievement System**: Badges for milestones and improvements
- **Progress Dashboard**: Track growth across all skills
- **Leaderboards**: Compare performance with peers
- **Streak Tracking**: Daily practice motivation
- **Points System**: Earn points for activities and improvements

### 👥 Community Features
- **Peer Learning**: Share tips and experiences
- **Study Groups**: Collaborative learning sessions
- **Success Stories**: Motivational content from successful candidates
- **Mentor Network**: Connect with experienced professionals

### 📊 Analytics & Reports
- **Detailed Reports**: Comprehensive performance analysis
- **Progress Tracking**: Historical data and improvement trends
- **Export Options**: CSV/Excel reports for offline review
- **Admin Dashboard**: User management and platform analytics

## 🛠 Technology Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **MongoDB**: Modern NoSQL database with Beanie ODM
- **Redis**: Caching and session management
- **Celery**: Background task processing
- **Google AI (Gemini)**: AI-powered analysis and feedback
- **MediaPipe**: Video/audio processing
- **spaCy**: Natural language processing

### Frontend
- **React**: Modern UI framework
- **Vite**: Fast build tool
- **TailwindCSS**: Utility-first CSS framework
- **WebRTC**: Real-time video/audio communication
- **Socket.io**: Real-time updates and notifications

### Infrastructure
- **Docker**: Containerized deployment
- **Nginx**: Reverse proxy and load balancing
- **MongoDB Atlas**: Cloud database
- **Redis**: Caching and message broker

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Google AI API key (or OpenAI API key)
- MongoDB Atlas account (or local MongoDB)

### Environment Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd ai-resume-interview-platform
```

2. **Create environment file**
```bash
cp .env.example .env
```

3. **Configure environment variables**
```bash
# Required
GOOGLE_AI_API_KEY=your_google_ai_api_key_here
SECRET_KEY=your_secret_key_here

# Database - MongoDB
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DB_NAME=ai_interview_db

# Optional
REDIS_URL=redis://localhost:6379
```

### Docker Deployment

1. **Start all services**
```bash
docker-compose up -d
```

2. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Local Development

1. **Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn app.main:app --reload
```

2. **Frontend Setup**
```bash
cd frontend
npm install
npm run dev
```

3. **Database Setup**
```bash
# Using MongoDB Atlas (Recommended)
# 1. Create account at https://www.mongodb.com/cloud/atlas
# 2. Create a cluster
# 3. Get connection string and update MONGODB_URL in .env

# Or using Docker for local MongoDB
docker run -d --name mongodb -p 27017:27017 mongo:latest

# Update .env with local MongoDB
MONGODB_URL=mongodb://localhost:27017/
MONGODB_DB_NAME=ai_interview_db
```

## 📁 Project Structure

```
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/v1/         # API endpoints
│   │   ├── core/           # Configuration and security
│   │   ├── models/         # Database models
│   │   ├── services/       # AI services
│   │   ├── schemas/        # Pydantic schemas
│   │   └── utils/          # Utility functions
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Main pages
│   │   ├── hooks/          # Custom React hooks
│   │   ├── services/       # API services
│   │   └── utils/          # Utility functions
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml      # Multi-container setup
└── README.md
```

## 🔧 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Refresh token

### Resume Analysis
- `POST /api/v1/resumes/upload` - Upload and analyze resume
- `GET /api/v1/resumes/` - Get user resumes
- `GET /api/v1/resumes/{id}` - Get detailed analysis
- `POST /api/v1/resumes/{id}/reanalyze` - Reanalyze with new context

### AI Interviews
- `POST /api/v1/interviews/start` - Start new interview session
- `POST /api/v1/interviews/{id}/answer` - Submit interview answer
- `GET /api/v1/interviews/{id}/feedback` - Get interview feedback

### Reports & Analytics
- `GET /api/v1/reports/progress` - User progress report
- `GET /api/v1/reports/analytics` - Detailed analytics
- `POST /api/v1/reports/export` - Export reports

## 🎯 Usage Examples

### Resume Analysis
```python
import requests

# Upload resume
files = {'file': open('resume.pdf', 'rb')}
data = {
    'title': 'Software Engineer Resume',
    'job_title': 'Senior Python Developer',
    'job_description': 'We are looking for an experienced Python developer...'
}

response = requests.post(
    'http://localhost:8000/api/v1/resumes/upload',
    files=files,
    data=data,
    headers={'Authorization': f'Bearer {token}'}
)

# Get analysis results
analysis = requests.get(
    f'http://localhost:8000/api/v1/resumes/{resume_id}',
    headers={'Authorization': f'Bearer {token}'}
)
```

### AI Interview
```python
# Start interview session
session = requests.post(
    'http://localhost:8000/api/v1/interviews/start',
    json={
        'interview_type': 'technical',
        'difficulty': 'intermediate',
        'duration_minutes': 30
    },
    headers={'Authorization': f'Bearer {token}'}
)

# Submit answer with video/audio
answer_data = {
    'answer_text': 'My approach to this problem would be...',
    'video_data': base64_encoded_video,
    'audio_data': base64_encoded_audio
}

feedback = requests.post(
    f'http://localhost:8000/api/v1/interviews/{session_id}/answer',
    json=answer_data,
    headers={'Authorization': f'Bearer {token}'}
)
```

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: bcrypt for password security
- **CORS Protection**: Configured for production use
- **Input Validation**: Comprehensive data validation
- **Rate Limiting**: API rate limiting for abuse prevention
- **HTTPS Support**: SSL/TLS encryption for production

## 📈 Performance & Scalability

- **Async Processing**: Non-blocking I/O operations
- **Background Tasks**: Celery for heavy processing
- **Caching**: Redis for improved performance
- **Database Optimization**: Indexed queries and efficient models
- **Load Balancing**: Nginx reverse proxy support
- **Horizontal Scaling**: Containerized architecture

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# Integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 📊 Monitoring & Logging

- **Health Checks**: Automated health monitoring
- **Structured Logging**: Comprehensive logging system
- **Error Tracking**: Detailed error reporting
- **Performance Metrics**: API response time monitoring
- **User Analytics**: Usage patterns and insights

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [API Docs](http://localhost:8000/docs)
- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)

## 🚀 Deployment

### Production Deployment
```bash
# Set production environment
export ENVIRONMENT=production
export DEBUG=false

# Start production services
docker-compose -f docker-compose.prod.yml up -d

# Note: MongoDB migrations not needed - Beanie handles schema automatically
```

### Environment Variables
```bash
# Required
GOOGLE_AI_API_KEY=your_google_ai_api_key
SECRET_KEY=your_secret_key

# Database - MongoDB
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DB_NAME=ai_interview_db

# Optional
REDIS_URL=redis://host:port

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# AWS S3 (optional)
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_S3_BUCKET=your_bucket_name
```

## 🎉 Acknowledgments

- OpenAI for GPT integration
- MediaPipe for video processing
- FastAPI for the excellent web framework
- React and TailwindCSS for the beautiful UI

---

**Built with ❤️ for students and job seekers worldwide**
