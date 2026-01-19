
<div align="center">
  <h1>🛡️ SentinelStream</h1>
  <h3>High Throughput Transaction Guard</h3>
  <p><i>Processing thousands of card transactions per second with < 200ms latency.</i></p>

  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Nginx-009639?style=for-the-badge&logo=nginx&logoColor=white" alt="Nginx">
  <img src="https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white" alt="Celery">
  <img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/ML-Scikit--Learn-F7931E?style=for-the-badge&logo=scikit-learn" alt="ML">
</div>

---

## 📌 Project Overview
**SentinelStream** is a real-time fraud detection system designed for neo-banks. It sits strategically between the payment gateway and the ledger, utilizing a hybrid approach of **rule-based engines** and **predictive ML models** to flag suspicious activity instantly.


## 🖥️ UI/UX Showcase (Wireframes)
The Admin Dashboard provides a centralized view for fraud analysts to monitor transaction velocity and refine ML thresholds.

| **Dashboard Overview** | **Real-time Transactions** |
| :---: | :---: |
| ![Home](document/Admin%20Dashboard%20by%20wireframes%20(UI-UX)/Dashboard-Home.png) | ![Transactions](document/Admin%20Dashboard%20by%20wireframes%20(UI-UX)/Dashboard-Transcations.png) |
| *High-level fraud metrics* | *Granular transaction logs* |

| **Mobile Monitoring** | **System Settings** |
| :---: | :---: |
| ![AppView](document/Admin%20Dashboard%20by%20wireframes%20(UI-UX)/Dashboard-Appview.png) | ![Settings](document/Admin%20Dashboard%20by%20wireframes%20(UI-UX)/Dashboard-Settings.png) |
| *Responsive mobile view* | *ML Threshold & Rule configuration* |

## 🏗️ Architecture
* **FastAPI:** High-performance real-time API layer.
* **Celery & Redis:** Asynchronous task queue for fraud alerts and email notifications.
* **ML Engine:** Isolation Forest scoring for probabilistic fraud detection.
* **Nginx:** Reverse proxy handling SSL termination and load distribution.
* **PostgreSQL:** Structured transaction storage using a Star Schema.



## 🎯 Key Features
- **Real-time Scoring:** Under 200ms response time per transaction.
- **JWT Security:** Stateless authentication for protected endpoints.
- **Containerized:** Full multi-service deployment using Docker Compose.

---

## 🚀 Installation & Setup

### 1. Production Deployment (Recommended)
The entire stack (API, Worker, Redis, DB, Nginx) is containerized for consistency.

```bash
# Build and start all services in detached mode
docker compose up --build -d

```

### 2. Manual Worker & Server Setup

If running locally for development:

**Start Redis (Broker):**
Ensure Redis is running on `localhost:6379`.

**Start Celery Worker:**

```bash
# From the root directory
python -m celery -A app.tasks worker --loglevel=info --pool=solo

```

**Start FastAPI Server:**

```bash
uvicorn main:app --reload

```

---

## 🛠️ Tech Stack & Commands

| Service | Technology | Command |
| --- | --- | --- |
| **API** | FastAPI / Uvicorn | `uvicorn main:app` |
| **Worker** | Celery | `python -m celery -A app.tasks worker` |
| **Proxy** | Nginx | `docker compose up nginx` |
| **Testing** | PyTest / Locust | `pytest --cov=app` |

### 🔒 Security & Testing

* **JWT Auth:** All transaction endpoints require a Bearer Token.
* **Code Coverage:** Mandatory check for >80% test coverage.
* **Nginx SSL:** Configured in `nginx/nginx.conf` for secure HTTPS traffic.


### 📈 Performance Benchmarking
We utilized **Locust** to simulate high-throughput traffic and ensure the system maintains < 200ms latency under heavy load.

![Locust Test Result](document/Testing/Locas%20Test.png)

*The system successfully handled sustained concurrent requests with a 0% failure rate.*
---

## 📅 Development Roadmap

* [x] **Week 1:** Planning, SRS, DB Schema, CI/CD.
* [x] **Week 2:** Core API & PostgreSQL Integration.
* [x] **Week 3:** ML Engine (Isolation Forest) & Celery Integration.
* [ ] **Week 4:** Full Service Containerization & Security Audit.
