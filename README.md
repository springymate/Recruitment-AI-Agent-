# 🤖 Recruitment AI Agent

An intelligent AI-powered recruitment system that automates resume analysis, job matching, and candidate communication. Built with FastAPI and powered by OpenAI's GPT-4o-mini model.

## ✨ Features

- **📄 Job Description Management**
  - Upload PDF/DOCX job descriptions
  - Manual text input
  - AI-powered job description generation

- **📋 Resume Processing**
  - Batch upload of multiple resumes (PDF/DOCX)
  - Automatic text extraction and cleaning
  - Candidate information extraction (name, email, phone)

- **🎯 Intelligent Matching**
  - AI-powered resume-JD matching with detailed scoring
  - Skills gap analysis
  - Candidate ranking and recommendations

- **📧 Automated Communication**
  - Personalized interview invitation emails
  - Professional rejection emails
  - Email content generation using AI

- **📊 Results & Export**
  - Comprehensive analysis results
  - CSV export functionality
  - Detailed candidate assessments

- **🎨 Modern Web Interface**
  - Responsive Bootstrap 5 design
  - Drag-and-drop file uploads
  - Real-time progress indicators

## 🔧 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- OpenAI API key
- 2GB+ RAM
- 1GB+ free disk space

### 1. Clone the Repository
```bash
git clone <repository-url>
cd recruitment-ai-agent
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Setup
```bash
# Copy environment template
cp env.example .env

# Edit .env file and add your OpenAI API key
OPENAI_API_KEY=your_openai_api_key_here
```

### 5. Create Required Directories
```bash
mkdir -p temp_storage/uploads temp_storage/processed
```

## 🚀 How to Run the Project Locally

### Development Mode
```bash
python run.py
```

### Production Mode
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The application will be available at: `http://localhost:8000`

### Quick Start Guide
1. **Start the application** using one of the methods above
2. **Open your browser** and navigate to `http://localhost:8000`
3. **Upload a job description** using any of the three methods:
   - Upload a PDF/DOCX file
   - Paste text manually
   - Generate with AI using structured inputs
4. **Upload candidate resumes** (PDF/DOCX files, max 10 files)
5. **Click "Analyze Candidates"** to start the AI-powered matching
6. **Review results** and download CSV export

## 🔍 Description of the AI Logic

### Core AI Workflow

The system uses a sophisticated multi-step AI process for candidate analysis:

#### 1. **Text Extraction & Preprocessing**
- Extracts text from PDF/DOCX files using PyPDF2 and python-docx
- Cleans and normalizes text (removes formatting, standardizes spacing)
- Extracts structured information (names, emails, phone numbers)

#### 2. **Job Description Analysis**
- Parses job requirements, skills, and qualifications
- Identifies key technical and soft skills
- Extracts experience level and role expectations
- Creates a structured job profile for matching

#### 3. **Resume Analysis**
- Analyzes each resume for relevant experience and skills
- Extracts education, work history, and achievements
- Identifies technical competencies and certifications
- Assesses career progression and role fit

#### 4. **AI-Powered Matching Algorithm**
```python
# Core matching logic
def calculate_match_score(job_requirements, candidate_profile):
    # Skills matching (40% weight)
    skills_score = match_skills(job_requirements.skills, candidate_profile.skills)
    
    # Experience matching (30% weight)
    experience_score = match_experience(job_requirements.experience, candidate_profile.experience)
    
    # Education matching (15% weight)
    education_score = match_education(job_requirements.education, candidate_profile.education)
    
    # Overall fit (15% weight)
    overall_fit = assess_cultural_fit(job_requirements, candidate_profile)
    
    return weighted_average([skills_score, experience_score, education_score, overall_fit])
```

#### 5. **Intelligent Scoring System**
- **Technical Skills Match**: 0-100% based on required vs. demonstrated skills
- **Experience Alignment**: Years of experience vs. job requirements
- **Education Relevance**: Degree level and field relevance
- **Career Progression**: Logical career advancement patterns
- **Overall Fit**: Cultural and role alignment assessment

#### 6. **Gap Analysis**
- Identifies missing skills for each candidate
- Provides specific recommendations for skill development
- Suggests training or certification opportunities

#### 7. **Email Generation**
- Creates personalized emails based on match scores
- Generates interview invitations for high-scoring candidates
- Creates professional rejection emails with feedback
- Maintains consistent, professional tone across all communications

### AI Model Integration

The system uses OpenAI's GPT-4o-mini for:
- **Natural Language Processing**: Understanding job descriptions and resumes
- **Context Analysis**: Extracting meaning from unstructured text
- **Scoring Logic**: Making nuanced matching decisions
- **Content Generation**: Creating professional emails and assessments

## 🧠 Explanation of Model Choices

### **Chosen Model: OpenAI GPT-4o-mini**

**Why GPT-4o-mini?**

1. **Cost-Effectiveness**
   - Extremely cost-effective compared to GPT-4 and GPT-3.5-turbo
   - Cost per analysis: ~$0.001-0.01 per candidate (10x cheaper than GPT-3.5-turbo)
   - Highly scalable for high-volume recruitment
   - Perfect balance of cost and performance

2. **Performance Optimization**
   - Response time: 1-2 seconds per analysis (faster than GPT-3.5-turbo)
   - Optimized for structured output (JSON responses)
   - Reliable API with 99.9% uptime
   - Enhanced speed with maintained quality

3. **Accuracy & Reliability**
   - Superior reasoning capabilities compared to GPT-3.5-turbo
   - Better at understanding context and nuance
   - More consistent scoring across similar profiles
   - Enhanced handling of edge cases and ambiguous information
   - Improved instruction following and task completion

4. **Structured Output Capability**
   - Excellent JSON response parsing
   - More consistent data extraction from unstructured text
   - Better format consistency across all analyses
   - Improved instruction following
   - Better handling of complex recruitment scenarios

### **Alternative Models Considered**

| Model | Pros | Cons | Decision |
|-------|------|------|----------|
| **GPT-4** | Highest accuracy, best reasoning | 50x more expensive than GPT-4o-mini | ❌ Cost prohibitive |
| **GPT-3.5-turbo** | Good accuracy, proven reliability | 10x more expensive than GPT-4o-mini | ❌ Less cost-effective |
| **Claude-3** | Good accuracy, competitive pricing | Less proven for structured tasks | ❌ Limited testing |
| **Local Models** | No API costs, privacy | High infrastructure requirements | ❌ Complex setup |
| **Rule-based** | Fast, predictable | Limited flexibility, poor context understanding | ❌ Insufficient intelligence |

### **Model Configuration**

```python
# AI Service Configuration
AI_MODEL = "gpt-4o-mini"
MAX_TOKENS = 2000
TEMPERATURE = 0.7  # Balanced creativity and consistency
TOP_P = 0.9
FREQUENCY_PENALTY = 0.0
PRESENCE_PENALTY = 0.0
```

### **Prompt Engineering Strategy**

The system uses carefully crafted prompts for different tasks:

1. **Resume Analysis Prompt**
   - Structured to extract specific information
   - Includes examples for consistent output
   - Handles various resume formats and styles

2. **Matching Analysis Prompt**
   - Detailed scoring criteria
   - Weighted evaluation factors
   - Consistent scoring methodology

3. **Email Generation Prompt**
   - Professional tone guidelines
   - Personalization instructions
   - Brand consistency requirements

## 🧪 Example JD and Resume Files to Test With

### Sample Job Description (Software Engineer)

**File**: `examples/sample_jd_software_engineer.pdf`

```
Position: Senior Software Engineer
Company: TechCorp Solutions
Location: San Francisco, CA (Remote)
Type: Full-time

Job Description:
We are seeking a Senior Software Engineer to join our dynamic team. The ideal candidate will have strong experience in full-stack development and cloud technologies.

Requirements:
- 5+ years of software development experience
- Proficiency in Python, JavaScript, and React
- Experience with cloud platforms (AWS, Azure, or GCP)
- Strong understanding of databases (SQL and NoSQL)
- Experience with DevOps practices and CI/CD
- Bachelor's degree in Computer Science or related field
- Excellent communication and problem-solving skills

Responsibilities:
- Design and develop scalable web applications
- Collaborate with cross-functional teams
- Mentor junior developers
- Participate in code reviews and technical discussions
- Contribute to system architecture decisions

Benefits:
- Competitive salary ($120,000 - $160,000)
- Health, dental, and vision insurance
- 401(k) with company matching
- Flexible work arrangements
- Professional development opportunities
```

### Sample Resume 1 (Strong Match)

**File**: `examples/sample_resume_strong_match.pdf`

```
John Smith
Senior Software Engineer
Email: john.smith@email.com
Phone: (555) 123-4567
Location: San Francisco, CA

EXPERIENCE:
Senior Software Engineer | TechStart Inc. | 2020 - Present
- Developed full-stack applications using Python, Django, and React
- Led team of 3 junior developers
- Implemented CI/CD pipelines using AWS and Docker
- Improved system performance by 40% through optimization

Software Engineer | WebCorp | 2018 - 2020
- Built RESTful APIs using Python and Flask
- Worked with PostgreSQL and MongoDB databases
- Collaborated with DevOps team on deployment automation

EDUCATION:
Bachelor of Science in Computer Science
University of California, Berkeley | 2018

SKILLS:
- Programming: Python, JavaScript, React, Node.js, Django, Flask
- Cloud: AWS (EC2, S3, Lambda), Docker, Kubernetes
- Databases: PostgreSQL, MongoDB, Redis
- Tools: Git, Jenkins, Jira, Agile methodologies
```

### Sample Resume 2 (Moderate Match)

**File**: `examples/sample_resume_moderate_match.pdf`

```
Sarah Johnson
Full Stack Developer
Email: sarah.johnson@email.com
Phone: (555) 987-6543
Location: Austin, TX

EXPERIENCE:
Full Stack Developer | Digital Solutions | 2019 - Present
- Developed web applications using JavaScript and React
- Worked with Node.js backend services
- Basic experience with AWS services
- 3 years of professional development experience

Junior Developer | StartupXYZ | 2018 - 2019
- Built simple web applications
- Learned Python and Django
- Worked in agile development environment

EDUCATION:
Bachelor of Science in Information Technology
Texas State University | 2018

SKILLS:
- Programming: JavaScript, React, Node.js, Python (basic)
- Cloud: AWS (limited experience)
- Databases: MySQL, MongoDB (basic)
- Tools: Git, VS Code
```

### Sample Resume 3 (Weak Match)

**File**: `examples/sample_resume_weak_match.pdf`

```
Mike Wilson
Marketing Specialist
Email: mike.wilson@email.com
Phone: (555) 456-7890
Location: New York, NY

EXPERIENCE:
Marketing Specialist | AdAgency | 2020 - Present
- Created marketing campaigns and content
- Managed social media accounts
- Basic HTML and CSS knowledge
- No formal programming experience

Marketing Coordinator | BrandCorp | 2018 - 2020
- Developed marketing materials
- Coordinated events and campaigns
- Used basic web tools and CMS platforms

EDUCATION:
Bachelor of Arts in Marketing
New York University | 2018

SKILLS:
- Marketing: Social media, content creation, analytics
- Web: Basic HTML, CSS, WordPress
- Tools: Adobe Creative Suite, Google Analytics
```

### Testing Instructions

1. **Upload the Job Description**
   - Use the sample JD file or create your own
   - Test all three input methods (upload, manual, AI generation)

2. **Upload Sample Resumes**
   - Upload all three sample resumes
   - Observe how the AI scores each candidate differently

3. **Run Analysis**
   - Click "Analyze Candidates"
   - Wait for the AI processing to complete

4. **Review Results**
   - Check the scoring: John (Strong) > Sarah (Moderate) > Mike (Weak)
   - Review the detailed analysis for each candidate
   - Examine the generated emails

5. **Export Data**
   - Download the CSV file
   - Verify all data is correctly formatted

### Expected Results

| Candidate | Expected Score | Email Type | Key Insights |
|-----------|----------------|------------|--------------|
| John Smith | 85-95% | Interview | Strong technical match, leadership experience |
| Sarah Johnson | 60-75% | Interview | Good potential, needs senior-level experience |
| Mike Wilson | 20-35% | Rejection | Career mismatch, lacks technical background |

## 🛠 Tech Stack

- **Backend**: FastAPI, Python 3.8+
- **AI Model**: OpenAI GPT-4o-mini
- **Frontend**: HTML5, Bootstrap 5, JavaScript
- **File Processing**: PyPDF2, python-docx
- **Data Validation**: Pydantic
- **Testing**: pytest

## 📖 Usage Guide

### 1. Upload Job Description
Choose one of three methods:
- **Upload File**: Upload a PDF/DOCX job description
- **Manual Entry**: Paste job description text
- **AI Generation**: Generate using structured parameters

### 2. Upload Resumes
- Upload multiple resume files (PDF/DOCX)
- Maximum 10 files, 5MB each
- System automatically extracts candidate information

### 3. Analyze Candidates
- Click "Analyze Candidates" to start the AI-powered matching
- System will score each candidate against the job description
- Results include detailed insights and recommendations

### 4. Review Results
- View candidate rankings and scores
- Read detailed assessments and missing skills
- Preview generated emails for each candidate

### 5. Export Data
- Download results as CSV
- Copy email content for candidate communication
- View detailed candidate profiles

## 🔌 API Documentation

### Job Description Endpoints

#### Upload JD File
```http
POST /api/jd/upload
Content-Type: multipart/form-data

file: [PDF/DOCX file]
```

#### Submit Manual JD
```http
POST /api/jd/manual
Content-Type: application/json

{
  "jd_text": "Job description text..."
}
```

#### Generate JD with AI
```http
POST /api/jd/generate
Content-Type: application/json

{
  "job_title": "Python Developer",
  "experience_years": 3,
  "skills": ["Python", "Django", "React"],
  "company": "Tech Corp",
  "employment_type": "full-time",
  "industry": "Technology",
  "location": "Remote"
}
```

### Resume Endpoints

#### Upload Resumes
```http
POST /api/resumes/upload
Content-Type: multipart/form-data

files: [PDF/DOCX files]
```

#### List Resumes
```http
GET /api/resumes/list
```

### Matching Endpoints

#### Analyze Candidates
```http
POST /api/match/analyze
Content-Type: application/json

{
  "jd_id": "job-description-id",
  "resume_ids": ["resume-id-1", "resume-id-2"]
}
```

#### Get Results
```http
GET /api/match/results/{session_id}
```

### Export Endpoints

#### Download CSV
```http
GET /api/export/csv/{session_id}
```

#### Get Candidate Email
```http
GET /api/export/emails/{session_id}/{candidate_id}
```

## 🧪 Testing

Run the test suite:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_api.py
```

## 📁 Project Structure

```
recruitment-ai-agent/
├── app/
│   ├── api/                 # API endpoints
│   ├── core/               # Configuration and dependencies
│   ├── models/             # Pydantic models and data structures
│   ├── services/           # Business logic services
│   ├── utils/              # Utility functions
│   ├── templates/          # HTML templates
│   └── main.py            # FastAPI application
├── static/                 # Static files (CSS, JS, images)
├── temp_storage/          # Temporary file storage
├── tests/                 # Test files
├── examples/              # Sample files
├── requirements.txt       # Python dependencies
├── env.example           # Environment variables template
└── run.py               # Application entry point
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `AI_MODEL` | AI model to use | `gpt-4o-mini` |
| `AI_MAX_TOKENS` | Maximum tokens per request | `2000` |
| `AI_TEMPERATURE` | AI response randomness | `0.7` |
| `MAX_FILE_SIZE_MB` | Maximum file size | `5` |
| `MAX_RESUMES_COUNT` | Maximum resumes per session | `10` |
| `DEBUG` | Debug mode | `False` |

### File Upload Limits

- **Maximum file size**: 5MB per file
- **Maximum resumes**: 10 per session
- **Supported formats**: PDF, DOC, DOCX
- **File storage**: Temporary (cleaned up after processing)

## 🚨 Troubleshooting

### Common Issues

#### 1. OpenAI API Key Error
```
Error: OpenAI API key not configured
```
**Solution**: Add your OpenAI API key to the `.env` file

#### 2. File Upload Fails
```
Error: File type not allowed
```
**Solution**: Ensure files are PDF, DOC, or DOCX format

#### 3. AI Analysis Fails
```
Error: Failed to analyze candidates
```
**Solution**: Check OpenAI API key and internet connection

#### 4. Memory Issues
```
Error: Out of memory
```
**Solution**: Reduce number of resumes or file sizes

### Performance Optimization

- **Batch Processing**: Process resumes in smaller batches
- **File Cleanup**: Regularly clean temp_storage directory
- **API Limits**: Monitor OpenAI API usage and limits

## 🔮 Future Improvements

### Planned Features
- [ ] **Database Integration**: Replace in-memory storage with PostgreSQL
- [ ] **User Authentication**: Add user accounts and session management
- [ ] **Advanced Analytics**: Detailed reporting and insights
- [ ] **Email Integration**: Direct email sending capabilities
- [ ] **Multi-language Support**: Support for multiple languages
- [ ] **API Rate Limiting**: Implement rate limiting for production
- [ ] **Caching**: Add Redis caching for improved performance
- [ ] **Docker Support**: Containerized deployment
- [ ] **CI/CD Pipeline**: Automated testing and deployment

### AI Enhancements
- [ ] **Custom Models**: Fine-tuned models for specific industries
- [ ] **Bias Detection**: AI bias detection and mitigation
- [ ] **Skill Mapping**: Advanced skill taxonomy and mapping
- [ ] **Cultural Fit**: Cultural fit assessment capabilities

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

For support and questions:
- Create an issue in the GitHub repository
- Check the troubleshooting section above
- Review the API documentation

## 🙏 Acknowledgments

- OpenAI for providing the GPT-4o-mini model
- FastAPI team for the excellent web framework
- Bootstrap team for the responsive UI components
- All contributors and testers

---

**Built with ❤️ for modern recruitment teams**"# Recruitment-AI-Agent-" 
