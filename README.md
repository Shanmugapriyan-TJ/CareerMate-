# 🚀 CareerMate - AI-Powered Career Optimization Platform

CareerMate is an intelligent web application that helps job seekers optimize their resumes, analyze skill gaps, and prepare for interviews using artificial intelligence. Built with FastAPI and vanilla JavaScript, it provides real-time resume-to-job-description matching with AI-powered recommendations.

## ✨ Features

### 🎯 Resume Analysis
- **Intelligent JD Matching**: Advanced skill extraction and matching algorithm
- **Real-time Score Calculation**: Get instant feedback on how well your resume matches the job description
- **Skill Gap Analysis**: Identify missing skills and areas for improvement
- **Multi-format Support**: Upload PDF resumes or paste text directly

### 🤖 AI-Powered Insights
- **LLM Integration**: Powered by Groq's LLaMA-3 70B model
- **Personalized Recommendations**: Get tailored course and project suggestions
- **Gap Analysis**: Detailed AI feedback on skill gaps and improvement areas
- **Interactive Career Chatbot**: 24/7 AI assistant for career-related questions

### 🎨 Modern UI/UX
- **Glassmorphism Design**: Beautiful, modern interface with custom doodle backgrounds
- **Responsive Layout**: Works seamlessly across desktop and mobile devices
- **Dark/Light Mode**: Toggle between themes for comfortable viewing
- **Interactive Animations**: Smooth transitions and engaging user feedback

### 📊 Analytics Dashboard
- **Aggregate Statistics**: View overall analysis trends
- **Skill Trends**: Track most commonly missing skills
- **Score Distribution**: Visualize match score patterns
- **Job Category Insights**: Analyze data by job categories

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Python 3.11+**: Core programming language
- **Groq AI**: LLaMA-3 70B for intelligent analysis
- **PyPDF2**: PDF text extraction
- **python-multipart**: File upload handling
- **python-dotenv**: Environment variable management

### Frontend
- **Vanilla JavaScript**: No frameworks - pure JS for performance
- **HTML5 & CSS3**: Modern web standards
- **Glassmorphism UI**: Custom CSS design system
- **Fetch API**: Asynchronous backend communication

### Additional Tools
- **CORS Middleware**: Cross-origin resource sharing support
- **uvicorn**: ASGI server for production-ready deployment

## 📁 Project Structure

```
CareerMate/
├── backend/
│   ├── __init__.py
│   ├── app.py              # FastAPI application entry point
│   ├── analyzer.py         # Core skill matching logic
│   ├── llm_client.py       # Groq AI integration
│   ├── resume_reader.py    # PDF extraction utilities
│   ├── interview.py        # Mock interview functionality
│   └── utils.py            # Helper functions
├── frontend/
│   ├── index.html          # Landing page
│   ├── app.html            # Main application interface
│   ├── analytics.html      # Analytics dashboard
│   ├── projects.html       # Project showcase builder
│   ├── interview.html      # Mock interview interface
│   ├── styles.css          # Global styles & design system
│   ├── app.js              # Main application logic
│   ├── chatbot.js          # AI chatbot functionality
│   ├── analytics.js        # Analytics visualization
│   ├── projects.js         # Project builder logic
│   ├── interview.js        # Interview practice logic
│   ├── theme.js            # Dark/light mode toggle
│   ├── logo.png            # Application logo
│   └── doodle-bg.jpg       # Background image
├── data/
│   └── analytics.json      # Persistent analytics data
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🚀 Getting Started

### Prerequisites

- **Python 3.11 or higher**
- **pip** (Python package manager)
- **Groq API Key** (optional but recommended for AI features)
  - Get your free API key at [console.groq.com](https://console.groq.com)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/careermate.git
   cd careermate
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   
   Create a `.env` file in the project root:
   ```env
   GROQ_API_KEY=your_actual_api_key_here
   ```
   
   > **Note**: The application will work without an API key, but AI features (gap analysis, suggestions, chatbot) will be limited to basic functionality.

### Running the Application

1. **Start the Backend Server**
   ```bash
   uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
   ```
   
   The backend will be available at `http://localhost:8000`

2. **Open the Frontend**
   
   Simply open `frontend/index.html` in your web browser, or use a local server:
   ```bash
   # Using Python's built-in server (optional)
   cd frontend
   python -m http.server 8080
   ```
   
   Then navigate to `http://localhost:8080`

## 📖 Usage Guide

### Resume Analysis

1. **Navigate to the Application**
   - Open `index.html` and click "Launch App" or open `app.html` directly

2. **Enter Job Description**
   - Paste the job description you're applying for in the left text area

3. **Upload Your Resume**
   - **Option 1**: Drag and drop your PDF resume
   - **Option 2**: Click to browse and select your PDF
   - **Option 3**: Click "Paste text instead" to manually enter resume text

4. **Analyze**
   - Click "Begin Analysis" to start the matching process
   - Wait for the AI to process your data (typically 2-5 seconds)

5. **Review Results**
   - **Match Score**: Overall compatibility percentage
   - **Matched Skills**: Skills you have that match the JD
   - **Missing Skills**: Skills you need to work on
   - **AI Feedback**: Detailed analysis and improvement suggestions
   - **Recommendations**: Courses and project ideas tailored to your gaps

### AI Career Chatbot

- Click the chat bubble icon in the bottom right
- Ask questions about:
  - Interview preparation
  - Salary negotiation
  - Career transitions
  - Skill development
  - Resume improvements

### Analytics Dashboard

- Navigate to `analytics.html` to view:
  - Total analyses performed
  - Average match scores
  - Most common missing skills
  - Score distribution graphs
  - Job category trends

## 🎥 Demo Video

A comprehensive demo video (10-15 minutes) showcasing all features is available at:
[Link to demo video will be added after recording]

## 🔑 Key Algorithms

### Skill Matching Logic

The application uses a sophisticated multi-stage matching algorithm:

1. **Text Extraction**: Extract text from PDF using PyPDF2
2. **Skill Identification**: Parse both JD and resume for technical skills
3. **Normalization**: Convert skills to lowercase, handle synonyms
4. **Matching Types**:
   - Exact match (100% confidence)
   - Substring match (80% confidence)
   - Fuzzy match (60% confidence)
5. **Score Calculation**: Weighted scoring based on match confidence

### AI Enhancement

When Groq API is available:
- LLM analyzes the context around missing skills
- Generates personalized improvement suggestions
- Recommends specific courses and projects
- Provides detailed gap analysis narrative

## 🌐 API Endpoints

### Analysis
- `POST /analyze` - Analyze resume against job description
  - Body: `multipart/form-data`
  - Fields: `jd_text`, `resume_file` OR `resume_text`
  - Response: Match score, skills, recommendations

### Analytics
- `GET /api/analytics/stats` - Get aggregate statistics
- `POST /api/analytics/record` - Record an analysis result

### Chatbot
- `POST /api/chat` - Send message to AI chatbot
  - Body: `{"message": "your question"}`
  - Response: `{"reply": "AI response"}`

### Interview
- `POST /api/interview/generate` - Generate interview questions
- `POST /api/interview/evaluate` - Evaluate interview answer

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 👨‍💻 Author

Created as a demonstration of full-stack development skills, AI integration, and modern web design principles.

## 🙏 Acknowledgments

- **Groq** for providing the LLaMA-3 API
- **FastAPI** for the excellent web framework
- **Design inspiration** from modern career platforms

---

**Note**: This is a proof-of-concept project developed to demonstrate technical capabilities in building AI-powered web applications. It showcases skills in:
- Full-stack development (Python + JavaScript)
- AI/LLM integration
- Modern UI/UX design
- RESTful API development
- Data analysis and visualization
