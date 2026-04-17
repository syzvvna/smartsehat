# smartSehat 🩺

An AI-powered healthcare assistant web app built for the **smartSehat Hackathon**. Helps patients in Brunei Darussalam manage appointments, track medications, and get health guidance — all through a conversational AI interface.

---

## Features

- 🤖 **AI Health Chatbot** — Powered by Google Gemini, answers health questions in English & Bahasa Melayu
- 📅 **Appointment Booking** — Patients can book, view, and track appointments via chat
- 💊 **Medication Tracker** — View prescribed medications and daily reminder schedules
- 👨‍⚕️ **Doctor Dashboard** — Doctors can approve/reject/complete appointments and look up patient medications
- 🌐 **Bilingual UI** — Full English & Bahasa Melayu support across all pages
- 🔐 **Role-based Login** — Separate flows for patients (BruHIMS / IC) and doctors

---

## Tech Stack

| Layer     | Technology                        |
|-----------|-----------------------------------|
| Backend   | Python, Flask                     |
| Database  | PostgreSQL (psycopg2)             |
| AI        | Google Gemini 1.5 Flash           |
| Frontend  | HTML, Tailwind CSS, Vanilla JS    |
| Auth      | Flask Sessions                    |

---

## Getting Started

### Prerequisites
- Python 3.9+
- PostgreSQL
- A [Google Gemini API key](https://aistudio.google.com/app/apikey) (free)

### 1. Clone the repo
```bash
git clone https://github.com/zelf89/hackathon_smart_health.git
cd hackathon_smart_health
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up the database
```bash
psql -U postgres -c "CREATE DATABASE smarthealthai;"
psql -U postgres -d smarthealthai -f smarthealthai.sql
```

### 4. Create a `.env` file
```env
SECRET_KEY="your_secret_key_here"
DATABASE_NAME="smarthealthai"
DATABASE_USERNAME="postgres"
DATABASE_PASSWORD="your_postgres_password"
GEMINI_KEY="your_gemini_api_key"
```

### 5. Run the app
```bash
python app.py
```
Visit `http://localhost:5000`

---

## Test Credentials

| Role    | ID    | Password |
|---------|-------|----------|
| Patient | `143` | `123` (BruHIMS) |
| Doctor  | `1`   | `456` |

---

## Screenshots

> *(Add screenshots of the landing page, chat, appointments, and doctor dashboard here)*

---

## Project Structure

```
hackathon_smart_health/
├── app.py                  # Flask routes & Gemini integration
├── requirements.txt        # Python dependencies
├── smarthealthai.sql       # PostgreSQL schema & seed data
├── static/
│   └── js/
│       └── main_script.js  # Chat UI logic
└── templates/
    ├── login.html          # Landing + auth page
    ├── main_page.html      # AI chat interface
    ├── appointments.html   # Patient appointments
    ├── medications.html    # Patient medications
    └── doctor.html         # Doctor dashboard
```

---

## Built With ❤️ at smartSehat Hackathon
