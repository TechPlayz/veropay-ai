# 🛡️ VeroPay AI

### AI-Powered Fair Pay & Safety Companion for Gig Workers

**Submission for SYNAPTRIX 2026**  
BMSCE IEEE Computer Society × Protocol

---

## 🎯 Problem Statement Chosen

**Domain:** GigShield — Gig Economy & Informal Sector Tech

**Problem Statement:**  
Build an AI-powered companion for gig workers that goes beyond simple earnings tracking — acting as a financial coach, safety net, and rights advisor that helps workers understand whether their earnings are fair, safe, and sustainable.

---

## 👥 Team

**Team Name:** RUNTIME ERRORS

**Team Members:**
- AKSHAY KS
- SHAMANTH S ULLOOR
- PRATHAM PRAVEEN PRABHU

---

## 💡 Our Solution

**VeroPay AI** is an intelligent companion designed to help gig workers understand the true value of every ride or delivery they complete.

Instead of showing only raw earnings, VeroPay evaluates each ride using real operating factors such as distance, travel time, fuel cost, vehicle maintenance, traffic, weather, and platform-specific adjustments.

The platform calculates an estimated fair fare, generates a **Fairness Score**, identifies potentially unfair rides, and provides an actionable recommendation to the worker.

VeroPay also integrates an AI assistant powered by **Google Gemini**, OCR-based data extraction, route intelligence, live weather information, earnings analytics, and automated payment-review guidance — bringing fair-pay analysis and worker support into one platform.

---

# ✨ Key Features

## ⚖️ Intelligent Ride Fairness Analysis

VeroPay evaluates a ride using:

- Offered fare
- Distance travelled
- Ride duration
- Vehicle mileage
- Fuel price
- Maintenance cost
- Traffic conditions
- Weather conditions
- Gig platform

It then calculates:

- Estimated fuel cost
- Estimated maintenance cost
- Time cost
- Expected fair fare
- Estimated net profit
- Fairness Score
- Ride recommendation

Based on the calculated score, rides are classified into recommendations such as:

- **Accept**
- **Good Ride**
- **Think Before Accepting**
- **Reject**

This helps workers evaluate the economic value of a job instead of relying only on the payout displayed by the platform.

---

## 🧮 Fairness Engine

VeroPay uses a transparent cost-based fairness model.

The estimated fair fare considers:

```text
Fair Fare =
Base Fare
+ Fuel Cost
+ Maintenance Cost
+ Time Cost
+ Traffic Adjustment
+ Weather Adjustment
+ Platform Adjustment
```

The Fairness Score compares the offered payout with the estimated fair payout:

```text
Fairness Score = (Offered Fare / Expected Fair Fare) × 100
```

The score is capped at 100%.

This provides an explainable benchmark rather than treating the platform payout as automatically fair.

---

## 🗺️ Smart Route Analysis

Workers can enter their pickup and drop-off locations and VeroPay automatically retrieves route information.

Using **OpenRouteService**, the system can determine:

- Real road distance
- Estimated journey duration
- Geocoded pickup location
- Geocoded destination

This reduces manual data entry and improves the accuracy of the fairness calculation.

---

## 🌦️ Live Weather-Aware Analysis

When optional **Open-Meteo** lookup is enabled, VeroPay can fill in weather for a route. If lookup is unavailable or returns an unmapped condition, the worker selects weather manually.

Weather conditions are converted into categories such as:

- Sunny
- Rain
- Storm
- Extreme Heat

Difficult weather conditions can increase the estimated fair compensation for a ride.

This allows the fairness model to account for working conditions instead of judging every ride under identical assumptions.

---

## 🤖 VeroPay AI Assistant

VeroPay includes an AI assistant powered by **Google Gemini**.

Workers can ask questions such as:

> "Was my last ride fairly paid?"

> "Why was this ride marked unfair?"

> "How can I improve my earnings?"

> "How should I dispute a payment?"

> "Explain my underpayment."

When Gemini is configured, the assistant receives the signed-in worker's recent ride estimates and the submitted chat history. Private chat has no web grounding.

---

## 📸 OCR-Powered Ride Extraction

VeroPay uses **EasyOCR** to extract information from screenshots.

An authenticated worker can upload a screenshot through the ride OCR API, which attempts to identify:

- Fare
- Distance
- Ride duration

This reduces the amount of information workers need to enter manually.

---

## 🚗 Vehicle RC OCR

During signup, users can optionally scan an image of their vehicle Registration Certificate or enter vehicle information manually.

VeroPay's OCR pipeline attempts to identify vehicle information such as:

- Manufacturer
- Model
- Manufacturing year
- Fuel type

Vehicle OCR runs locally when the models are provisioned. Workers review the extracted fields and enter mileage manually. Signup submits the reviewed fields without uploading the document again.

---

## 📊 Earnings Dashboard

The VeroPay dashboard provides workers with a simple overview of their work and earnings.

Dashboard metrics include:

- Today's earnings
- Total rides
- Average fairness
- Potential lost earnings
- Earnings overview
- Fair-pay summary
- Flagged rides

This turns individual ride analysis into useful long-term earnings intelligence.

---

## 📜 Ride History

Workers can view their previous jobs and analyze their earning history.

The ride history supports:

- Viewing previous rides
- Searching rides by platform
- Filtering fair and flagged rides
- Reviewing fairness information
- Viewing potential lost earnings
- Deleting stored ride records

---

## 📝 Payment Review / Complaint Assistance

When a ride appears significantly underpaid, VeroPay can help the worker prepare a structured payment-review message.

Instead of simply telling the worker that a ride is unfair, the platform provides the information required to understand and question the payout.

---

## 🌐 Multi-Platform Support

VeroPay is designed to work across multiple gig platforms instead of locking workers into a single ecosystem.

Currently supported platform options include:

- Uber
- Rapido
- Swiggy
- Zomato
- Blinkit
- Porter
- Other platforms

This gives workers a unified way to evaluate earnings across different gig apps.

---

## 🔐 User Authentication & Profiles

VeroPay provides account-based access with:

- User registration
- Login
- Protected application routes
- User profiles
- Vehicle information
- Authenticated job history

Sensitive passwords are not stored as plain text.

---

# 🧠 AI Component

## What AI is used?

VeroPay uses:

- **Google Gemini API** — conversational AI and intelligent text processing
- **EasyOCR** — screenshot and vehicle-document text extraction
- **VeroPay Fairness Engine** — explainable algorithmic fair-fare estimation

---

## What does AI do in the application?

### 1. Gig Worker AI Assistant

Gemini powers the VeroPay conversational assistant.

It helps explain:

- Fairness scores
- Underpayment estimates
- Ride profitability
- Earnings patterns
- Payment-review options
- General gig-worker questions

Recent ride-analysis data is supplied as context so responses can be personalized to the worker's activity.

### 2. Local OCR

EasyOCR attempts to prefill vehicle fields. Users can correct extraction errors before signing up.

### 3. Explainable Fairness Analysis

The fairness engine converts ride conditions into understandable metrics including expected fare, operating costs, profit, fairness percentage, and a final recommendation.

---

## Why We Chose This Approach

A purely LLM-based fairness system would be difficult to verify and could produce inconsistent financial estimates.

For this reason, VeroPay uses a **hybrid AI architecture**:

```text
Deterministic Fairness Engine
        +
OCR / Data Extraction
        +
Real Route & Weather Data
        +
Gemini AI Assistant
```

Numerical calculations remain transparent and reproducible, while Gemini handles natural-language explanation and interaction.

This makes the system both **explainable and intelligent**.

---

# 🏗️ System Architecture

```text
                    ┌───────────────────────┐
                    │      React Client     │
                    │       VeroPay UI      │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │     FastAPI Backend   │
                    └───────────┬───────────┘
                                │
             ┌──────────────────┼──────────────────┐
             │                  │                  │
             ▼                  ▼                  ▼
     ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
     │ Fairness     │   │ Gemini AI    │   │ OCR Engine   │
     │ Engine       │   │ Assistant    │   │ EasyOCR      │
     └──────────────┘   └──────────────┘   └──────────────┘
             │
             ▼
     ┌──────────────────────┐
     │ Route + Weather Data │
     │ ORS + Open-Meteo     │
     └──────────────────────┘
             │
             ▼
     ┌──────────────────────┐
     │    SQLite Database   │
     └──────────────────────┘
```

---

# 🛠️ Tech Stack

## Frontend

- React 19
- Vite
- Tailwind CSS
- React Router
- Axios
- Framer Motion
- Recharts
- Lucide React

## Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- SQLite using Python sqlite3

## AI / ML

- Google Gemini API
- EasyOCR
- PyTorch
- OpenCV
- Image processing utilities

## Database / Storage

- SQLite

## External APIs

- Google Gemini
- OpenRouteService
- Open-Meteo

---

# 📁 Project Structure

```text
veropay-ai/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── dashboard.py
│   │   │   ├── jobs.py
│   │   │   ├── ocr.py
│   │   │   ├── rides.py
│   │   │   └── route_info.py
│   │   │
│   │   ├── services/
│   │   │   ├── ai_service.py
│   │   │   ├── auth_service.py
│   │   │   ├── dashboard_service.py
│   │   │   ├── fairness_engine.py
│   │   │   ├── gemini_service.py
│   │   │   ├── job_service.py
│   │   │   ├── location_service.py
│   │   │   ├── ocr_service.py
│   │   │   ├── user_service.py
│   │   │   └── vehicle_service.py
│   │   │
│   │   ├── database.py
│   │   ├── init_db.py
│   │   ├── main.py
│   │   └── schemas.py
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── client/
│   ├── src/
│   │   ├── api/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── context/
│   │   └── pages/
│   │       ├── Home.jsx
│   │       ├── Dashboard.jsx
│   │       ├── AddRide.jsx
│   │       ├── RideAnalysis.jsx
│   │       ├── RideHistory.jsx
│   │       ├── Chat.jsx
│   │       ├── Login.jsx
│   │       ├── Signup.jsx
│   │       └── Profile.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

# ✅ Features Implemented

## Core Requirements

- [x] Manual ride/job information entry
- [x] OCR-based ride screenshot extraction
- [x] Fair-pay estimation
- [x] Underpayment / fairness detection
- [x] AI-powered worker assistant
- [x] Earnings dashboard
- [x] Multi-platform support
- [x] Ride history and earnings tracking
- [x] Explainable fairness analysis

## Additional Features

- [x] Real road-distance calculation
- [x] Automatic journey-duration estimation
- [x] Live weather integration
- [x] Traffic-aware fairness calculation
- [x] Weather-aware fairness calculation
- [x] Vehicle-specific mileage calculations
- [x] Vehicle RC OCR
- [x] Local vehicle OCR with manual review
- [x] Personalized AI assistant using ride context
- [x] Payment-review / complaint assistance
- [x] User authentication
- [x] Worker profile and vehicle information
- [x] Earnings visualization
- [x] Potential lost-earnings tracking

---

# Local setup and verification

Use **Python 3.12** for the backend. The checked-in NumPy and SciPy pins require at least Python 3.12, and Phase 1A used Python 3.12.4 for the available backend checks. Use **Node 20.19 or newer in the 20.x line, or Node 22.12 or newer**. These are the checked-in Vite, React plugin and Oxlint engine requirements. The build was checked with Node 20.20.2.

Prepare a repository-local Python virtual environment and install `backend/requirements.txt` from an approved wheel source. To run the tests, use `backend/requirements-test.txt`. In `client/`, use `npm ci` with the existing lockfile. For offline work, use already-installed workspace dependencies or a workspace-local wheel/package cache.

## Backend configuration

Export deployment settings to the server process. [backend/.env.example](backend/.env.example) lists the settings and placeholder values. The application uses process settings and performs no dotenv discovery.

| Setting | Purpose |
| --- | --- |
| `VEROPAY_JWT_SECRET` | Required. Use deployment-specific, randomly generated signing material of at least 32 bytes. |
| `VEROPAY_DATABASE_PATH` | Required. Select a SQLite file explicitly. Use a new workspace-local file for synthetic development. Startup initializes or upgrades the selected file. |
| `VEROPAY_JWT_EXPIRE_MINUTES` | Access-token lifetime. Defaults to 60 minutes. |
| `VEROPAY_CORS_ORIGINS` | Comma-separated trusted browser origins. Default is the local Vite origin. |
| `VEROPAY_OCR_MODEL_DIR` | Optional path to pre-provisioned local EasyOCR models. Automatic downloads are disabled. |
| `ORS_API_KEY`, `VEROPAY_WEATHER_ENABLED` | Optional routing and weather. Weather is off by default and requires route lookup. |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | Optional private chat settings. Avoid attaching any live provider credentials to automated tests. |
| `VEROPAY_PROVIDER_TIMEOUT_SECONDS`, `VEROPAY_UPLOAD_BYTES`, `VEROPAY_IMAGE_DIMENSION`, `VEROPAY_IMAGE_PIXELS` | Provider and image-processing bounds, with defaults in the template. |

After setting the required variables, start the API from `backend/`.

```sh
python -m uvicorn app.main:create_app --factory --port 8000
```

For existing installations, follow the migration notes before starting against an existing database. New installations can use a separate file. [Phase 1A migration notes](docs/PHASE_1A_REPORT.md#schema-and-existing-installations)

## Frontend

From `client/`, use `npm run dev`. Relative API paths use the Vite proxy in development. For a production build, route `/api`, `/ocr` and `/jobs` to the API and serve the SPA entry point for frontend routes. A deployment may instead set a trusted `VITE_API_BASE_URL` at build time and add its frontend origin to the backend CORS allowlist. Serve the deployed site and API over HTTPS.

## Tests

From `backend/`, run `python -B -m unittest discover -s tests -v`. Tests use temporary SQLite files inside `backend/tests/`, synthetic accounts and mocked providers. From `client/`, run `npm run lint` and `npm run build`. [Phase 1A test results](docs/TEST_RESULTS.md)

---

# 🔄 Typical User Flow

```text
Create Account
      ↓
Add Vehicle / Scan RC
      ↓
Enter Ride Details
      ↓
Enter Route Details or Request Optional Lookup
      ↓
Confirm Distance, Duration and Weather
      ↓
VeroPay Fairness Engine
      ↓
Fairness Score + Expected Fare
      ↓
Accept / Good Ride / Think / Reject
      ↓
Review the Saved Ride Analysis
      ↓
Ask VeroPay AI for Guidance When Configured
```

---

# 📸 Screenshots

Add screenshots of the working application here before final submission.

### Home Page

![VeroPay Home](screenshots/home.png)

### Dashboard

![VeroPay Dashboard](screenshots/dashboard.png)

### Ride Analysis

![Ride Analysis](screenshots/ride-analysis.png)

### VeroPay AI

![VeroPay AI](screenshots/chat.png)

> Create a `screenshots/` folder in the repository and place the corresponding images there.

---

# 🔒 Security & Privacy

The API requires configured signing material and scopes ride and chat access to the current account. Signup can use optional local RC OCR or manual entry. See the endpoint, upload, session and provider rules in the [API access matrix](docs/API_ACCESS_MATRIX.md) and [privacy notes](PRIVACY.md).

---

# ⚠️ Disclaimer

VeroPay's Fairness Score and expected fare are **estimates** generated from operating costs and contextual factors.

They are intended to help gig workers make better-informed decisions and do not constitute proof that a platform has acted illegally or violated employment law.

AI-generated responses should similarly be treated as informational guidance rather than professional legal, financial, or tax advice.

---

# 🌍 Impact

Gig workers often know **how much they were paid**, but not necessarily **how much their work actually cost them**.

VeroPay changes the question from:

> **"How much did I earn?"**

to:

> **"Was this ride actually worth it?"**

By combining transparent cost calculations, AI assistance, OCR, route intelligence, weather data, and earnings analytics, VeroPay gives gig workers a clearer picture of the economic reality behind every ride.

---

# 🔮 Future Scope

Future versions of VeroPay could include:

- Voice-first interaction
- Regional language support
- Automated emergency alerts
- Route safety scoring
- Fatigue and burnout detection
- Savings goals
- Community-sourced fairness benchmarks
- Platform-specific earning analytics
- Automated weekly AI earning reports
- Larger crowdsourced fair-pay datasets

---

# 📜 Open-Source & AI Disclosure

This project was developed during **SYNAPTRIX 2026**.

The project uses publicly available open-source libraries and APIs including React, FastAPI, EasyOCR, Google Gemini, OpenRouteService, Open-Meteo, and related supporting packages.

AI coding assistants were used as development aids. The project's application architecture, feature integration, fairness logic, implementation decisions, and final prototype were assembled and developed by the team during the hackathon.

---

## 🏁 SYNAPTRIX 2026

**Theme:** TROIKA  
**Domain:** GigShield — Gig Economy & Informal Sector Tech  
**Project:** VeroPay AI

> **Fair work deserves fair pay.**