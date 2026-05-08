# 📄 Intelligent Document Extraction Platform

A Python-based intelligent document extraction platform using **OCR + LLM (GPT)**.
Upload a document image → get structured data extracted automatically.

---

## 🎯 What It Does

| Document Type | Fields Extracted |
|---|---|
| 🪪 **Aadhaar Card** | Name, Aadhaar Number, DOB, Gender, Address |
| 🚗 **Driving Licence** | Name, Licence No, DOB, Expiry, Vehicle Class |
| 📕 **Passport** | Name, Passport No, Nationality, DOB, Expiry |
| 🧾 **Invoice** | Vendor, Customer, Amount, Tax, Items |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend API | **FastAPI** |
| OCR | **Tesseract** (via pytesseract) |
| LLM | **OpenAI GPT-3.5** |
| Database | **SQLite** (dev) / **PostgreSQL** (prod) |
| ORM | **SQLAlchemy** |
| UI | **Streamlit** |
| Logging | **Loguru** |
| Validation | **Pydantic v2** |
| Config | **pydantic-settings** |

---

## 🚀 Quick Start (3 Options)

### ✅ Option 1 — Docker (Easiest — No Setup Needed)
> Requires: [Docker Desktop](https://www.docker.com/products/docker-desktop/)

```bash
# 1. Clone the repo
git clone https://github.com/Rutujakb592/Intelligent-document-extraction-platform.git
cd Intelligent-document-extraction-platform

# 2. Create .env file with your OpenAI key
copy .env.example .env
# Edit .env and set: OPENAI_API_KEY=your-key-here

# 3. Run everything with ONE command
docker-compose up

# Open:
#   UI:       http://localhost:8501
#   API Docs: http://localhost:8000/docs
```

---

### ✅ Option 2 — Local Python Setup

**Prerequisites:**
- Python 3.11+
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) installed

```bash
# 1. Clone the repo
git clone https://github.com/Rutujakb592/Intelligent-document-extraction-platform.git
cd Intelligent-document-extraction-platform

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Create and configure .env
copy .env.example .env
# Then edit .env — set your OPENAI_API_KEY

# 4. Run FastAPI backend (Terminal 1)
python -m uvicorn app.main:app --reload

# 5. Run Streamlit UI (Terminal 2)
python -m streamlit run ui/streamlit_app.py
```

Open:
- **UI:** http://localhost:8501
- **API Docs:** http://localhost:8000/docs

---

### ✅ Option 3 — Live Demo via ngrok

```bash
# After starting the server locally:
python share.py

# Prints a public URL like:
#   https://abc123.ngrok-free.app/docs
# Share this URL — works from any browser, anywhere
```

---

## ⚙️ Environment Variables (.env)

Copy `.env.example` → `.env` and fill in:

```env
DATABASE_URL=sqlite:///./documents.db       # or PostgreSQL URL
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
OPENAI_API_KEY=sk-your-key-here             # from platform.openai.com
OPENAI_MODEL=gpt-3.5-turbo
```

> ⚠️ **Never commit `.env` to git** — it's in `.gitignore`

---

## 📁 Project Structure

```
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── config/settings.py         # pydantic-settings config
│   ├── models/document.py         # SQLAlchemy ORM model
│   ├── schemas/document.py        # Pydantic schemas
│   ├── services/
│   │   ├── ocr_service.py         # Tesseract OCR
│   │   ├── llm_service.py         # OpenAI GPT
│   │   └── extraction_service.py  # Pipeline (Facade pattern)
│   ├── repositories/
│   │   └── document_repository.py # Repository pattern
│   ├── api/routes.py              # FastAPI routes
│   ├── templates/document_templates.py  # Field templates
│   ├── database/connection.py     # SQLAlchemy setup
│   └── logger/logger.py           # Loguru logger
├── ui/streamlit_app.py            # Streamlit frontend
├── Dockerfile                     # Container definition
├── docker-compose.yml             # Run both services
├── share.py                       # ngrok public URL sharing
├── requirements.txt
└── .env.example                   # Config template
```

---

## 🔌 API Endpoints

| Method | URL | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/api/extract` | Upload image + extract fields |
| `GET` | `/api/documents` | List all documents |
| `GET` | `/api/documents/{id}` | Get document by ID |

Try them live at: **http://localhost:8000/docs**

---

## 🏗️ Design Principles

| Principle | Implementation |
|---|---|
| **SOLID** | Each class has one responsibility |
| **Repository Pattern** | DB logic isolated in `document_repository.py` |
| **Facade Pattern** | `ExtractionService` hides OCR + LLM complexity |
| **Dependency Injection** | Services passed via constructor |
| **Template Method** | Field templates per document type |
| **Clean Code** | Every file, class, function has comments |
| **Loguru Logging** | Structured logs in every service |
| **Exception Handling** | Try/except with meaningful messages everywhere |
