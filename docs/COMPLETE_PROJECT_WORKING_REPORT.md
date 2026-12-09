# VeroPay AI 2.0 — complete project working report

**Intelligent Earnings Analysis and Fair Compensation Platform for Gig Workers**

This report describes what the checked-out source implements. “Source-confirmed” identifies behavior visible in code, “historically verified” identifies existing recorded results, and “configuration-dependent” identifies code that still requires packages, model files, provider credentials or connectivity. Worked examples use fictional values. No application code, migration, database query, training or test was executed to obtain this analysis.

## Contents

1. [Purpose and academic contribution](#1-purpose-and-academic-contribution)
2. [Architecture, stack and startup](#2-architecture-stack-and-startup)
3. [Authentication and ownership](#3-authentication-and-ownership)
4. [Database design](#4-database-design)
5. [Feature and frontend data flows](#5-feature-and-frontend-data-flows)
6. [API reference](#6-api-reference)
7. [Algorithms and worked examples](#7-algorithms-and-worked-examples)
8. [Synthetic machine learning and model evaluation](#8-synthetic-machine-learning-and-model-evaluation)
9. [OCR and external providers](#9-ocr-and-external-providers)
10. [Spatial interface](#10-spatial-interface)
11. [Privacy and security](#11-privacy-and-security)
12. [Demo, tests and discrepancies](#12-demo-tests-and-discrepancies)
13. [Source coverage appendix](#13-source-coverage-appendix)
14. [Viva preparation](#14-viva-preparation)

## 1. Purpose and academic contribution

VeroPay AI 2.0 is an India-oriented workspace for comparing trip offers with work costs, linking analyses to completed jobs, entering amounts received, and comparing earning and cost scenarios. The **offer** is what the worker enters. **Fair compensation** is a cost and time benchmark. **Expected payout** is an estimate after the assumed deduction. **Actual payout** is the worker-entered receipt and may be unknown. Only the last contributes to received earnings. The benchmark is not a legal finding or a platform payment guarantee. [Ride handler](../backend/app/routes/rides.py#L21) · [Job service](../backend/app/services/job_service.py#L120) · [Dashboard aggregation](../backend/app/services/dashboard_service.py)

The current application retains the deterministic Version 1 calculation. Historical Phase 0 and Phase 1A files show the transition from disconnected work records to authenticated owner-scoped endpoints. Later extensions link analysis and payout, add Version 2, statistical/ML comparisons, multi-criteria decision analysis, dynamic programming, the health index and the current spatial UI. [Audit snapshot](PROJECT_AUDIT.md) · [Security foundation](PHASE_1A_REPORT.md) · [Academic implementation](FINAL_IMPLEMENTATION_REPORT.md)

| Academic area | Actual contribution |
| --- | --- |
| Cost modelling and sensitivity | Two explicit fair-fare models and a simulation applying the same V2 formulas twice. |
| Decision analysis and optimization | Normalized weighted ride score and a bounded dynamic program optimal for its forecast slot values and constraints. |
| Local ML and statistics | Synthetic data generator, optional Isolation Forest and ordinary least squares, statistical fallbacks, independent-seed evaluation and paired charts. |
| Computer vision integration | Bounded local image processing, OCR inference and authored regex/spatial field extraction. |
| Data analytics and engineering | SQLite linkage, idempotent owned completion, nullable payouts, descriptive health index, filtered chart series and authenticated REST transport. |
| External integration | Optional ORS routing, Open-Meteo weather and Gemini conversation. These integrations do not supply the fairness, scoring, dashboard or optimization arithmetic. |

## 2. Architecture, stack and startup

### 2.1 Overall architecture

```mermaid
flowchart LR
    User["Gig worker"] --> SPA["React SPA"]
    SPA -->|Axios REST| API["FastAPI"]
    API --> DB[("Configured SQLite")]
    API --> Math["Local financial algorithms"]
    API --> ML["Synthetic models and baselines"]
    API --> OCR["Pillow and EasyOCR"]
    API --> Providers["Optional route, weather and chat adapters"]
```

### 2.2 Frontend communication

```mermaid
flowchart LR
    UI["Page or AuthContext"] --> Wrapper["Domain API wrapper"]
    Wrapper --> Transport["Axios interceptors"]
    Transport -->|Development relative URL| Vite["Vite proxy"]
    Vite -->|api, jobs and ocr prefixes| Server["Loopback backend port 8000"]
    Transport -->|Configured alternate base URL| Server
    Server --> State["JSON result or HTTP error"]
    State --> UI
```

### 2.3 Backend services

```mermaid
flowchart TD
    App["Factory, request boundary and CORS"] --> Router["Nine routers"]
    Router --> Auth["Auth and user services"]
    Router --> Work["Ride handlers and job service"]
    Router --> Analytics["Dashboard and earnings health"]
    Router --> Intel["Prediction, anomaly, lab and shift"]
    Router --> Adapter["OCR, route and chat adapters"]
    Work --> Fair["Fairness V1, V2 and ride decision"]
    Auth --> SQLite[("SQLite")]
    Work --> SQLite
    Analytics --> SQLite
    Intel --> Synthetic["Fixed-seed data"]
```

### 2.4 External providers

```mermaid
flowchart LR
    Route["Route lookup"] -->|Pickup and dropoff text| Geo["ORS geocoding"]
    Geo -->|Full coordinates| Directions["ORS car directions"]
    Geo -->|Rounded pickup only when enabled| Weather["Open-Meteo"]
    Chat["Chat with scoped V1 estimates"] -->|Messages and estimate fields| Gemini["Gemini"]
    File["Bounded uploaded image"] --> OCR["Pillow and EasyOCR on local CPU"]
```

### 2.5 Context and detailed application data flows

```mermaid
flowchart LR
    Worker["Worker"] <-->|Forms, images, results| Product["VeroPay"]
    Product <--> DB[("Owned records")]
    Synthetic["Fictional data"] -->|Training and holdout| Product
    Product <-->|Configured provider features| Service["ORS, Open-Meteo and Gemini"]
```

```mermaid
flowchart TD
    Inputs["Manual inputs or optional prefills"] --> Analysis["Compute V1 and V2"]
    Analysis --> R[("rides")]
    R --> Review["Ride result and MCDA"]
    R --> Completion["Owner-checked completion"]
    Completion --> J[("jobs")]
    Actual["Worker records payout"] --> J
    J --> Dashboard["History, Dashboard and anomaly review"]
    R --> Dashboard
    R --> Chat["Recent V1 chat context"]
    Fiction["Synthetic data"] --> Model["Prediction and evaluation"]
    Model --> DP["Optimal model-based shift plan"]
```

| Technology | Evidence and purpose |
| --- | --- |
| React and React DOM 19.2.8, Router 7.18.2 | `client/src/main.jsx` mounts in StrictMode; `App.jsx` declares browser routes, access guard, suspense and lazy Dashboard/Lab. |
| Vite 8.2.0, React plugin, Tailwind 4.3.3 | `client/vite.config.js` drives dev proxy, JSX/CSS tooling and build. `src/index.css` imports Tailwind and defines most visual design. |
| Axios 1.19.0 | `client/src/api/client.js` controls base URL, bearer injection, 401 handling and error formatting. |
| Recharts 3.10.1, Lucide 1.28.0 | Dashboard and Lab charts, navigation and action icons. |
| FastAPI 0.141.1, Starlette 1.3.1, Uvicorn 0.52.0, Pydantic 2.13.4 | Factory, ASGI serving, request limits/lifespan, type validation, response models and multipart via python-multipart. |
| SQLite via Python `sqlite3` | `backend/app/database.py` creates explicit-path connections; `init_db.py` applies schema and seeds vehicles. No active ORM. |
| PyJWT 2.12.1 and bcrypt 5.0.0 | `backend/app/services/auth_service.py` validates signed bearers and stores salted hashes. |
| Pillow 12.3.0 and optional EasyOCR 1.7.2 at runtime | `routes/ocr.py` decodes and normalizes, `ocr_service.py` loads pre-provisioned CPU OCR. Torch, torchvision and image dependencies are declared support libraries. |
| Optional scikit-learn 1.8.0 | `earnings_models.py` uses Isolation Forest/LinearRegression when importable; standard-library statistical fallbacks otherwise. |
| requests 2.34.2, google-generativeai 0.8.6 | `location_service.py` and `gemini_service.py` are the configured provider adapters. |
| unittest, httpx 0.28.1 and Oxlint 1.76.0 locked | TestClient Python tests and static frontend checks. |
| python-dotenv 1.2.2 | The normal backend factory loads the explicitly resolved `backend/.env` path before evaluating settings. |
| Declared or inactive | Framer Motion occurs in unused `StatCard.jsx`. SQLAlchemy and the OpenAI SDK are inactive. The lockfile and manifests describe dependencies, not installed package verification. |

**Startup.** `npm run dev` serves `client/index.html`, transforms modules and proxies `/api`, `/jobs` and `/ocr` to `127.0.0.1:8000`. The frontend port is Vite-default, documented as 5173. `main.jsx` mounts the app; `AuthProvider` restores session. Axios uses `VITE_API_BASE_URL` or relative `/`. A separately hosted production bundle needs SPA fallback plus a working API proxy/origin; Vite's development proxy does not configure production. The normal Uvicorn entry uses `app.main:create_app --factory` on loopback port 8000 as documented. The server does not open SQLite on module import. Lifespan calls `init_db` after factory settings validation. A startup SQLite failure gets a generic error. Model and OCR initialization is lazy. [Vite](../client/vite.config.js) · [Router](../client/src/App.jsx) · [Factory](../backend/app/main.py) · [Setup](../README.md#local-setup-and-verification)

| Settings group | Defaults and checks from `Settings.from_env/validate` |
| --- | --- |
| `VEROPAY_DATABASE_PATH`, `VEROPAY_JWT_SECRET` | Required. Signing material ≥32 UTF-8 bytes, ≥12 distinct characters, no surrounding whitespace or recognized placeholder patterns. No application DB fallback. |
| `VEROPAY_JWT_EXPIRE_MINUTES`, `VEROPAY_CORS_ORIGINS` | 60 minutes (5–1440). Default origin localhost 5173, comma-separated explicit origins, wildcard disallowed. Allows GET/POST/PATCH/DELETE and Authorization/Content-Type. |
| `VEROPAY_UPLOAD_BYTES`, `VEROPAY_IMAGE_DIMENSION`, `VEROPAY_IMAGE_PIXELS` | 5 MiB, 4096/side and 12 million pixels by default. Environment bounds 1 KiB–16 MiB, 64–8192 and 4096–24 million. |
| `VEROPAY_PROVIDER_TIMEOUT_SECONDS`, `VEROPAY_OCR_MODEL_DIR` | Default 8 seconds per provider call, range 1–15. Optional pre-provisioned OCR directory. |
| `ORS_API_KEY`, `VEROPAY_WEATHER_ENABLED`, `GEMINI_API_KEY`, `GEMINI_MODEL` | Optional configured features. Weather defaults false. Gemini model default `gemini-2.0-flash` is declared, availability unverified. |

The settings template documents configuration names. On normal startup the factory loads `backend/.env` from a path relative to the source before evaluating process settings. Existing variables retain priority and no dotenv discovery is used. Explicit settings, including those supplied by the demo, skip that loading step. [Factory](../backend/app/main.py) · [Settings](../backend/app/config.py)

### 2.6 Startup sequence

```mermaid
sequenceDiagram
    participant U as Uvicorn
    participant B as Backend factory
    participant D as SQLite
    participant V as Vite
    participant R as React
    U->>B: Call create_app
    B->>B: Validate configuration
    B->>D: Lifespan init_db
    V-->>R: Serve index and bundles
    R->>R: Mount router and auth context
    opt Stored bearer exists
        R->>V: GET /api/auth/me
        V->>B: Proxy
        B->>D: Resolve account
        B-->>R: Profile through proxy
    end
```

## 3. Authentication and ownership

**Registration.** `Signup.jsx` controls identity/password/confirmation, optional vehicle fields and busy/notice state. An optional RC scan first obtains a five-minute onboarding bearer via `startOnboarding` and submits `file` through `extractVehicleOcr`. Only non-null OCR fields prefill the editable form. Final `FormData` contains `name,email,phone,password` plus optional `vehicle_make,vehicle_model,vehicle_year,fuel_type,mileage`. Confirmation and document are not sent. `RegisterRequest` forbids extras, trims name/email, lowercases email, validates a simple email pattern, strips phone punctuation and permits 7–15 digits with optional leading plus. Registration requires 8–72 password characters, max 72 UTF-8 bytes, no NUL, year 1900–2100 and positive mileage ≤500 when present. `routes/auth.register` applies an IP quota; `password_hash` uses bcrypt with a generated salt, and `create_user` inserts/commits a parameterized row. 409 signals an integrity conflict. [Signup](../client/src/pages/Signup.jsx) · [Models](../backend/app/models/user.py) · [Auth route](../backend/app/routes/auth.py) · [User service](../backend/app/services/user_service.py)

```mermaid
sequenceDiagram
    participant F as Signup
    participant A as Auth
    participant O as Local OCR
    participant D as SQLite
    opt Optional RC
        F->>A: Request onboarding bearer
        F->>O: Multipart image with onboarding bearer
        O-->>F: Editable vehicle fields
    end
    F->>A: Register form
    A->>A: Validate and bcrypt hash
    A->>D: Insert account
    A-->>F: 201 user and access bearer
```

**Login.** `LoginRequest` accepts 6–72 password characters under the same byte/NUL rules. Public Axios JSON call sends `email,password`. `auth.login` applies quota, gets the normalized email row, compares bcrypt and issues a bearer or returns generic 401 with `WWW-Authenticate: Bearer`. `AuthResponse` includes `access_token,token_type,user,extracted_vehicle`, with `extracted_vehicle` left null by both handlers. Hash is never in `UserResponse`. [Login](../client/src/pages/Login.jsx) · [Auth service](../backend/app/services/auth_service.py)

```mermaid
sequenceDiagram
    participant L as Login/AuthContext
    participant A as Auth router
    participant D as SQLite
    L->>A: Submit login JSON
    A->>D: Look up normalized email
    A->>A: Check bcrypt hash
    alt Valid
        A-->>L: Access bearer and user
        L->>L: Store and navigate to Dashboard
    else Invalid
        A-->>L: 401 shown inline
    end
```

**JWT and browser session.** `_sign` uses HS256; signed claims ensure integrity and are not encrypted. Required `sub,iss,aud,iat,exp`; issuer `veropay`; UTC times; access audience `access` and string ID subject. Onboarding uses `onboarding` audience and fixed `vehicle-prefill` subject, limited to the RC route. `_bearer` requires exactly two whitespace-separated parts with case-insensitive scheme. `_decode` pins HS256 and verifies signature, strict audience, issuer, claims and expiry. `get_current_user` additionally checks ASCII decimal format, positive SQLite integer range and account existence. `AuthProvider` stores the access bearer under `localStorage["token"]` and keeps profile in React state. On mount it calls `me` if present. Protected routes wait then gate access. Axios skips public auth calls and explicit onboarding bearer requests when adding the access token. A protected 401 clears only the currently stored token that the failed request used and redirects to `/login?session=expired`. [JWT](../backend/app/services/auth_service.py) · [Context](../client/src/context/AuthContext.jsx) · [Client](../client/src/api/client.js)

```mermaid
sequenceDiagram
    participant P as Protected page
    participant X as Axios
    participant R as Backend handler
    participant D as SQLite
    P->>X: Request record
    X->>R: Attach bearer
    R->>R: Verify signature and claims
    R->>D: Resolve subject user
    R->>D: SELECT by record and owner
    D-->>R: Owned record or no match
    R-->>P: Data or 404 through Axios
```

**Authorization.** Owner IDs come from the verified subject, never posted fields. Job reads and writes, rides, decision, Dashboard joins and Chat use SQL ownership predicates; NULL legacy owner never matches. Prediction/Lab/simulation/shift require access but do not read private financial rows. Profile update always uses caller ID. Missing and foreign record IDs produce the same 404 where treated as detail. Logout is client-only. No refresh/revocation mechanism, session table or per-device invalidation; replay remains possible until expiry/secret change. [Rides](../backend/app/routes/rides.py) · [Jobs](../backend/app/services/job_service.py) · [Dashboard](../backend/app/services/dashboard_service.py) · [Chat](../backend/app/routes/chat.py)

```mermaid
sequenceDiagram
    participant N as Navbar
    participant A as AuthContext
    participant S as Local storage
    N->>A: Sign out
    A->>S: Remove token
    A->>A: Set user null
    N->>N: Navigate to login
    Note over A,S: No backend session revocation
```

## 4. Database design

Schema below follows `_init_schema`, not an inspected database. All five tables use `id INTEGER PRIMARY KEY AUTOINCREMENT`. **NN** = not null, other columns nullable unless constrained. All listed `created_at TIMESTAMP` default to `CURRENT_TIMESTAMP`. [Schema](../backend/app/init_db.py) · [Connections](../backend/app/database.py)

| Table | All non-ID columns | Constraints and role |
| --- | --- | --- |
| `users` | `name TEXT NN, email TEXT, phone TEXT, password_hash TEXT, vehicle_make TEXT, vehicle_model TEXT, vehicle_year INTEGER, fuel_type TEXT, mileage REAL, created_at TIMESTAMP, is_demo INTEGER NN` | Fresh email UNIQUE, partial non-null email/phone indexes, demo defaults 0. Holds editable vehicle profile. |
| `vehicles` | `brand TEXT NN, model TEXT NN, fuel_type TEXT NN, average_mileage REAL NN, maintenance_cost_per_km REAL NN` | Six petrol rows seeded if empty; independent catalog. |
| `rides` | `platform TEXT NN, user_id INTEGER, city TEXT, offered_fare REAL NN, distance_km REAL NN, duration_minutes INTEGER NN, traffic_level TEXT, weather TEXT, fuel_cost REAL, maintenance_cost REAL, time_cost REAL, expected_fare REAL, net_profit REAL, fairness_score REAL, recommendation TEXT, ai_explanation TEXT, created_at TIMESTAMP, v2_snapshot TEXT` | Owner FK, index `(user_id,created_at,id)`; V1 scalars and V2 input/output JSON; no FK to selected vehicle. |
| `jobs` | `user_id INTEGER, platform TEXT NN, fare REAL NN, distance REAL NN, duration INTEGER NN, expected_fare REAL, difference REAL, is_flagged INTEGER, shift TEXT, ride_date TEXT, created_at TIMESTAMP, analysis_id INTEGER, fairness_score REAL, operating_cost REAL, expected_payout REAL, actual_payout REAL` | Owner FK, nullable analysis FK with unique index, flag defaults 0. Actual payout is a single editable column. |
| `chat_messages` | `user_id INTEGER, role TEXT NN, message TEXT NN, created_at TIMESTAMP` | Owner FK. Current chat writes no rows. |

```mermaid
erDiagram
    USERS o|--o{ RIDES : owns
    USERS o|--o{ JOBS : owns
    USERS o|--o{ CHAT_MESSAGES : optional_owner
    RIDES o|--o| JOBS : optional_completion
    USERS {
        integer id PK
        text email UK
    }
    RIDES {
        integer id PK
        integer user_id FK
        text v2_snapshot
    }
    JOBS {
        integer id PK
        integer user_id FK
        integer analysis_id FK
        real actual_payout
    }
    CHAT_MESSAGES {
        integer id PK
        integer user_id FK
    }
    VEHICLES {
        integer id PK
        real average_mileage
    }
```

`get_db` uses named SQLite rows and enables FK checks per connection. Startup runs `BEGIN IMMEDIATE`, creates tables if absent, adds detected missing columns with `PRAGMA table_info` and creates indexes/seeds. No migration ledger, downgrade or owner backfill. Duplicate legacy email/phone values can cause partial uniqueness creation to be skipped. NULL links permit old/manual jobs. `complete_analysis` queries the owned ride, inserts with `ON CONFLICT(analysis_id) DO NOTHING` and rereads the same job, so retries cannot replace the first actual payout. `update_payout` stores a two-decimal value or NULL and returns the updated row. `delete_job` removes only the owned job, leaves the analysis and allows later resave. No declared cascade or current account/ride delete endpoint. [DDL](../backend/app/init_db.py) · [Persistence](../backend/app/services/job_service.py)

Fictional records: account 7 has an `example.test` email and vehicle settings; fresh catalog entry 1 is Honda Activa 6G at 45 km/L and ₹1.20/km. Ride 12 (owner 7) contains Uber, 8 km, 25 minutes and ₹150 offer. Job 19 (owner 7) links to ride 12; it can hold ₹175 fair benchmark, ₹120 expected payout, ₹40 estimated operating cost and initially NULL actual. After receipt entry ₹115 actual, the job is short by ₹5 versus expectation and contributes ₹75 estimated net to Dashboard. These are separate from its fairness gap of ₹25.

## 5. Feature and frontend data flows

All HTTP paths below use Axios through `api/` wrappers. “Offline” means local browser+server (and pre-provisioned optional dependencies where applicable), no provider network call.

| Feature | Data, request and service | Render, persistence and fallback |
| --- | --- | --- |
| Signup, login and restore | Manual credentials to `register/login/me`, optional RC first, `AuthContext` receives response | Context/local storage, SQLite users; form-level errors and protected loading. Offline. |
| Profile | `Profile` initializes from context, `updateVehicle` PATCH five fields with blanks delivered as null | `user_service.update_vehicle` commits only caller columns; `refreshProfile` updates context and displays success/error. Offline. |
| RC recognition | `Signup.scan` → `extractVehicleOcr` → onboarding + multipart file | `vehicle_service.extract_vehicle_info`; merges non-null editable fields, no raw file persistence. Offline with provisioned OCR. |
| Screenshot OCR | `AddRide.scan` → `extractRideOcr` multipart | Local `extract_ride_values` fills non-null fare/distance/minutes, ready/error notices, manual fallback. |
| Route and weather | `AddRide.route` trims typed places → `lookupRoute` → `get_route_info` | Fills editable distance/minutes and weather where present. Missing weather makes select blank; manual path remains. ORS required for this optional action, weather additionally optional. |
| Analyze V1/V2 | `AddRide.submit` sends offer, catalog ID, conditions and nested operating assumptions | `analyze_ride` reads catalog, computes both versions, commits owned ride and navigates using returned ID. Data view reloads via `getRideAnalysis` and aborts stale requests. |
| Ride Decision | `RideDecision` submits defaults or edited weights with ID through `evaluateRideDecision` | `score_ride` receives owned V2 snapshot → score, result band, effective weights and points. No write. Older snapshots missing V2 show insufficient data. |
| Complete job | `RideAnalysis.complete` sends date and optional payout through `saveCompletedJob` | Owned snapshot transfer with unique linkage. Success shows History and clipboard review draft button. The draft is local, never sent automatically. |
| History / Payout | `getJobs`, `updatePayout`, `deleteJob`; platform and score filtering are client-side | Dialogs and notices; patch replaces state row; delete removes it after 204. Blank payout stays unknown. Difference is actual minus expected. |
| Dashboard / Health | `getDashboardData` on dates/platform; `get_dashboard` queries owner jobs and recent analyses | Recharts uses returned day/week/platform/bin series. Health subcomponent shows computed scores and coverage. Period switch uses cached response. Missing values display an em dash or explanation. |
| Anomaly review | `Anomalies` calls `getAnomalies`; completed owner rows supply expected/actual and duration | List defaults to flagged only, sorted descending by anomaly score. Observable reason and method shown; no writes. |
| Earnings prediction | `Prediction` form → `predictEarnings` → `get_models().predictions` | Method, net and training-range status with holdout metrics. Inputs reset output on change; no persistence. |
| What-if | `Simulator` two controlled scenarios through `compareScenarios` | Backend executes V2 twice, displays side-by-side estimates and deltas. No save. |
| Shift planning | `ShiftPlanner` form through `planShift`, local model estimator followed by DP | Displays schedule, breaks, net, baseline and improvement. Empty/no-positive plan and invalid constraints handled; no job created. |
| Algorithm Lab | `getAlgorithmLab` calls process-cached `get_evaluation_lab` | Paired synthetic data and measures. Charts omit trained-model series when unavailable. Private records are never a training input. |
| AI Assistant | `Chat` sends last 11 messages including draft through `sendChat`; clips each to 4,000 code points | Scoped V1 context plus optional Gemini. Success updates in-memory messages, failure leaves draft. Clear/reload loses conversation. No chat table writes or web grounding. |

Sources: [Pages](../client/src/pages/) · [Work wrappers](../client/src/api/work.js) · [Analysis wrappers](../client/src/api/analysis.js) · [OCR wrappers](../client/src/api/ocr.js) · [Intelligence router](../backend/app/routes/intelligence.py) · [Dashboard](../backend/app/services/dashboard_service.py) · [Job service](../backend/app/services/job_service.py).

### 5.1 Main financial sequence

```mermaid
sequenceDiagram
    participant A as Add Ride
    participant R as Rides router
    participant F as Fairness engines
    participant D as SQLite
    A->>R: POST trip and settings with bearer
    R->>D: Read catalog and resolve owner
    R->>F: Compute V1 and V2
    R->>D: Insert scalar V1 and JSON V2
    R-->>A: 201 ride ID
    A->>R: GET owned ride detail after navigation
    R-->>A: Result and optional job ID
```

```mermaid
sequenceDiagram
    participant R as Ride result
    participant J as Jobs service
    participant D as SQLite
    participant H as History
    R->>J: Complete with date and optional actual
    J->>D: Begin immediate and check owned ride
    J->>D: Insert linked job on conflict do nothing
    J-->>R: Job response
    H->>J: GET owned jobs
    J-->>H: Job list
    H->>J: PATCH actual payout
    J->>D: UPDATE job ID and owner
    J-->>H: Updated job
```

```mermaid
sequenceDiagram
    participant D as Dashboard
    participant A as Dashboard API
    participant S as SQLite
    participant H as Health calculation
    D->>A: GET bearer plus date/platform filters
    A->>S: Scoped jobs, recent analyses and platform choices
    A->>H: Filtered rows and owned snapshots
    A-->>D: Totals, coverage, series and health result
    D->>D: Update state and chart display
```

The catalog choice in Add Ride supplies V1 assumptions unless an API caller overrides mileage or maintenance. If the API receives no V2 `operating`, it constructs V2 from selected V1 inputs plus defaults. Profiles initialize V2 units through `fromProfile` and `OperatingFields`. Preset price/efficiency pairs are Petrol 105/40 per L, Diesel 92/19 per L, CNG 82/25 per kg, EV 9/8 per kWh; default maintenance ₹1.20/km, target ₹180/h. OCR's Electric label can map to EV. Changing assumptions in one form does not automatically alter saved profiles. Saved jobs prefer V2 score, cost, benchmark and payout, with V1 fallback for old rows. Completion requires a nonfuture date and optional payout 0–100,000, independent of recommendation. Dates for recent analyses are creation dates whereas job charts use work date. [Rides](../backend/app/routes/rides.py) · [Job models](../backend/app/models/job.py) · [Operating defaults](../client/src/lib/operating.js)

## 6. API reference

**26 explicitly defined application endpoints**, including root. FastAPI also configures four default documentation routes, `/openapi.json`, `/docs`, `/docs/oauth2-redirect` and `/redoc`; CORS OPTIONS is middleware behavior. **A** = access bearer; **O** = separate onboarding bearer; **P** = public. Unless noted, success is 200. Structured validation failures use sanitized 422 `{detail:[{loc,msg}]}`; raised HTTP errors usually use `{detail:string}`. A protected call can return 401 before business processing. 413 can arise at the request boundary.

| # | Endpoint | Access and request | Handler, response, side effects and caller |
| --- | --- | --- | --- |
| 1 | GET `/` | P | `main.create_app.root` returns status message; no DB or SPA caller. |
| 2 | POST `/api/auth/onboarding` | P, no body, 10 per 600 s/IP | `auth.start_onboarding` returns signed bearer and `expires_in`, no write; RC uploader. |
| 3 | POST `/api/auth/register` | P, form `RegisterRequest`, 6/600 s/IP | `auth.register` → create_user; 201 `AuthResponse`, 409 conflicts; Signup. |
| 4 | POST `/api/auth/login` | P, JSON `email,password`, 12/300 s/IP | `auth.login` verifies account and bcrypt; `AuthResponse` or 401; Login. |
| 5 | GET `/api/auth/me` | A | `auth.me` returns caller `UserResponse`; AuthContext. |
| 6 | PATCH `/api/auth/vehicle` | A, `UpdateVehicle` optional nullable fields | `user_service.update_vehicle` replaces five profile fields; omitted fields default null. Returns profile; Profile. |
| 7 | POST `/api/rides/analyze` | A, `RideAnalyzeRequest` | `analyze_ride` → 201 `RideAnalysisResponse` after catalog read and owned insert; 404 unknown vehicle; Add Ride. |
| 8 | GET `/api/rides` | A | `get_rides` returns owned `RideAnalysisResponse[]`, latest first, joined to own saved job; no active page caller. |
| 9 | GET `/api/rides/{ride_id}` | A, integer ID | `get_ride` returns owned result, 404 missing/foreign; Ride Analysis. |
| 10 | POST `/api/rides/{ride_id}/decision` | A, ID and `DecisionWeights` | `rides.ride_decision` reads owned ride then returns `score,assessment,explanation,criteria`; missing/foreign 404; Ride Decision. |
| 11 | GET `/jobs` | A | `list_jobs` → `get_all_jobs`, owned `JobResponse[]` by creation descending; History. |
| 12 | GET `/jobs/{job_id}` | A, integer ID | `get_job` → scoped `JobResponse` or 404; no active page caller. |
| 13 | POST `/jobs` | A, `JobCreate` | `create_job` computes V1 and writes manual owned job, 201; active API wrapper exists but no page uses it. |
| 14 | DELETE `/jobs/{job_id}` | A, integer ID | `delete_job` deletes matching owned job, 204 or 404; History. |
| 15 | POST `/jobs/from-analysis/{analysis_id}` | A, integer ID and `{ride_date,actual_payout?}` | `complete_analysis` verifies owner and inserts once or returns previous job; foreign/missing 404; Ride Analysis. |
| 16 | PATCH `/jobs/{job_id}/payout` | A, integer ID, nullable `actual_payout` | `record_payout` → owned update and `JobResponse`, 404 missing/foreign; History. |
| 17 | GET `/api/dashboard` | A, optional ISO `start,end`, platform ≤100 chars | `dashboard` → `get_dashboard` scoped reads and aggregates; inverted date range 422; Dashboard. |
| 18 | POST `/api/fairness/simulate` | A, two `Scenario` objects `baseline,modified` | `simulate` returns both V2 objects; no financial write; Simulator. |
| 19 | GET `/api/intelligence/anomalies` | A | `anomalies` → `review_jobs` scoped job read with local scoring; `method,metrics,records`; Anomalies. |
| 20 | POST `/api/intelligence/prediction` | A, enums `platform,period`, finite `distance,minutes,costs` | `prediction` returns `method,metrics,predicted_net,outside_training_range`, no financial write; Prediction. |
| 21 | POST `/api/intelligence/shift` | A, `ShiftRequest` | `shift_plan` → `make_shift`, returns `method,recommended,baseline,improvement,cost_per_slot`; 422 invalid constraints; Shift Planner. |
| 22 | GET `/api/intelligence/lab` | A | `evaluation_lab` → cached model and baseline measures, sample counts and points; synthetic only; Lab. |
| 23 | POST `/ocr/ride` | A, multipart `file`; 8/60 s/account | `ocr_ride` → local `extract_ride_values` returns nullable fare/distance/duration; 413/415/422/503; Add Ride. |
| 24 | POST `/ocr/vehicle` | O, multipart `file`; 6/600 s/IP | `ocr_vehicle` → `extract_vehicle_info` returns nullable vehicle info; same image errors; Signup. |
| 25 | POST `/api/route-info` | A, `pickup,dropoff` length 3–200; 10/60 s/account | `route_info` → ORS and optional Open-Meteo; distance/minutes/weather or 503/502; Add Ride. |
| 26 | POST `/api/chat` | A, `messages` 1–12, user/assistant, 1–4,000 chars, final user; grounding rejected; 15/60 s/account | `chat` reads owner V1 estimates and calls configured Gemini; `{response}` or 422/502/503; Chat. |

Router anchors: [Auth](../backend/app/routes/auth.py) · [Rides](../backend/app/routes/rides.py) · [Jobs](../backend/app/routes/jobs.py) · [Dashboard](../backend/app/routes/dashboard.py) · [Simulation](../backend/app/routes/fairness.py) · [Intelligence](../backend/app/routes/intelligence.py) · [OCR](../backend/app/routes/ocr.py) · [Route](../backend/app/routes/route_info.py) · [Chat](../backend/app/routes/chat.py).

**Payload details.** Analyze requires catalog integer ID, platform 2–50 and city 2–100 characters, positive offer ≤100,000, distance ≤1,000 km, integer minutes ≤1,440, fuel price ≤1,000, traffic/weather checked against V1 lookup, optional mileage 0.01–500 and maintenance 0–1,000. It accepts nested V2 `operating` (see `7). Ride response combines ID, platform/city/conditions, original fare/distance/duration, V1 component costs, benchmark, net, fairness score, recommendation/explanation, creation date, nullable V2 and nullable job linkage. Manual `JobCreate` accepts platform 1–100 chars, positive fare ≤100,000, nonnegative distance/integer minutes, ISO ride date and nullable shift ≤50 chars. `JobResponse` adds ID, creation time, optional analysis ID, estimate, difference, flag, score, costs, expected/actual payouts and allows legacy null work date. User response includes identity, phone, vehicle fields, date, and demo indicator with no hash. Prediction permits distance 0.1–200, minutes 1–360 and costs 0–10,000; the narrower range check only marks extrapolation. [Schemas](../backend/app/schemas.py) · [User models](../backend/app/models/user.py) · [Job models](../backend/app/models/job.py)

Dashboard output includes `today_earnings,ride_count,gross_earnings,net_earnings,expenses,cost_count,net_count,completed_count,paid_count,scored_count,average_fairness,potential_lost_earnings,daily,weekly,platforms,fairness_distribution,platform_options,recent_analyses,earnings_health`. Series use `{label,amount}`. A health component carries `name,weight,score,sample,eligible,unit`. Anomaly record fields are `id,platform,minutes,expected,actual,score,flagged,reason`. Planner schedule fields are `slots` (start/end/net), `breaks` (start/end), `net,work_minutes`. Metrics are described in `8. [Dashboard output](../backend/app/services/dashboard_service.py) · [Model output](../backend/app/services/earnings_models.py) · [Plan output](../backend/app/services/shift_optimizer.py)

**Fictional contracts** (response snippets are abbreviated and omit bearer values).

```text
POST /jobs/from-analysis/12 {"ride_date":"2026-01-01","actual_payout":null}
200 {"id":19,"analysis_id":12,"fare":150,"expected_payout":120,"actual_payout":null}
PATCH /jobs/19/payout {"actual_payout":115}
200 {"id":19,"actual_payout":115}
GET /api/dashboard?platform=Uber
200 {"gross_earnings":115,"net_earnings":75,"paid_count":1}
POST /api/intelligence/prediction
{"platform":"Uber","period":"Morning","distance":8,"minutes":30,"costs":30}
200 shape {"method":"<active method>","metrics":{...},"predicted_net":<number>,"outside_training_range":false}
POST /api/chat {"messages":[{"role":"user","content":"Explain this estimate."}]}
503 if disabled {"detail":"AI chat is unavailable. Ride analysis and history are still available."}
```

No active frontend call lacked a matching route. Root, GET rides list and GET single-job have no active SPA caller. `api/jobs.createJob` and `api/dashboard.getDashboard` are unused wrappers; completed jobs and filtered dashboard use `api/work.js` instead. Jobs list/detail/create/delete catch SQLite errors with route-specific generic 500s; completion and payout do not use those explicit catches. Default framework docs are separate from the local frontend and may use default external documentation assets, which were not inspected at runtime. [Frontend wrappers](../client/src/api/) · [Factory](../backend/app/main.py)

## 7. Algorithms and worked examples

Notation: clamp(x) limits x to [0,100]. The examples are hand calculations with fictional inputs, not additional verified runs.

### 7.1 Fairness V1 — deterministic benchmark

V1 estimates a gross fare from distance, duration, fuel rate, efficiency, maintenance and fixed adjustment categories. Define `F = distance / mileage × fuel_price`, `M = distance × maintenance_rate`, `T = 180 × minutes/60` and `O = F+M+T`. Expected fare is `20 + O × (1+traffic+weather+platform)`. Traffic adds Low 0%, Medium 5%, High 10%, Very High 20%. Conditions add Sunny 0%, Rain 10%, Storm 20%, Extreme Heat 5%. Platform rates are Uber 5%, Rapido 3%, Swiggy/Zomato 2%, Blinkit 3%, Porter 5%, unknown 0. `fairness = clamp(100 × offer / expected)`. Estimated net profit is `offer−F−M`, excluding time adjustment. Classify using the unrounded score: >90 Accept; 80–90 Good Ride; 70–<80 Think Before Accepting; <70 Reject. Then round numerical outputs to two decimal places. The `ai_explanation` string is a formatting template. [`calculate_fairness`](../backend/app/services/fairness_engine.py)

```text
reject unknown traffic/weather
compute F, M, T and total O
compute expected with fixed adjustment lookups
cap ratio, choose recommendation, calculate net and round outputs
```

Fictional Uber ride: 8 km, 25 min, offer ₹150, efficiency 40, fuel ₹100/L, maintenance ₹1/km, Medium + Rain. F=20, M=8, T=75, O=103; expected=143.60; capped score=100; net=122; Accept. Positive catalog data and API bounds support a positive benchmark. Constant time and space per ride. Strength is reproducibility. Fixed assumptions and category weights are not calibrated market rates.

### 7.2 V2 — parameterized operating economics and what-if

V2 is “adaptive” through editable inputs, not learned weights. `OperatingInputs` permits Petrol/Diesel/CNG/EV, price 0–1,000, efficiency 0.01–500, maintenance 0–100, pickup km 0–300, pickup and waiting minutes each 0–600, tolls 0–10,000, deduction 0–75%, target 0–5,000. `Scenario` adds positive fare ≤100,000, distance ≤1,000 and duration 0.01–1,440. Non-finite numbers are rejected. [`OperatingInputs, Scenario, calculate_v2`](../backend/app/services/fairness_v2.py)

```text
D = paid distance + pickup km
H = (trip + pickup + wait minutes) / 60
energy = D / efficiency * energy price
maintenance = D * maintenance per km
operating = energy + maintenance + tolls
payout = offer * (1 - deduction fraction)
net = payout - operating; hourly = net / H
time budget = target hourly * H
fair = (operating + time budget) / (1 - deduction fraction)
gap = max(0, fair - offer)
ratio = 100 * offer / fair if fair rounds above zero, otherwise null
return time/distance/components, ratio and min(ratio, 100) if known, rounded
```

Same fictional ride with EV efficiency 5 km/kWh, ₹10/kWh, 2 pickup km, 5 wait minutes, maintenance ₹1/km, ₹10 toll, 20% deduction and ₹200/hour target. Total 10 km and 30 min. Energy ₹20, maintenance ₹10, cost ₹40, payout ₹120, net ₹80, hourly ₹160, benchmark ₹175, gap ₹25 and score 85.71. Simulate 15 instead of 5 waiting minutes: operating and net remain ₹40/₹80, hourly ₹120 and benchmark about ₹216.67. What-if runs both scenarios independently and renders deltas. Both computations are O(1) time/space. V2 does not apply V1 weather/traffic/platform percentage tables. It handles near-zero benchmark as unknown and caps deduction below 100%. It omits broader demand and long-term vehicle economics. [Simulation route](../backend/app/routes/fairness.py) · [Simulator UI](../client/src/pages/Simulator.jsx)

### 7.3 MCDA — ride decision score

The goal is a separate preference score from the saved V2 result. Defaults are profitability 40, fairness 25, pickup 20, operating 15. Each weight is finite 0–100 and an all-zero set is invalid.

| Criterion | Raw normalized signal |
| --- | --- |
| Profitability | clamp(100 × saved net-hourly / positive saved target), else unknown. |
| Fairness | clamp(saved V2 fair compensation ratio), else unknown. |
| Pickup | clamp(100 × paid trip km / total km), else unknown. |
| Operating efficiency | clamp(100 × ₹5/km / energy-and-maintenance cost per total km), 100 for known zero cost, unknown when insufficient. Does not include tolls. |

```text
derive scores and retain available positively weighted criteria
normalize weights by sum of retained weights
if economic share > 65% with any efficiency criterion:
    rescale profitability and fairness together to 65%
    rescale efficiency criteria together to 35%
require at least two dimensions among economy, pickup, operating cost
sum effective weight fraction * score
choose Favourable >=75, Borderline >=50, otherwise Unfavourable
explain highest and lowest active criterion or all equal
```

For the V2 example the four scores are 80, 85.71, 80 and 100. Points 32, 21.43, 16 and 15 give 84.4 displayed and Favourable. Known disabled criteria contribute 0; missing criteria have null contribution. Scores use stored rounded inputs, and result/weight/points round separately. The grouped cap reduces overlap rather than proving independence. General k-criteria complexity O(k log k) worst-case for explanation sorting, O(k) space; fixed four criteria constant. Transparent, but weights, thresholds and ₹5/km reference are design choices. [`score_ride`](../backend/app/services/ride_decision.py)

### 7.4 Shift optimization — dynamic programming

Given a window 06:00–22:00 same day on half-hour boundaries, a platform and vehicle assumptions, `make_shift` prices each 30-minute slot using the existing estimator. Cost is planned km × (energy price/efficiency + maintenance); km 1.5–20 and cost ≤₹125. Hours map to Morning (<12), Afternoon (<16), Evening (<20), Night thereafter. Maximum work is one to eight slots; minimum break one to four slots; continuous limit C=4 slots. Values are integer paise. Prediction assumes one modelled trip per slot and ignores repositioning and unmodelled demand. [`ShiftRequest, select_slots, make_shift`](../backend/app/services/shift_optimizer.py)

Let `best(i,r,c)` denote max net starting at index i, with r work slots remaining and c consecutive prior worked slots. Terminal is 0 when out of slots or no allowance. Idle uses `best(i+1,r,0)` when c=0 and `best(i+b,r,0)` when c>0 (b rest slots). Work is allowed if c<C and pays `v[i]+best(i+1,r−1,c+1)`. Prefer work ties only when the continuation total is positive. Memoize value and chosen move.

```text
price candidate slots and convert to paise
find best(0, maximum work slots, 0) with cached recurrence
follow each stored choice to reconstruct sorted indices
build equal-duration baseline: index i + floor(i/C) * rest
sum both schedules and materialize intervening break intervals
```

Example values [3,2,12,11,1,10], max 3 slots, break 1, continuous max 2: indexes 2,3,5 yield 33; earliest indexes 0,1,3 yield 16; improvement 17 in the same units. An all-nonpositive plan may have no work. DP O(nmC) time and memo space for n slots, m capacity; reconstruction O(n) and prediction separate. It is optimal under its local assumptions, not a prediction of best real-world timing or safety.

```mermaid
flowchart LR
    Form["Window, platform, rest and vehicle inputs"] --> Valid["Validate ranges"]
    Valid --> Predict["Existing net estimator per slot"]
    Predict --> Recurrence["Memoized choose work or rest"]
    Recurrence --> Plan["Reconstruct work intervals"]
    Plan --> Compare["Equal-duration baseline and gain"]
```

### 7.5 Dashboard financial aggregation and Earnings Health

`get_dashboard` opens a read transaction, selects jobs by owner, inclusive normalized dates and exact platform, and gets scoped recent analyses (up to six) separately by creation date. Python loops through rows once. Gross=sum known actual; net=sum(actual−operating) where both known or null when absent; expenses sum known operating costs even for unpaid jobs, with coverage counts. Shortfall sums positive fair benchmark minus offer, independent of payout. Fairness average ignores nulls; bins below 70, 70–<80, 80–<90, ≥90. Received amounts group by date, Monday week start and platform. Server-local `date.today()` determines today. Recent fairness uses saved V2 when available. Example ₹115 actual and ₹40 cost gives ₹115 gross/₹75 net; ₹150 offer vs ₹175 benchmark gives ₹25 estimated shortfall, separate from ₹5 actual payout gap. Loop O(n), space O(n+g) for fetched rows and groups, plus O(g log g) group sorting and SQLite query cost dependent on plan. [`get_dashboard`](../backend/app/services/dashboard_service.py)

```text
fetch scoped filtered rows and recent analyses
for each job: update known costs, fairness, shortfall and job count
if actual known: add received, dated and platform buckets; net if cost known
sort series, calculate coverage and health, return dashboard dictionary
```

`earnings_health` computes five components. Each needs at least three eligible samples and is clamped and rounded to one decimal before combination.

| Weight | Component and exact formula |
| ---: | --- |
| 25% | Reliability = 100 × fraction of recorded receipts >= 95% of their known positive expected payouts. |
| 25% | Hourly target = 100 × sum(actual−cost) / sum(saved target hourly × saved total minutes/60) over valid matched rows. |
| 20% | Fairness = mean of known, clipped job scores. |
| 15% | Operating efficiency = 100 × (1 − paired total operating cost / paired received total), denominator positive. |
| 15% | Consistency = 100 × (1 − population std. dev. of daily receipts / mean daily receipts), at least three complete dated days and positive mean. |

```text
collect eligible known values, and per-date payouts
omit dates containing an unknown payout from consistency
derive components only where coverage and denominators allow
coverage = sum original weights with valid scores
if at least three valid components: average using re-normalized weights
suggest recording missing payouts and/or reviewing weakest covered factor
```

Three days each with ₹100 received/expected, ₹20 cost, fairness 90, 30 minutes and ₹200/h target give components 100,80,90,80,100 and index 90. A fourth unpaid day lowers evidence coverage but is not a zero-income observation. Known ₹0 is included where denominators permit. O(n) time and O(n+d) space for n jobs/d dates, excluding DB. Descriptive and explainable, but comparisons can be affected by sample composition, thresholds and missing records. [`earnings_health`](../backend/app/services/earnings_health.py)

## 8. Synthetic machine learning and model evaluation

### 8.1 Data and preprocessing

`synthetic_records(count,seed)` uses `random.Random` and seven platforms (Uber, Rapido, Swiggy, Zomato, Blinkit, Porter, Other) with shifts (Morning/Afternoon/Evening/Night). Uniform selection of each category. Distance is U(1.5,20), rounded to two decimals; minutes `10+2.4d+U(0,22)` rounded to one. Costs `d×U(2.6,5.8)+choice(0,0,0,9)` rounded to two. Expected gross `28+8.5d+1.7min+platform_effect+period_effect` rounded to two. Platform offsets in listed order 14,4,9,11,6,19,0; period offsets 0,8,22,−5. Independent anomaly draw probability 0.085 adds −58%, −33%, +37% or +68% of expected, and all records receive Gaussian noise σ=0.065×expected. Received is floored at zero and rounded. The injected boolean is evaluation truth, never a prediction/training feature. Split is generated separately using 1,500 rows seed 2026 for training and 500 seed 2027 for holdout. Demo seed 41 is distinct. [`synthetic_records, get_models`](../backend/app/services/earnings_models.py)

### 8.2 Anomaly methods

Isolation Forest randomly partitions features; unusual cases tend to isolate sooner. The project feeds three features: `r=(actual−expected)/max(expected,1)`, `abs(r)` and `60×(actual−expected)/max(minutes,1)`. It fits 96 trees, contamination 0.085, random state 27 and one worker; other settings are library defaults. Inverts `decision_function` so positive means flagged. The statistical baseline sorts absolute residuals and takes the zero-based training index `int(0.915*N)`, then uses `abs(r)−threshold` and the same strict >0 decision. In owner review, an expected payout must be truthy and actual non-null; the reason is the rounded magnitude/direction of the observable payout discrepancy, not feature attribution from the forest. Flags are returned and not persisted.

```text
train forest on residual features without injected labels, if library imports
always sort residual magnitudes and retain baseline threshold
read eligible owner job ratios
score using negative decision_function or absolute residual minus threshold
label flagged when score > 0 and describe payout difference
```

Illustrative expected ₹120, actual ₹84, 30 min gives features −0.30, 0.30, −72. An illustrative threshold 0.20 gives baseline score 0.10 flagged. Actual forest output depends on fitted trees. Baseline training O(N log N), storage O(N) during fit; scoring O(1) per record, total O(n) for n jobs before UI sort. Forest fitting/inference complexity depends on library trees; roughly O(T ψ log ψ) fit for balanced trees and O(T log ψ) inference per record at subsample ψ, tree storage O(Tψ). Python feature assembly is linear in rows. These methods identify a discrepancy worth review; they cannot infer cause, prove fraud or verify an external transaction. [`anomaly_features, EarningsModels.anomaly_scores, baseline_anomalies, review_jobs`](../backend/app/services/earnings_models.py)

### 8.3 Regression and segment fallback

OLS fits `intercept + Σ coefficient×feature` by minimizing squared error. Features are planned distance, minutes, cost and dummy indicators for six non-reference platforms and three non-reference periods (Uber/Morning references). No explicit scaling, imputation, hyperparameter search or real-record training. Target is actual payout minus cost. `LinearRegression()` uses library defaults. Baseline estimates mean gross rate per minute separately by platform×period, then `rate×minutes−cost`. Prediction marks outside its heuristic range unless distance 1.5–20, minutes 14–81 and cost ≤125. It returns the estimate even outside range and can be negative. `make_shift` reuses this predictor. [`prediction_features, predictions, baseline_predictions`](../backend/app/services/earnings_models.py) · [Prediction API](../backend/app/routes/intelligence.py#L30)

```text
encode numbers and categorical indicators
fit LinearRegression to net payout on training split when available
always calculate group mean actual/minutes in training split
predict planned row using active regression or group_rate * minutes - cost
return net, active method and synthetic metrics, with range advisory
```

A fictional segment rate ₹4.20/min applied to 30 min and ₹30 estimated costs gives ₹96 net. An illustrative learned equation `20+6d+2m−c` with d=8,m=30,c=30 gives ₹98 before category terms; these are example coefficients, not measured model parameters. Dense least squares commonly costs roughly O(Np²) when N≥p, feature storage O(Np), inference O(p) per row. Group baseline implementation scans N rows for each of 28 fixed groups, O(N) at fixed category counts; stores group rates; O(1) per prediction. Segment averages cannot capture extra distance value at a fixed duration. Linear regression extrapolates a simplified relationship and is not validated in real work.

### 8.4 Lab, caching and metrics

`get_models` and `get_evaluation_lab` use one-entry `lru_cache` per process. The constructor attempts both sklearn imports, catches ImportError, always builds baselines and measures the active method on the held-out synthetic set. Lab explicitly evaluates baseline on those same rows, includes paired point values `actual,baseline,model`, and leaves model metrics/points null if unavailable. No cache writes to disk. It does not fall back for arbitrary fit failures. Each training/holdout pass, baseline computation and visualization is distinct from private job scoring.

```mermaid
flowchart TD
    Train["Seed 2026: 1500 fictional training rows"] --> Features["Encode residual and planning features"]
    Features --> Models["Optional Isolation Forest and OLS"]
    Features --> Baseline["Quantile threshold and segment averages"]
    Test["Seed 2027: 500 independent fictional rows"] --> Evaluate["Score identical holdout for each method"]
    Models --> Evaluate
    Baseline --> Evaluate
    Evaluate --> Cache["Cache confusion, metrics and paired scatter data"]
    Cache --> Lab["Algorithm Lab"]
```

| Measure | Implemented formula or meaning |
| --- | --- |
| TP / FP / FN / TN | Flagged injected / flagged normal / missed injected / correctly normal. Score >0 means positive. |
| Precision | TP/max(1, predicted positives). |
| Recall | TP/max(1, injected positives). |
| F1 | 2TP/max(1, predicted positives + injected positives). |
| MAE | Mean absolute net residual in rupees. |
| RMSE | Square root of mean squared net residual, penalizes large misses. |
| R² | 1 − squared error sum / squared deviations from holdout mean. No special zero-variance guard in `_measure`. |

Illustrative actual nets [100,120], predictions [90,130]: MAE=10, RMSE=10, R²=0. Metrics and point assembly O(h) time/space beyond predictions. Historical `TEST_RESULTS.md` reports 500 holdout records with 48 injected anomalies: threshold TP=41, FP=0, FN=7, TN=452, precision 1.0000, recall .8542, F1 .9213; segment MAE ₹27.64, RMSE ₹39.74, R² .5905. **No recorded sklearn model metrics.** The controlled generator shares structure across train/evaluation and does not reproduce changing gig demand, geography, account preferences or platform policies. [`_measure, get_evaluation_lab`](../backend/app/services/earnings_models.py) · [Recorded metrics](TEST_RESULTS.md)

## 9. OCR and external providers

### 9.1 OCR processing and field heuristics

`RequestBoundary` caps the aggregate OCR request body at `upload_bytes+64 KiB`, which includes multipart overhead. `_validated_image` reads at most `upload_bytes+1` from the upload, rejects PDF by advertised type, .pdf suffix or header, and validates actual PNG/JPEG/WebP decoding. Checks per-side and total pixels, rejects animated images and Pillow bomb failures. Default limits are 5 MiB, 4096 per side and 12M pixels. Converts to RGB, clears attached metadata and re-encodes as PNG in a byte buffer before inference, which does not redact the image's visible content. Invalid format 415, size 413, OCR recognition failure 422 and unavailable model 503. Framework multipart handling may transiently spool files; source does not intentionally persist raw uploads or transcripts. [OCR validation](../backend/app/routes/ocr.py) · [Boundary](../backend/app/main.py)

```mermaid
flowchart TD
    File["Signup RC or Add Ride screenshot"] --> API["Onboarding or access bearer and quota"]
    API --> Check["Bound bytes, format and pixels"]
    Check --> PNG["RGB re-encode without original metadata"]
    PNG --> Reader["Cached English CPU EasyOCR"]
    Reader --> Regex["Screenshot regex extraction"]
    Reader --> Spatial["RC bounding boxes and heuristics"]
    Regex --> Draft["Nullable editable form results"]
    Spatial --> Draft
```

`_open_reader` configures English, CPU, no automatic downloads, model and user-network directory set to the configured local path; one reader cached. Screenshot `readtext(detail=0,paragraph=True)` concatenates text, matches fare keywords/currency, trip distance and hour/minute patterns, uses the first matching regex and converts comma to decimal. Example text “Fare Rs. 150 Distance 8 km duration 25 min” gives 150, 8, 25 if recognized. Accepted mileage tokens such as `mi` are not converted; fare parsing does not deliver currency metadata. No detected value is null, not a fabricated number.

RC `readtext(detail=1,paragraph=False)` yields boxes, texts and confidence. `_enrich` computes bounds, center, width/height. `_is_qr_noise` drops zero-height, short square-like and punctuation fragments. Mean confidence must be ≥.45. `_find_label` and `_value_near_label` prefer a nearest right neighbor with vertical overlap ≥40%, then a nearby aligned value below. It excludes common other labels, applies fuel/make dictionary/fallback heuristics, and parses a year from suitable dates. It cleans letters/digits and spaces. Example boxed “Maker” beside “Honda”, “Fuel Type” next to “Petrol” and a known year can populate make/fuel/year; mileage remains null. Recognition may pick wrong text or year and requires review. No automatic QR decoding, PDF OCR, mileage inference or Gemini transfer. [Screenshot parser](../backend/app/services/ocr_service.py) · [RC parser](../backend/app/services/vehicle_service.py)

```text
cap and decode accepted image, strip metadata, re-encode
if ride screenshot: recognize text, first-match fare, distance and time
if RC: recognize positioned boxes, filter noise, compare mean confidence
       find label neighbors and fallback fields, return nullable values
```

Decode/re-encode uses O(P) raster space/time in pixel count P plus codec cost and compressed buffers. Screenshot parsing scans concatenated text for a fixed regex set (nominally linear passes, regex engine specifics apply). RC adds passes over n detections and candidate lists O(n) for a fixed field/pattern set, plus text lengths; O(n) auxiliary data. EasyOCR inference cost depends on supplied model/image and is outside project-core complexity.

### 9.2 ORS and Open-Meteo

`get_route_info` requires server ORS credential. `_geocode` calls ORS twice, one result per text, checks coordinate bounds. Directions POST sends origin/destination lon/lat coordinates using `driving-car/json`, checks positive finite summary, converts meters to rounded km and seconds to rounded minutes with minimum 1. Example 6,000 m and 1,200 s become 6 km and 20 min. Provider calls use per-call timeout and redirects disabled. Missing key →503; invalid upstream/status/network →502. Only result numbers and weather reach the browser. Pickup and destination are not stored by this handler. Directions profile is car even if cost assumptions are for scooter/EV. [Location adapter](../backend/app/services/location_service.py) · [Route errors](../backend/app/routes/route_info.py)

Weather, when enabled, sends only rounded (two decimals) pickup lat/lon to Open-Meteo with current code and temperature. Clear 0/1 maps to Sunny or Extreme Heat at ≥40°C if temperature viable; selected precipitation codes map Rain, thunderstorms map Storm; unmapped or failed returns null. App asks user to select weather when blank. Weather drives V1 surcharge only, and is not a V2 model feature. Number of upstream requests in one route lookup is 3 plus optional 1 weather call. Actual provider responses were not examined. [`_live_weather`](../backend/app/services/location_service.py#L45) · [V1](../backend/app/services/fairness_engine.py)

### 9.3 Gemini

`routes/chat.chat` applies account quota and rejects grounding and non-user final message. If no configured key, returns 503 before querying financial context. Otherwise selects five newest owned rows by creation and ID and builds known platform label or Other, offered amount, V1 expected fare and V1 fairness score. No user/ride IDs, city, contact data, actual/current job payments or documents in retrieved context. User-entered free-form text can still contain such data. `generate_chat_response` attaches context as JSON to a system instruction, maps earlier user/assistant roles to user/model, and sends final input. `chat_with_system` configures model, 1,024 max output tokens, explicit timeout, no retry option, trims returned text. Invalid/empty/provider exception is 502 with generic detail. No search/tools/chat persistence. Protective prompt instructions mitigate but cannot guarantee model output correctness. [Route](../backend/app/routes/chat.py) · [Prompt](../backend/app/services/ai_service.py) · [SDK adapter](../backend/app/services/gemini_service.py)

```mermaid
sequenceDiagram
    participant R as Chat UI
    participant A as Protected Chat route
    participant D as SQLite rides
    participant G as Gemini
    R->>A: Bounded conversation and bearer
    alt Provider configured
        A->>D: Read five owned V1 estimates
        A->>G: History, current text and narrow context
        G-->>A: Model output
        A-->>R: Trimmed reply or generic 502
    else Provider disabled
        A-->>R: 503
    end
```

## 10. Spatial interface

| Frontend module | Responsibilities and state |
| --- | --- |
| `main.jsx / App.jsx` | StrictMode mount, public `/`, `/login` and `/signup`, and protected `/dashboard`, `/add-ride`, `/analysis`, `/ride-analysis/:id`, `/history`, `/anomalies`, `/prediction`, `/simulator`, `/shift-planner`, `/algorithm-lab`, `/chat` and `/profile`. Dashboard/Lab lazy and show suspense loading. |
| `Home / Login / Signup` | Glass landing and actual product links; login state tracks credentials, password visibility, busy/error and expiry query. Signup controls editable account/vehicle, optional OCR, confirmation and notice. |
| `AddRide / RideAnalysis / RideDecision` | Trip and operating inputs; result effect keyed to ID, date, amount and busy state; independent submitted weight state and abortable decision request. |
| `RideHistory / Dashboard / EarningsHealth` | History local search, fairness category, edit/delete and API results. Dashboard date/platform filters, daily/weekly selection, data/error/loading. Health component renders read-only coverage and scores. |
| `Intelligence / AlgorithmLab` | Anomaly list and flagged switch; prediction scenario and busy/error/result. Lab one request, conditional model/baseline charts and measured table. |
| `Simulator / ShiftPlanner` | Controlled scenarios and cloning; availability/cost controls, explainable result tables and time-scaled work/rest bars. |
| `Chat / Profile` | In-memory message list, draft and clearing; vehicle fields initialized from user and returned profile passed through context after write. |
| `Layout / Navbar / WorkUI` | Shared workspace shell, sidebar and toolbar, route group highlights, native navigation dialog, skip link, access sign-out, notices, actions, metric blocks, native dialog focus/Escape behavior. |

`client/src/index.css` is the active stylesheet. Dark tokens include midnight `#0b1119`, graphite `#151e29`, raised `#1c2936`, glacier blue `#a4c9e2`, ocean `#245d7a`, teal `#57c6ad`, primary `#e4eaf0` and muted `#a6bac9`. Uses local system font stack, compact controls and tabular amounts. `body::before` draws fixed `alpine-blue-hour.svg` with overlay behind the shell. The original SVG has layered ridge paths, snow, reflected ranges, blur/mist and ripples; it has no remote image reference. `.glass` uses lightweight blur only inside support query, gradient, border, highlight and shadow; opaque fallback exists. Financial tables and charts use more opaque panels. Recharts gets shared axes/grid/tooltip styling from `chartTheme.js`; keyboard focus rings, native dialog, skip link, responsive overflow and reduced-motion rules are authored. Sidebar switches at 860px; layouts shift further at 640px and 370px. Source supports viewport adaptation, but browser operation and global accessibility compliance were not independently verified. Branding appears in the landing title, shared navigation and HTML metadata. No visual effect requires backend data changes. [Styles](../client/src/index.css) · [Wallpaper](../client/src/assets/alpine-blue-hour.svg) · [Shell](../client/src/components/layout/Navbar.jsx) · [Chart theme](../client/src/lib/chartTheme.js) · [Metadata](../client/index.html)

Axios defaults to 15 s; route uses 65 s, chat 20 s, OCR 30 s. `apiErrorMessage` displays supplied string detail or extracts safe field names from structured validation. It gives timeout/network messages and falls back generically. `lib/display.js` formats INR with `Intl` and returns em dash for null numbers. Browser-local calendar selection meets backend-local date checks, so near midnight a remote deployment may observe different days. [Axios](../client/src/api/client.js) · [Request wrappers](../client/src/api/analysis.js) · [Formatting](../client/src/lib/display.js)

## 11. Privacy and security

| Data category | Source and processing | Storage/access | Transmission and retention |
| --- | --- | --- | --- |
| Account identity, profile | User form, validation and update in API | SQLite `users`; own profile returned with bearer | No provider transfer by these routes; no account deletion endpoint. |
| Password/hash | Password in login/signup HTTP, bcrypt server side | Hash only in app DB, no response field | No provider use. Filesystem permissions and HTTPS depend on deployment. |
| Bearers | Server signs using settings; Axios adds header | Access in browser local storage, onboarding short-lived in upload flow | Local API, configurable alternate origin; logout clears browser state only. |
| Ride and job money data | Manual input, cost formulas, actual payout entry | SQLite owner-bound reads/mutations | Chat can send up to five narrowed V1 records when configured; job DELETE leaves ride. |
| Pickup/drop-off | Manual location text for optional lookup | Form/handler memory; separate optional city stored by analysis | ORS text and coordinates; rounded pickup coordinates to optional weather. Provider retention not verified. |
| Documents and OCR text | File bytes, local preprocessing and inference | Transient framework buffering/spooling possible; no deliberate raw/transcript row | No configured external OCR call; reviewed extracted fields can become profile/trip inputs. |
| Chat | User text and recent scoped estimate context | React state, no server chat-history retention implemented | Configured Gemini receives history/current text/estimate projection, with no search grounding. |
| Evaluation and demo | Fixed-seed generator | Cached synthetic ML data in process; demo separate persistent SQLite file per launch | No training data egress, demo adapters disabled. |

**Boundary controls.** `RequestBoundary` binds settings with ContextVar, buffers POST/PUT/PATCH and limits to 256 KiB except OCR body cap from `9.1. It appends `cache-control: no-store` to downstream response starts passing through its wrapped send; early oversized-body and framework-generated errors need separate reasoning. Validation handler removes input/context and uses generic text, truncating extra forbidden field locations. SQLite uses parameter placeholders in user-facing data statements. CORS allows explicit origins/headers/methods but does not replace bearer verification. Each connection turns on FK checks. Config avoids a default signing secret; the secret field repr is suppressed, and app errors do not echo supplied JWT/key values. [Boundary](../backend/app/main.py) · [Settings](../backend/app/config.py) · [SQLite](../backend/app/database.py)

`RateLimits.check` uses a lock, monotonic fixed windows, ordered buckets and caps distinct active callers per action at 4,096. Expired entries are removed; 429 includes Retry-After. IP-based signup/login/onboarding/RC and account-based chat/route/ride OCR quotas are listed in `6. It is process-local, resets on restart and depends on trustworthy proxy/client addresses. Parsing can occur before some handler-level rate checks, although body caps precede parsing. The limited set of routes does not imply a general API firewall. [Rate limiter](../backend/app/limits.py)

**Remaining limits.** Browser local storage is readable by same-origin JavaScript; the project provides no refresh/revocation/MFA, rate sharing, CSP policy, DB encryption or operational backup/retention workflow. Only jobs have a data delete endpoint. SQLite schema FKs do not jointly constrain ride owner and job owner; application predicates and joins enforce the expected pair. Money uses REAL/float plus rounding, rather than a financial ledger. No application telemetry SDK or remote asset request is apparent in the React path. Default framework docs and deployment logging are not evidence of all-network isolation. No source-based guarantee about provider logs, OS temp locations, SQLite files' permissions or filesystem isolation. [Privacy notes](../PRIVACY.md)

## 12. Demo, tests and discrepancies

### 12.1 Demo

`backend/demo.py:main` asks for a newly chosen fictional password and validates character/byte bounds before seeding. A random new filename under `backend/demo-data/` is touched with `exist_ok=False`; startup does not open an old demo DB. `Settings` gets explicit path/fresh signing material without live provider credentials or OCR directory. `seed` initializes schema, binds request settings and uses normal hashing/user creation, sets demo marker, generates 42 fictional records seed 41 and sends them through the same analyze service path. First 38 receive completed jobs, two of those have null actual, leaving 36 recorded payments. Dates derive from the host's current date. Browser logs in normally and toolbar shows Synthetic demo. Uvicorn binds loopback 8000. Old demo files are not reused or deleted automatically, so they can remain on disk. Models separately use their own fixed training/holdout seeds. [Demo code](../backend/demo.py) · [Launch instructions](../README.md#launch-the-synthetic-demo)

```mermaid
sequenceDiagram
    participant U as Demo operator
    participant P as demo.py
    participant D as New synthetic SQLite
    participant S as Uvicorn
    U->>P: Choose fictional password
    P->>D: Exclusive new file and schema
    P->>D: Bcrypt account, 42 analyses and 38 jobs
    P->>S: create_app with explicit provider-disabled settings
    U->>S: Normal login and owned feature requests
```

### 12.2 Verification evidence

| Suite / evidence | Scope |
| --- | --- |
| `test_foundation.py` | 5 tests for no implicit path, missing signing configuration, fresh/legacy schema and rate-window isolation. |
| `test_college.py` | 6 tests for V2 arithmetic, validation, synthetic evaluation, legacy jobs, idempotency, date/payout coverage and owner scoping. |
| `test_api.py` | 14 TestClient cases for real auth, tokens, API routes, scoped owners, alternate disposable files, docs uploads and mocked/disabled provider workflows; final case covers academic endpoints. Fixture uses a workspace temp SQLite path and provider/requests mocks. |
| `test_academic.py` | 7 local cases for DP versus 120 enumerated small instances, constraints, MCDA and cap, health data and cached holdout/confusion metrics. |
| Existing report | 32 backend passes with real PyJWT and bcrypt, frontend lint/build pass with an existing Fast Refresh lint warning. scikit-learn model evaluation was blocked in that environment. No isolated browser verification. |
| This report | Static inspection only. Brand cleanup checks compile/lint frontend metadata and presentation separately. Those checks are not proof of clicks, layouts, browser accessibility or API end-to-end behavior. |

Sources: [Historical test results](TEST_RESULTS.md) · [Foundation](../backend/tests/test_foundation.py) · [College](../backend/tests/test_college.py) · [API](../backend/tests/test_api.py) · [Academic](../backend/tests/test_academic.py).

### 12.3 Discrepancies and limitations from source

- The files labelled Phase 0 and Phase 1A document snapshots. They omit current decision/shift/lab and newer job/payout operations; current route decorators take precedence. Jobs and analyses are separate tables with an implemented link. Legacy NULL-owner analyses stay excluded rather than merged.
- `chat_messages` is only schema scaffolding. Chat's projected financial context uses V1, even for a newer analysis with V2. It never sees actual job payout unless the user types it.
- “AI explanation” on ride is a deterministic formatted sentence. V2 is parameterized and does not learn. Route/weather impact V1's estimates through form inputs; V2's cost formula has no condition adjustment table.
- Dashboard's job date and recent analysis creation date differ; missing actual is not treated as zero, and both estimated and measured-in-app quantities must be kept separate. History's payout edit is not platform settlement verification. `shift` exists on jobs but the planner writes no job or shift records.
- The RC spatial lookup docstring lists a third relaxed same-line fallback, but the implementation only has the first two. Screenshot OCR permits miles and dollars in pattern matching without conversion.
- `VehicleResponse` has no vehicles catalog route, and V1 UI assumes seed-order IDs. `App.css`, starter assets, `StatCard` and some API wrappers are inactive. Automated browser coverage and real provider operation were not recorded.
- The code's observed general MCDA sorting step is O(k log k), despite the prior algorithms note's O(k) characterization; fixed four inputs still make cost effectively constant. Forecast and anomaly metrics measured only synthetic statistical baselines. No evidence here for production accuracy, shift safety, live provider uptime or privacy guarantees.

Discrepancy anchors: [Archived architecture](CURRENT_ARCHITECTURE.md) · [Rides](../backend/app/routes/rides.py) · [Chat](../backend/app/routes/chat.py) · [Client options](../client/src/pages/AddRide.jsx) · [RC](../backend/app/services/vehicle_service.py) · [Historical algorithm notes](ALGORITHMS.md).

## 13. Source coverage appendix

The runtime path, relevant source, tests and inspectable local visual source definitions comprise **83 first-party files** (41 backend and 42 frontend). The additional reference inputs were nine existing docs (ALGORITHMS, API_ACCESS_MATRIX, CURRENT_ARCHITECTURE, FINAL_IMPLEMENTATION_REPORT, IMPLEMENTATION_ROADMAP, IMPLEMENTATION_STATUS, PHASE_1A_REPORT, PROJECT_AUDIT, TEST_RESULTS), README, PRIVACY, client README, package manifest, lockfile, Oxlint config, three requirements manifests and the configuration template. Subpackage `__init__.py` files are markers. `public/icons.svg` and starter React/Vite SVGs are local carryovers with no active UI reference; `favicon.svg` and the alpine SVG are active.

```text
backend/app/__init__.py
backend/app/config.py
backend/app/database.py
backend/app/init_db.py
backend/app/limits.py
backend/app/main.py
backend/app/models/__init__.py
backend/app/models/job.py
backend/app/models/user.py
backend/app/routes/__init__.py
backend/app/routes/auth.py
backend/app/routes/chat.py
backend/app/routes/dashboard.py
backend/app/routes/fairness.py
backend/app/routes/intelligence.py
backend/app/routes/jobs.py
backend/app/routes/ocr.py
backend/app/routes/rides.py
backend/app/routes/route_info.py
backend/app/schemas.py
backend/app/services/__init__.py
backend/app/services/ai_service.py
backend/app/services/auth_service.py
backend/app/services/dashboard_service.py
backend/app/services/earnings_health.py
backend/app/services/earnings_models.py
backend/app/services/fairness_engine.py
backend/app/services/fairness_v2.py
backend/app/services/gemini_service.py
backend/app/services/job_service.py
backend/app/services/location_service.py
backend/app/services/ocr_service.py
backend/app/services/ride_decision.py
backend/app/services/shift_optimizer.py
backend/app/services/user_service.py
backend/app/services/vehicle_service.py
backend/demo.py
backend/tests/test_academic.py
backend/tests/test_api.py
backend/tests/test_college.py
backend/tests/test_foundation.py
client/index.html
client/public/favicon.svg
client/public/icons.svg
client/src/api/analysis.js
client/src/api/auth.js
client/src/api/client.js
client/src/api/dashboard.js
client/src/api/jobs.js
client/src/api/ocr.js
client/src/api/work.js
client/src/App.css
client/src/App.jsx
client/src/assets/alpine-blue-hour.svg
client/src/assets/react.svg
client/src/assets/vite.svg
client/src/components/cards/StatCard.jsx
client/src/components/EarningsHealth.jsx
client/src/components/layout/Layout.jsx
client/src/components/layout/Navbar.jsx
client/src/components/OperatingFields.jsx
client/src/components/RideDecision.jsx
client/src/components/WorkUI.jsx
client/src/context/AuthContext.jsx
client/src/index.css
client/src/lib/chartTheme.js
client/src/lib/display.js
client/src/lib/operating.js
client/src/main.jsx
client/src/pages/AddRide.jsx
client/src/pages/AlgorithmLab.jsx
client/src/pages/Chat.jsx
client/src/pages/Dashboard.jsx
client/src/pages/Home.jsx
client/src/pages/Intelligence.jsx
client/src/pages/Login.jsx
client/src/pages/Profile.jsx
client/src/pages/RideAnalysis.jsx
client/src/pages/RideHistory.jsx
client/src/pages/ShiftPlanner.jsx
client/src/pages/Signup.jsx
client/src/pages/Simulator.jsx
client/vite.config.js
```

**Excluded:** actual dotenv and credentials, tokens, private Git configuration/stores, Git internals, all SQLite data files, runtime logs, uploads, browser state, system/personal files, screenshots and unused raster assets, virtual environments, node_modules, dependency caches and generated output inspection for the report. Branding compilation used the existing workspace frontend tooling and separate ignored build output. The report did not run backend code, supplied providers, database queries, model training or runtime verification.

## 14. Viva preparation

1. **What problem is VeroPay solving?** A gig worker can compare the cost of an offer and later track the pay actually received on a completed job.
2. **What are the four main amounts?** Offer, modelled fair compensation, expected payout after assumed deductions and worker-entered actual payout.
3. **What makes it more than an external AI wrapper?** Fairness, job tracking, dashboards, MCDA, predictive baselines and the optimizer are computed locally; Gemini is optional conversational help.
4. **Which workflows are offline?** Manual accounts and ride inputs, local analytics, simulation, planning and synthetic evaluation. OCR can also run offline with model files. Configured route/weather and chat require providers.
5. **Why React?** It models form inputs, account state, fetching and charts as composable components without page reload for ordinary navigation.
6. **What does Vite do?** Serves/transforms frontend files, proxies local backend prefixes in development and bundles production assets.
7. **How does the browser find the backend?** Axios defaults to relative paths, and the dev proxy forwards three prefixes to loopback port 8000; optional base URL overrides.
8. **What is a public route?** Home, Login and Signup are accessible without AuthContext user. Sensitive APIs independently validate a bearer.
9. **What is used for chart rendering?** Recharts in Dashboard and Lab takes actual backend series. CSS tokens control visual colors.
10. **What makes the UI spatial?** A fixed local image behind separate glass windows, with opaque chart/form panels and a responsive native drawer.
11. **How does registration work?** Signup sends reviewed form fields, server validates and hashes the password, inserts account fields, then returns a bearer and profile.
12. **Is uploading an RC compulsory?** No. It is optional prefill and registration accepts manually entered vehicle information.
13. **Why have an onboarding token?** Optional RC upload precedes account creation, so it has a short-lived purpose-specific bearer and IP limits.
14. **How does password verification work?** Lookup by normalized email and compare the presented UTF-8 password with the stored bcrypt hash.
15. **Why bcrypt?** Salted adaptive hashing avoids storing passwords in plaintext and raises the cost of guesses against leaked hashes.
16. **Why check a 72-byte limit?** The server enforces a bcrypt input limit that includes multibyte characters even when the displayed character count is acceptable.
17. **What is a JWT here?** A signed claims token whose subject identifies the account; its contents are not encrypted.
18. **What claims are required?** Subject, issuer, audience, issued-at and expiry. Strict audience distinguishes onboarding and access.
19. **What does HS256 mean?** The same configured secret signs and verifies the HMAC-SHA-256 integrity signature.
20. **How does the app restore the session?** AuthContext loads the local access bearer and calls `/api/auth/me` to fetch current user.
21. **Why use bearer headers?** Axios transmits the token with owned requests, and the API can authenticate without relying on frontend state.
22. **How does logout work?** Remove local token, clear React user and navigate to Login. No server revocation call.
23. **What happens on expiry?** Decode rejects token; the Axios protected 401 handler clears the matching stored bearer and directs sign-in.
24. **How does owner isolation work?** The validated token resolves the user ID and SQL requires that owner when fetching or changing a protected record.
25. **Why return 404 for someone else's job?** It avoids confirming the presence of a foreign object while matching normal missing-record behavior.
26. **Where is data stored?** Configured local SQLite file, signed bearer separately in browser local storage; model cache exists in process memory.
27. **Why SQLite?** It fits the local/demo single-file architecture, supports transactions and constraints and does not need a separate database server.
28. **What are the five tables?** users, vehicles, rides, jobs, chat_messages; the current chat does not persist to its declared table.
29. **Where is vehicle ownership stored?** User-specific make/model/year/fuel/mileage are columns on users. The catalog vehicles table is a shared reference list.
30. **Why separate jobs from rides?** An analysis can represent an offer that was never completed. Only jobs represent completion and accept actual receipts.
31. **How is duplicate completion prevented?** Unique nullable analysis link, transaction, and insert-on-conflict-do-nothing, followed by rereading the owned job.
32. **What happens after deleting a job?** The job is removed and will no longer contribute to dashboard results. The original analysis remains.
33. **How does schema evolution work?** Lifespan runs CREATE-if-absent and additive column checks; there is no version ledger or default owner backfill.
34. **Why keep unknown payout null?** A job with no receipt entered differs from a job known to have received ₹0.
35. **How does V1 calculate fairness?** Estimated fare adds base, fuel, maintenance, target time and fixed percentage adjustments; score is capped offer divided by benchmark.
36. **Does V1 profit subtract time cost?** No. Its net profit subtracts fuel and maintenance, while time is part of the benchmark.
37. **What changed in V2?** It includes unpaid pickup, wait, energy source, tolls, assumed platform deductions and editable hourly target.
38. **Why divide the V2 benchmark by one minus deduction?** It expresses a gross offer that leaves enough after the assumed deduction for costs and target earnings.
39. **How is a compensation gap different from a payout discrepancy?** Gap compares offer with benchmark. A payout discrepancy compares actual with expected receipt.
40. **Is Version 2 learned from data?** No. “Adaptive” means input assumptions can vary; equations remain explicit.
41. **What is the decision score?** Weighted normalized economic, pickup and operating signals with a group cap, separate from fairness alone.
42. **How do missing criteria affect MCDA?** Drop unavailable criteria, recalculate enabled weights, and require at least two distinct dimensions to emit a score.
43. **What makes the shift optimizer optimal?** It compares all feasible future work/skip choices through memoized states with the same forecast objective and rest rules.
44. **What are its DP state variables?** Slot index, remaining work slots and current consecutive stint length.
45. **How do break constraints work?** Skipping after an active stint jumps by required rest slots; the four-slot streak limit prevents overlong blocks.
46. **What is the shift baseline?** Earliest feasible schedule with the same number of working slots and required gaps, making gain comparable.
47. **Is a shift output a guarantee?** No. It assumes one forecast trip per slot and synthetic relationships; road, demand and fatigue conditions are not measured.
48. **What does the Health Index measure?** Descriptive payout reliability, target attainment, fairness, cost efficiency and consistency, qualified by coverage.
49. **Why require sample coverage for health?** A single job or missing payout cannot support a stable multi-component assessment.
50. **Why use synthetic data?** It is reproducible and privacy-preserving, and provides known injected anomalies for evaluation.
51. **How is train/holdout separated?** Independent fixed seeds create 1,500 training and 500 held-out fictional rides.
52. **Why use Isolation Forest?** It can isolate unusual payout feature combinations without training on labels; labels exist for synthetic evaluation.
53. **How is an anomaly score interpreted?** Positive active score flags a discrepancy for review; the reason explains observable relative payment difference.
54. **What if scikit-learn is missing?** The residual percentile baseline and group average net estimator remain available and are labelled as fallbacks.
55. **What does Linear Regression predict?** Net payout from planned trip length, minutes, cost and platform/time dummy variables, fitted using synthetic net targets.
56. **How is target leakage avoided?** Actual payout, expected payout and injected labels are not prediction inputs; generated holdout rows are separate from fitting.
57. **What do precision and recall measure?** Precision asks what fraction of flags are injected anomalies; recall asks what fraction of injected anomalies were found.
58. **What does F1 measure?** Balance between precision and recall via their harmonic mean.
59. **How do MAE, RMSE and R² differ?** MAE measures absolute rupee error; RMSE emphasizes larger misses; R² compares squared error against mean-prediction variance.
60. **What performance was actually measured?** Statistical baseline results in `8.4. The project report did not establish metrics for actual sklearn models.
61. **What privacy limits apply to OCR?** Bounded local recognition, metadata re-encoding and no intended raw retention. Visible content remains in the raster and framework spooling may occur.
62. **Why might an OCR result be wrong?** Receipt parser uses first matches and limited units; RC uses heuristic geometry/manufacturer/year rules rather than verified document structure.
63. **What goes to route and weather providers?** Typed pickup/destination and exact direction coordinates to ORS, approximate pickup coordinates only to optional weather.
64. **What does Gemini receive?** Conversation plus platform, offered and V1 expected fares and scores from at most five caller-owned rides.
65. **What if Gemini is unavailable?** Chat returns a clear 503 when disabled or 502 when provider fails, with all local finance algorithms still available.
66. **What are the key remaining security limitations?** Browser-local JWT, no revocation or encryption policy, process-only limits, optional provider transfer and deployment-specific TLS/retention.
67. **How is the demo isolated?** It creates a uniquely named new DB with synthetic account and data, normal password auth and optional providers disabled.
68. **What do the tests establish?** Historical synthetic API and algorithm tests cover auth, ownership, arithmetic, schema and mock integration. They do not validate real payouts, provider uptime or the browser UI.

