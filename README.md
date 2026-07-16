# AI-Based Smart Visitor Management System

A full-stack college project that replaces manual visitor registers with a digital,
AI-powered platform. Visitors register online with a face photo; the system uses
face recognition to verify identity at entry and exit, logs timestamps, sends
email confirmations, and gives admins a simple dashboard.

## Tech Stack

| Layer          | Technology                                   |
|----------------|-----------------------------------------------|
| Frontend       | React.js, Tailwind CSS, React Router, Axios  |
| Backend        | Python FastAPI                                |
| AI             | OpenCV, face_recognition                      |
| Database       | Firebase Cloud Firestore                      |
| Authentication | Firebase Authentication (Admin login only)    |
| Storage        | Firebase Storage (visitor face images)        |
| Email          | Gmail SMTP                                    |

## Folder Structure

```
smart-visitor-system/
├── client/                  # React frontend
│   ├── src/
│   │   ├── components/      # Navbar, Footer, CameraCapture, ProtectedRoute
│   │   ├── pages/           # Home, Register, Success, Entry, Exit, Admin
│   │   ├── services/        # api.js (Axios), AuthContext.jsx
│   │   ├── firebase.js
│   │   └── App.jsx
│   └── .env.example
├── server/                  # FastAPI backend
│   ├── routes/
│   │   ├── visitor_routes.py
│   │   └── auth_routes.py
│   ├── main.py
│   ├── firebase_config.py
│   ├── face_recognition.py
│   ├── email_service.py
│   ├── requirements.txt
│   └── .env.example
├── firestore.rules
└── storage.rules
```

## Prerequisites

- Node.js 18+
- Python 3.10+ (face_recognition/dlib builds most reliably on 3.10–3.11)
- A Firebase project (free Spark plan is enough)
- A Gmail account with an **App Password** (not your normal password)

## 1. Firebase Setup

1. Go to [Firebase Console](https://console.firebase.google.com) → Create a new project.
2. **Authentication** → Sign-in method → enable **Email/Password**. Add one admin
   user manually (Authentication → Users → Add user).
3. **Firestore Database** → Create database (production mode) → later paste the
   contents of `firestore.rules` into the Rules tab and publish.
4. **Storage** → Get started → later paste `storage.rules` into the Rules tab.
5. **Project Settings → General → Your apps** → Add a Web app → copy the config
   values into `client/.env` (see below).
6. **Project Settings → Service accounts** → Generate new private key → save the
   JSON file as `server/firebase-credentials.json`.

## 2. Backend Setup

```bash
cd server
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

> **Note (dlib/face_recognition install):** `face_recognition` depends on `dlib`,
> which needs CMake and a C++ compiler.
> - **Windows:** install [CMake](https://cmake.org/download/) and Visual Studio
>   Build Tools (Desktop C++ workload) before `pip install`.
> - **macOS:** `brew install cmake`
> - **Linux:** `sudo apt install cmake build-essential`

```bash
cp .env.example .env
# edit .env: set FIREBASE_STORAGE_BUCKET, SMTP_EMAIL, SMTP_APP_PASSWORD
```

Place your downloaded `firebase-credentials.json` inside `server/`.

Run the backend:

```bash
uvicorn main:app --reload
```

API docs available at `http://localhost:8000/docs`.

## 3. Gmail SMTP Setup

1. Enable 2-Step Verification on your Google account.
2. Go to Google Account → Security → App Passwords → generate one for "Mail".
3. Put your Gmail address in `SMTP_EMAIL` and the 16-character app password in
   `SMTP_APP_PASSWORD` in `server/.env`.

## 4. Frontend Setup

```bash
cd client
npm install
cp .env.example .env
# edit .env with your Firebase web config + API base URL
npm run dev
```

App runs at `http://localhost:5173`.

## 5. Using the System

1. Visit the home page → **Register Visitor** → fill form → open camera → capture
   face → submit. You'll see a success screen with your Visitor ID.
2. Go to `/entry` → open camera → capture face → system recognizes you and logs
   entry time.
3. Go to `/exit` → same flow → logs exit time and sends exit email.
4. Go to **Admin Login** → sign in with the admin user you created in Firebase →
   view dashboard stats, search visitors, view details, or delete records.

## API Endpoints

| Method | Endpoint            | Description                          |
|--------|----------------------|---------------------------------------|
| POST   | `/register`          | Register a new visitor + face photo   |
| POST   | `/entry`              | Recognize face, record entry time     |
| POST   | `/exit`               | Recognize face, record exit time      |
| POST   | `/login`              | Verify admin Firebase ID token        |
| GET    | `/visitors`           | List/search visitors                  |
| GET    | `/visitlogs`          | List entry/exit logs                  |
| DELETE | `/visitor/{id}`       | Delete a visitor record               |

## Notes

- `server/face_recognition.py` is intentionally named to match the required
  project structure; it uses a small `sys.path` trick internally so it can still
  import the real third-party `face_recognition` library without name conflicts.
- All Firestore/Storage writes happen through the FastAPI backend (using the
  Firebase Admin SDK), which is why the security rules block direct client
  writes — this keeps face encodings and visitor data safe from tampering.
- For production, serve the backend behind HTTPS (SSL/TLS) — e.g. via a reverse
  proxy like Nginx with a Let's Encrypt certificate, or a host that provides TLS
  termination automatically.
