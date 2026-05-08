# 📄 Document Extraction Platform

A Python-based intelligent document extraction platform using **OCR + LLM**.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI |
| OCR | Tesseract (via pytesseract) |
| LLM | OpenAI GPT |
| Database | PostgreSQL / SQLite |
| ORM | SQLAlchemy |
| UI | Streamlit |
| Logging | Loguru |
| Validation | Pydantic v2 |
| Config | pydantic-settings |

---

## Supported Document Types
- 🪪 **Aadhaar Card** — name, number, DOB, gender, address
- 🚗 **Driving Licence** — name, licence number, DOB, expiry, vehicle class
- 📕 **Passport** — name, number, nationality, DOB, expiry
- 🧾 **Invoice** — vendor, customer, amount, tax, items

---

## Project Structure

```
document extraction/
├── app/
│   ├── main.py                   # FastAPI entry point
│   ├── config/settings.py        # pydantic-settings config
│   ├── models/document.py        # SQLAlchemy ORM model
│   ├── schemas/document.py       # Pydantic request/response schemas
│   ├── services/
│   │   ├── ocr_service.py        # Tesseract OCR
│   │   ├── llm_service.py        # OpenAI LLM
│   │   └── extraction_service.py # Pipeline orchestrator (Facade pattern)
│   ├── repositories/
│   │   └── document_repository.py# DB CRUD (Repository pattern)
│   ├── api/routes.py             # FastAPI route handlers
│   ├── templates/document_templates.py  # Field templates per doc type
│   ├── database/connection.py    # SQLAlchemy engine + session
│   └── logger/logger.py          # Loguru logger setup
├── ui/streamlit_app.py           # Streamlit frontend
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup & Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Tesseract OCR
Download from: https://github.com/UB-Mannheim/tesseract/wiki

### 3. Configure Environment
```bash
# Copy example env file
copy .env.example .env

# Edit .env and set your values:
# - OPENAI_API_KEY
# - DATABASE_URL (optional, SQLite used by default)
# - TESSERACT_CMD (path to tesseract.exe)
```

### 4. Run FastAPI Backend
```bash
uvicorn app.main:app --reload
# API docs: http://localhost:8000/docs
```

### 5. Run Streamlit UI
```bash
streamlit run ui/streamlit_app.py
# UI: http://localhost:8501
```

---

## API Endpoints

| Method | URL | Description |
|---|---|---|
| POST | `/api/extract` | Upload image and extract fields |
| GET | `/api/documents` | List all documents |
| GET | `/api/documents/{id}` | Get document by ID |
| GET | `/` | Health check |

---

## Design Principles Applied
- **SOLID** — each class has one responsibility
- **Repository Pattern** — DB operations isolated in repository
- **Facade Pattern** — ExtractionService hides OCR + LLM complexity
- **Dependency Injection** — services injected via constructor
- **Template Method** — field templates drive extraction per doc type
- **Clean Code** — every file, class, and function has comments
