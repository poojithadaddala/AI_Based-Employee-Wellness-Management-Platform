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
    └── secrets.toml
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd MoodMentor
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your actual repository URL.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Database

- Install and open PostgreSQL.
- Create a database named `moodmentor_db`.
- Execute the SQL commands from `database.sql`.
- Configure the required database connection settings in `.streamlit/secrets.toml`.

**Important:** Never upload database passwords, API tokens, or other private credentials to GitHub.

### 5. Run the Streamlit Application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

### 6. Run the FastAPI Backend

Open another terminal and execute:

```bash
python -m uvicorn api.main:app --reload
```

API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check API health |
| GET | `/db-check` | Check database connectivity |
| POST | `/login` | Authenticate users |
| POST | `/analyze` | Analyze written text |
| POST | `/recommend` | Generate recommendations |
| GET | `/history` | Retrieve user history |
| POST | `/feedback` | Submit recommendation feedback |

Authenticated endpoints require the appropriate authorization token.

## 🧪 Testing and Performance

### Unit Testing

The project includes unit tests for sentiment analysis and recommendation generation.

Run the tests using:

```bash
python -m pytest -v
```

**Current test result:** 6 tests passed.

### Performance Benchmark

A benchmark was conducted using 500 text entries.

| Metric | Result |
|---|---:|
| Total entries | 500 |
| Processing time | 27.85 seconds |
| Average processing time | 0.0557 seconds |
| Target | Under 120 seconds |
| Result | Target achieved |

**Benchmark note:** The measurement covers the processing loop after model initialization and warm-up. It uses 10 sample sentences repeated to create 500 entries. It does not include application startup, database operations, or UI rendering.

## 🔐 Security and Responsible Use

- Passwords are protected using bcrypt hashing.
- User-specific data is associated with authenticated accounts.
- API endpoints use authentication and authorization checks.
- Sensitive configuration files must remain private.
- MoodMentor is intended for emotional reflection and general well-being support.
- It is not a medical or mental-health diagnostic tool and should not replace professional support.

## ⚠️ Limitations

- Emotion predictions depend on the model and the wording of the input.
- A model prediction may not accurately represent a person's actual emotional state.
- Recommendations are general supportive suggestions, not professional treatment.
- Processing performance may vary depending on hardware and input size.

## 🎯 Project Objective

The main objective of MoodMentor is to combine NLP, machine learning, and an interactive web application to help users understand emotional patterns in their written reflections and receive supportive suggestions.

## 👩‍💻 Development

MoodMentor was developed as part of an academic internship project, with work covering application development, NLP, emotion classification, database integration, API development, testing, and packaging.

---

**MoodMentor — Understand your emotions, one reflection at a time. 🌱**
:::