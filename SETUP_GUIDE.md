Here is the **cleanest possible version**, only what is needed to run the project and where to put the keys.

---

# Setup & Run Guide

## 1. Add Environment Variables

Go to the backend folder and create the `.env` file:

```bash
cd backend
cp .env.example .env
```

Open `.env` and set:

```
SECRET_KEY=your-secret-key
GEMINI_API_KEY=your-gemini-api-key
DATABASE_PATH=database.db
```

* `SECRET_KEY`: any long random string
* `GEMINI_API_KEY`: the API key from Google AI Studio

Save the file.

---

## 2. Run Project 

```bash
./start.sh
```

---

## 3. Run Backend and Frontend separately (alternate)

```bash
python app.py
```

Backend will start on **[http://localhost:5000](http://localhost:5000)**

---


In another terminal:

```bash
cd frontend
python3 -m http.server 8000
```

Frontend will be available at **[http://localhost:8000](http://localhost:8000)**

---

That's it. The project is now running.
