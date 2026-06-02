# AI Resume Screening System

A production-ready Flask web application for AI-powered resume screening, candidate ranking, and recruiter analytics. Built with Python, Flask, SQLite, SpaCy, Sentence Transformers, and Scikit-Learn.

![Dashboard Preview](https://via.placeholder.com/1200x600.png?text=AI+Resume+Screening+Dashboard)

## 🌟 Features

- **Multi-Format Parsing:** Extracts text and data from PDF and DOCX resumes using `pdfplumber` and `python-docx`.
- **Intelligent Extraction:** Uses regex and SpaCy NLP to accurately extract name, email, phone, education, experience, skills, certifications, and projects.
- **Advanced Resume Matching:** Combines TF-IDF (30%) and Sentence Transformers (`all-MiniLM-L6-v2`) semantic similarity (70%) to match candidate resumes against job descriptions.
- **ATS Scoring Engine:** Calculates an Applicant Tracking System (ATS) score based on keyword matching, skill coverage, education level, experience years, and resume completeness.
- **Skill Gap Analysis:** Compares candidate skills with required job skills, calculating coverage percentage and identifying missing skills.
- **ML Classification:** Automatically categorizes resumes into predefined categories (e.g., AI/ML, Data Science, Software Engineering) using a trained Random Forest classifier.
- **Interactive Analytics:** Visualizes data using Chart.js, including candidate score distributions, category breakdown, and ATS score radar charts.
- **Recruiter Dashboard:** Complete job opening management, multi-file upload system, interactive candidate leaderboards, and detailed candidate profiles.
- **Premium Design:** Modern, responsive UI built with Bootstrap 5, featuring a glassmorphism aesthetic, dark/light theme toggle, and smooth micro-animations.

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Backend Framework** | Python 3.10+, Flask, SQLAlchemy |
| **Database** | SQLite (Production-ready SQLAlchemy ORM setup) |
| **Frontend** | HTML5, CSS3, Bootstrap 5, Vanilla JS, Chart.js |
| **NLP & AI/ML** | SpaCy (`en_core_web_sm`), Sentence Transformers, Scikit-Learn |
| **Document Processing** | PyPDF2, pdfplumber, python-docx |
| **Data Processing** | Pandas, NumPy |

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- Git (optional)

### Installation & Setup

1. **Clone or Download the Repository:**
   ```bash
   cd c:\Users\Charan\OneDrive\Documents\Desktop\airesume
   ```

2. **Create a Virtual Environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment:**
   - **Windows:**
     ```bash
     .\venv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Download the SpaCy English Model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

6. **Run the Application:**
   ```bash
   python app.py
   ```
   *Note: On the first run, the Sentence Transformer model (`all-MiniLM-L6-v2`) will be downloaded automatically (~80MB).*

7. **Access the Application:**
   Open your web browser and navigate to: `http://127.0.0.1:5000`

## 🧪 Running Tests

To execute the unit test suite, run:
```bash
python -m pytest tests/ -v
```

## 📁 Project Structure

- `app.py`: Application factory and entry point.
- `models/`: SQLAlchemy database models (`job.py`, `candidate.py`, `resume.py`).
- `services/`: Core AI/ML business logic (parser, matcher, scorer, classifier).
- `routes/`: Flask blueprints grouping related endpoints.
- `templates/`: Jinja2 HTML templates.
- `static/`: Custom CSS styling, JavaScript, and images.
- `data/`: JSON skills database configuration.
- `tests/`: Pytest unit tests for logic and routes.

## 💡 How It Works

1. **Create a Job:** The recruiter defines a job title, description, and required skills.
2. **Upload Resumes:** The recruiter uploads a batch of PDF or DOCX files for a specific job.
3. **Pipeline Execution:**
   - Text is extracted using `pdfplumber`/`PyPDF2` or `python-docx`.
   - Contact info, experience, and education are extracted via regex and heuristics.
   - Skills are identified by matching against a 400+ term JSON database and using SpaCy NLP.
   - `SentenceTransformer` computes the semantic similarity against the job description.
   - `Scikit-Learn` TF-IDF computes exact keyword similarity.
   - A Random Forest model categorizes the resume domain.
   - The ATS Engine calculates a multi-factor score.
4. **Review:** The recruiter views the dashboard, skill gaps, and leaderboard to rank candidates.

## 📄 License

This project is open-source and available for educational and non-commercial use.
