# 🌱 MoodMentor
### AI-Powered Emotional Tone Analyzer and Well-Being Recommendation System

## 📌 Project Overview

MoodMentor is an AI-powered emotional tone analysis and well-being recommendation platform. It uses Natural Language Processing (NLP) and Machine Learning to analyze users' written reflections, identify emotional patterns, perform sentiment analysis, and provide supportive recommendations.

The application is designed to help users reflect on their emotions through a simple and user-friendly interface.

## 🚀 Features

- **Multi-Input Support:** Enter text manually or upload `.txt` and `.csv` files.
- **NLP Preprocessing:** Tokenization, stop-word removal, and WordNet lemmatization using NLTK.
- **Sentiment Analysis:** VADER-based classification into Positive, Negative, and Neutral categories.
- **Emotion Detection:** Transformer-based six-emotion classification.
- **Emotion Categories:** Anger, Fear, Joy, Love, Sadness, and Surprise.
- **Personalized Recommendations:** Supportive suggestions based on detected emotions.
- **User Authentication:** Registration and login with bcrypt password hashing.
- **Database Persistence:** PostgreSQL storage for user accounts, journal entries, recommendations, and feedback.
- **Dashboard:** Visual representation of emotional and sentiment analysis.
- **History:** View previous journal entries and search/filter records.
- **Admin Dashboard:** Administrative view of registered users and application information.
- **Feedback System:** Users can accept, reject, or comment on recommendations.
- **REST API:** FastAPI endpoints for authentication, analysis, recommendations, history, and feedback.
- **Command-Line Interface:** Analyze text directly through the terminal.

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | Streamlit |
| Backend / API | Python, FastAPI |
| Database | PostgreSQL |
| Database Connectivity | psycopg |
| NLP Preprocessing | NLTK |
| Sentiment Analysis | VADER |
| Emotion Classification | Hugging Face Transformers, DistilBERT |
| Deep Learning | PyTorch |
| Authentication | bcrypt |
| Data Visualization | Plotly |
| Data Processing | Pandas |
| API Documentation | Swagger UI |

## 🏗️ Project Structure

```text
MoodMentor/
│
├── app.py
├── cli.py
├── benchmark_500.py
├── database.sql
├── pyproject.toml
├── requirements.txt
├── README.md
├── .gitignore
├── .gitattributes
│
├── api/
│   ├── main.py
│   └── database.py
│
├── screens/
│   ├── admin.py
│   ├── analyze.py
│   ├── dashboard.py
│   ├── history.py
│   ├── home.py
│   ├── login.py
│   ├── profile.py
│   └── register.py
│
├── utils/
│   ├── database.py
│   ├── emotion_model.py
│   ├── recommendations.py
│   └── sentiment.py
│
├── models/
│   └── SixEmotionModel/
│       ├── config.json
│       ├── model.safetensors
│       ├── tokenizer.json
│       └── tokenizer_config.json
│
├── tests/
│   ├── test_sentiment.py
│   └── test_recommendations.py
│
└── .streamlit/
    └── secrets.toml (create locally; not included in GitHub)
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure the following software is installed:

- Python 3.11
- PostgreSQL
- Git
- Git Large File Storage (Git LFS)

### 1. Install and Initialize Git LFS

Git LFS is required to download the large emotion classification model.

```bash
git lfs install
```

### 2. Clone the Repository

```bash
git clone https://github.com/poojithadaddala/AI_Based-Employee-Wellness-Management-Platform.git

cd AI_Based-Employee-Wellness-Management-Platform
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For macOS/Linux:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the required project dependencies:

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the Database

1. Install and open PostgreSQL.
2. Create a database named `moodmentor_db`.
3. Execute the SQL commands from `database.sql`.
4. Create a `.streamlit` folder in the project root if it does not exist.
5. Create a `secrets.toml` file inside the `.streamlit` folder.
6. Configure the required PostgreSQL connection settings in `.streamlit/secrets.toml`.

**Important:** Never upload database passwords, API tokens, or other private credentials to GitHub.

### 6. Run the Streamlit Application

Make sure the virtual environment is activated.

```bash
python -m streamlit run app.py
```

The application will open in your browser.

### 7. Run the FastAPI Backend

Open another terminal in the project directory and activate the virtual environment.

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the FastAPI backend:

```bash
python -m uvicorn api.main:app --reload
```

API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## 🔌 API Endpoints

The application provides the following REST API endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check API health |
| GET | `/db-check` | Check database connectivity |
| POST | `/login` | Authenticate users |
| POST | `/analyze` | Analyze written text |
| POST | `/recommend` | Generate recommendations |
| GET | `/history` | Retrieve user history |
| POST | `/feedback` | Submit recommendation feedback |

Use the API documentation at `/docs` to explore available endpoints, request formats, and responses.

## 🧪 Testing and Performance

### Unit Testing

The project includes unit tests for sentiment analysis and recommendation generation.

Run the tests using:

```bash
python -m pytest -v
```

**Recorded test result:** 6 tests passed.

### Performance Benchmark

A benchmark was conducted using 500 text entries.

| Metric | Result |
|---|---:|
| Total entries | 500 |
| Processing time | 27.85 seconds |
| Average processing time | 0.0557 seconds |
| Target | Under 120 seconds |
| Result | Target achieved |

**Benchmark Note:**

The measurement covers the processing loop after model initialization and warm-up. It uses 10 sample sentences repeated to create 500 entries. It does not include application startup, database operations, or UI rendering.

## 🔐 Security and Responsible Use

- Passwords are protected using bcrypt hashing.
- User-specific data is associated with authenticated accounts.
- API access should follow the authentication and authorization mechanisms implemented in the application.
- Sensitive configuration files must remain private.
- Database credentials must never be committed to the public repository.
- MoodMentor is intended for emotional reflection and general well-being support.
- It is not a medical or mental-health diagnostic tool and should not replace professional support.

## ⚠️ Limitations

- Emotion predictions depend on the model and the wording of the input.
- A model prediction may not accurately represent a person's actual emotional state.
- Recommendations are general supportive suggestions, not professional treatment.
- Processing performance may vary depending on hardware and input size.
- Results should be interpreted as supportive information rather than definitive assessments of emotional health.

## 🎯 Project Objective

The main objective of MoodMentor is to combine NLP, machine learning, and an interactive web application to help users understand emotional patterns in their written reflections and receive supportive suggestions.

## 👩‍💻 Development

MoodMentor was developed as part of an academic internship project, with work covering application development, NLP, emotion classification, database integration, API development, testing, and packaging.

---

**MoodMentor — Understand your emotions, one reflection at a time. 🌱**
