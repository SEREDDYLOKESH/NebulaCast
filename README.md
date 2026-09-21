# NebulaCast: Cloud-Native Video Streaming Backend System

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg)](https://www.postgresql.org/)
[![React](https://img.shields.io/badge/React-18.2-61DAFB.svg)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5.0-646CFF.svg)](https://vitejs.dev/)
[![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED.svg)](https://www.docker.com/)

**Capstone Project**: B.Tech CSE Final-Year (Cloud Native Software Engineering Specialization)  
**Current Milestone**: Capstone Review-2 — System Design & Partial Implementation

---

## 1. Project Overview & Problem Statement

### Problem Statement
Traditional monolithic video platforms tightly couple storage, metadata indexing, and web delivery into single compute instances. When handling high-concurrency video delivery and large file payloads, this design leads to:
1. **Memory Exhaustion**: Loading multi-megabyte video files fully into RAM during retrieval.
2. **Database Bloat**: Storing raw binary video blobs inside relational databases, crashing query caches and slowing transactional workloads.
3. **High Latency & Buffer Time**: Lack of standard HTTP Range requests preventing clients from seeking or playing videos immediately.

### Objectives
**NebulaCast** solves these issues by decoupling video metadata from storage payloads via a cloud-native architecture:
- **FastAPI Asynchronous Engine**: Non-blocking I/O handling high concurrency.
- **Relational Metadata Indexing**: PostgreSQL stores structured metadata, ownership, and storage keys without binary bloat.
- **Chunked File Streaming with HTTP Range Support**: Streaming video data in discrete byte chunks (`HTTP 206 Partial Content`) allowing instant player scrubbing with minimal RAM utilization.
- **Pluggable Storage Abstraction**: Clean interface allowing seamless switching between local storage (Review-2) and AWS S3 object storage (Review-3).
- **Responsive React Frontend**: Clean, modern interface enabling authentication, video uploads, video library management, and HTML5 video streaming.

---

## 2. Architecture & Data Flow

```
[ React + Vite Client ]
       │
       │ HTTP / JSON (Bearer JWT)
       ▼
[ FastAPI Backend Gateway (:8000) ]
       │
       ├─── 1. Authentication & Ownership Verification (JWT + bcrypt)
       │
       ├─── 2. Relational Metadata (CRUD)
       │         │
       │         ▼
       │    [ PostgreSQL Database (:5432) ]
       │         - users table
       │         - videos table
       │
       └─── 3. Video Binary Streams (Chunked I/O)
                 │
                 ▼
            [ Storage Service Abstraction ]
                 │
                 ├── [ Review-2: LocalStorageService (storage/videos/) ]
                 └── [ Review-3: S3StorageService (AWS S3 Bucket) ]
```

### Video Streaming Flow (RFC 7233 Range Requests)
```
Frontend <video>                   FastAPI Backend                      Storage
      │                                   │                                │
      │ 1. GET /videos/{id}/stream        │                                │
      │    Header: Range: bytes=0-1048575 │                                │
      │ ─────────────────────────────────>│                                │
      │                                   │ 2. Seek byte 0 to 1MB          │
      │                                   │ ──────────────────────────────>│
      │                                   │ 3. Return 1MB chunk generator  │
      │                                   │ <──────────────────────────────│
      │ 4. HTTP 206 Partial Content       │                                │
      │    Content-Range: bytes 0-1MB/25MB│                                │
      │ <─────────────────────────────────│                                │
```

---

## 3. Database Schema (Entity Relationship)

```
┌───────────────────────────────────────┐
│                 users                 │
├───────────────────────────────────────┤
│ id            : INT (PK, Auto-Inc)    │
│ username      : VARCHAR(100) NOT NULL │
│ email         : VARCHAR(255) UNIQUE   │
│ password_hash : VARCHAR(255) NOT NULL │
│ created_at    : TIMESTAMPTZ DEFAULT   │
└───────────────────────────────────────┘
                   │
                   │ 1 : N (CASCADE DELETE)
                   ▼
┌───────────────────────────────────────┐
│                videos                 │
├───────────────────────────────────────┤
│ id            : INT (PK, Auto-Inc)    │
│ title         : VARCHAR(255) NOT NULL │
│ filename      : VARCHAR(255) NOT NULL │
│ content_type  : VARCHAR(100) NOT NULL │
│ size          : BIGINT NOT NULL       │
│ storage_key   : VARCHAR(255) UNIQUE   │
│ owner_id      : INT (FK -> users.id)  │
│ created_at    : TIMESTAMPTZ DEFAULT   │
└───────────────────────────────────────┘
```

---

## 4. Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend** | Python 3.12, FastAPI, Uvicorn | Asynchronous REST API server |
| **Database** | PostgreSQL 16, SQLAlchemy 2.0 | Relational metadata persistence & ORM |
| **Security** | JWT (PyJWT), bcrypt | Stateless authentication & password hashing |
| **Storage** | Local Filesystem / `StorageService` | Abstracted binary storage (S3 ready) |
| **Frontend** | React 18, Vite 5, React Router 6 | Single Page Application (SPA) |
| **Testing** | pytest, httpx, TestClient | Automated unit & integration testing |
| **DevOps** | Docker, Docker Compose | Containerization & service orchestration |

---

## 5. Local Setup & Installation

### Prerequisites
- Python 3.12+
- Node.js 18+ and npm
- PostgreSQL 16 (running on localhost:5432)

---

### Step 1: Database Setup
Make sure PostgreSQL is running, then create the database:
```powershell
$env:PGPASSWORD="postgres"; psql -U postgres -d postgres -c "CREATE DATABASE nebulacast;"
```

---

### Step 2: Backend Setup
```powershell
# 1. Navigate to backend directory
cd backend

# 2. Create and activate Python virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment variables
Copy-Item .env.example .env

# 5. Run automated test suite (19 test cases)
pytest -v

# 6. Start backend development server
uvicorn app.main:app --reload --port 8000
```
Backend will be live at `http://127.0.0.1:8000`.  
Interactive Swagger API docs: `http://127.0.0.1:8000/docs`.

---

### Step 3: Frontend Setup
In a new terminal window:
```powershell
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Copy environment configuration
Copy-Item .env.example .env

# 4. Start frontend development server
npm run dev
```
Frontend will be live at `http://localhost:5173`.

---

## 6. API Reference (Swagger & Postman)

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | No | Register new user account |
| `POST` | `/auth/login` | No | Login and obtain JWT access token |
| `GET` | `/users/me` | Bearer JWT | Fetch current user profile |
| `POST` | `/videos/upload` | Bearer JWT | Upload video (multipart/form-data) |
| `GET` | `/videos` | Bearer JWT | List current user's videos |
| `GET` | `/videos/{id}` | Bearer JWT | Retrieve video metadata |
| `GET` | `/videos/{id}/stream` | JWT / ?token | Stream video with Range support |
| `DELETE` | `/videos/{id}` | Bearer JWT | Delete video file and metadata |
| `GET` | `/health` | No | Service liveness probe |

A complete **Postman collection** is provided in `postman_collection.json`.

---

## 7. Docker & Containerized Deployment

To start all services (PostgreSQL, Backend, Frontend) with Docker Compose:
```bash
docker compose up --build
```
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- Swagger Docs: `http://localhost:8000/docs`

---

## 8. Review-2 Live Demonstration Script

1. **Start System**: Backend (`uvicorn app.main:app --port 8000`), Frontend (`npm run dev`), PostgreSQL service.
2. **Access App**: Open browser to `http://localhost:5173`.
3. **Register**: Sign up with username `demouser`, email `demo@example.com`, password `password123`.
4. **Login**: Authenticate and view redirected Dashboard.
5. **Upload Video**:
   - Click **+ Upload Video**.
   - Provide Title: "Capstone Prototype Demo".
   - Select sample `.mp4` file and click **Upload Video**.
6. **Dashboard Inspection**:
   - Verify video card displays formatted file size, title, and timestamp.
7. **Stream & Seek**:
   - Click **Watch**.
   - Observe instant playback in the HTML5 video player.
   - Scrub to different time positions; inspect browser Network tab to observe `HTTP 206 Partial Content` with `Content-Range` headers.
8. **Verify PostgreSQL Metadata**:
   - Run `psql -U postgres -d nebulacast -c "SELECT id, title, filename, size, storage_key FROM videos;"`.
9. **Delete Video**:
   - Return to Dashboard, click **Delete**, confirm modal dialog.
   - Verify card disappears and database record is removed.
10. **Swagger UI**:
    - Open `http://127.0.0.1:8000/docs` to demonstrate OpenAPI contract compliance.

---

## 9. Future Work (Capstone Review-3 & Final)
- [ ] AWS S3 Object Storage integration via `S3StorageService`
- [ ] Adaptive Bitrate Streaming (HLS / MPEG-DASH) using FFmpeg worker pods
- [ ] Kubernetes cluster manifests (Deployments, StatefulSets, Ingress)
- [ ] Prometheus metrics & Grafana dashboard for streaming telemetry
- [ ] Distributed Redis caching for video metadata and token blacklisting
