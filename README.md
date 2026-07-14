# Face Verification MVP

Account sharing prevention system using webcam-based face verification for E-Learning platforms.

## Overview

This project demonstrates how an online learning platform can prevent account sharing using 1:1 face verification. The system verifies that the person accessing a lecture is the legitimate account owner.

### Key Features

- **1:1 Face Verification**: Compares current face with registered face
- **Passive Liveness Detection**: Anti-spoofing without user interaction
- **Real-time Verification**: Fast verification during lecture access
- **Privacy-First**: Stores only face embeddings, not raw images

## Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **DeepFace** - Face detection, recognition, and anti-spoofing
- **SQLAlchemy** - Database ORM
- **SQLite** - Lightweight database

### Frontend
- **Next.js 14** - React framework with App Router
- **Tailwind CSS** - Utility-first CSS framework
- **react-webcam** - Webcam integration

## Project Structure

```
face-verification-mvp/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── ai/             # Face AI services
│   │   ├── models/         # Database & schemas
│   │   └── utils/          # Utilities
│   └── requirements.txt
├── frontend/                # Next.js frontend
│   ├── src/
│   │   ├── app/            # Pages
│   │   ├── components/     # React components
│   │   └── lib/            # API client
│   └── package.json
└── database/                # SQLite database
```

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+
- pip
- npm or yarn

### Backend Setup

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Copy environment file:
   ```bash
   cp .env.example .env
   ```

5. Run the server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

### Frontend Setup

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Usage

### 1. Register Account
- Go to http://localhost:3000/register
- Fill in your details and create account

### 2. Register Face
- After login, go to "Register Face"
- Position your face in the webcam frame
- Click "Capture Photo"
- Wait for processing

### 3. Access Lectures
- Go to "Lectures" page
- Click "Start Lecture"
- Webcam will open for verification
- If verified, lecture access is granted

## API Endpoints

### Authentication
- `POST /api/auth/register` - Create new account
- `POST /api/auth/login` - Login and get token
- `GET /api/auth/me` - Get current user

### Face Verification
- `POST /api/face/register` - Register face embedding
- `GET /api/face/status` - Check registration status
- `POST /api/face/verify` - Verify identity
- `GET /api/face/verification-history` - View history

### Lectures
- `GET /api/lectures/` - List all lectures
- `GET /api/lectures/{id}` - Get lecture details
- `POST /api/lectures/{id}/access` - Verify and access lecture

## Security Features

- JWT authentication
- Password hashing with bcrypt
- Rate limiting
- CORS protection
- Input validation

## Privacy

- Only face embeddings are stored (not images)
- Embeddings are non-reversible
- Users can request data deletion
- GDPR-compliant design

## License

MIT License
