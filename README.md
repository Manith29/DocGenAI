
---

# AI-Assisted Document Authoring and Generation Platform

A full-stack web application that allows users to generate, refine, and export professional business documents (.docx and .pptx) using AI-powered content generation via the Google Gemini API.

## Features

* JWT-based user authentication
* Project creation and management
* AI-generated outlines and section-wise content
* Content refinement via natural language prompts
* Feedback and comment system for each section
* Export to Word (.docx) and PowerPoint (.pptx)
* Responsive interface built with Bootstrap
* Lightweight SPA-style frontend using vanilla JS

## Tech Stack

**Backend:** Flask 3, SQLite, JWT, Google Gemini API, python-docx, python-pptx
**Frontend:** HTML/CSS/JS, Bootstrap 5
**Language:** Python 3.8+

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd oceanai_project
```

### 2. Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Environment Variables

Create `.env` inside `backend`:

```
SECRET_KEY=your-secret-key
GEMINI_API_KEY=your-gemini-api-key
DATABASE_PATH=database.db
```

### 4. Initialize Database

```bash
python database.py
```

## Running the Application

### Backend

```bash
cd backend
source venv/bin/activate
python app.py
```

Runs at `http://localhost:5000`

### Frontend

```bash
cd frontend/templates
python3 -m http.server 8000
```

Open `http://localhost:8000`

## Usage

1. Register and log in.
2. Create a new project (Word or PowerPoint).
3. Add sections manually or generate an outline using AI.
4. Generate content per section or for all sections.
5. Refine content using natural language prompts.
6. Add comments and feedback.
7. Export the project as `.docx` or `.pptx`.

## API Overview

**Auth:**

* POST `/api/auth/register`
* POST `/api/auth/login`

**Projects:**

* GET `/api/projects`
* POST `/api/projects`
* GET `/api/projects/<id>`
* DELETE `/api/projects/<id>`

**Content Generation:**

* POST `/api/generate/outline`
* POST `/api/generate/content`

**Refinement:**

* POST `/api/sections/<id>/refine`
* POST `/api/sections/<id>/feedback`

**Export:**

* GET `/api/projects/<id>/export`

## Project Structure

```
oceanai_project/
├── backend/
│   ├── app.py
│   ├── auth.py
│   ├── gemini_service.py
│   ├── document_service.py
│   ├── database.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
├── frontend/
│   ├── templates/
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   └── editor.html
│   └── static/
│       ├── css/style.css
│       └── js/api.js
├── .gitignore
└── README.md
```

## Database Schema (Summary)

**Users:** id, username, password, timestamps
**Projects:** id, user_id, title, doc_type, topic, structure, timestamps
**Sections:** id, project_id, index, title, content, timestamps
**Refinements:** id, section_id, prompt, feedback, comment, timestamp

## Troubleshooting

* Activate the virtual environment if modules are missing.
* Ensure `.env` is configured correctly.
* For database issues, remove `database.db` and reinitialize.
* Check browser DevTools for frontend errors.

## Security Notes

* Do not commit `.env`
* Use strong secret keys
* Replace SQLite with a production-grade DB when deploying
* Enable HTTPS and rate limiting for production

## License

This project is for academic and educational use.

---


