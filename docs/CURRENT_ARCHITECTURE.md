# VeroPay AI current architecture

VeroPay AI was submitted to SYNAPTRIX 2026, organized by BMSCE IEEE Computer Society × Protocol, by team RUNTIME ERRORS (AKSHAY KS, SHAMANTH S ULLOOR, and PRATHAM PRAVEEN PRABHU). [Original attribution](../README.md#-team)

This inventory describes the checked-out source. Line references point to the Phase 0 baseline. See [audit findings](PROJECT_AUDIT.md) for defects and runtime uncertainties.

## Application layers

```mermaid
flowchart LR
    Web["React SPA"] --> Api["FastAPI routers"]
    Api --> Domain["Auth, jobs, analytics, fairness, OCR, and provider adapters"]
    Api --> Db[("SQLite")]
    Domain --> Db
    Domain --> OCR["EasyOCR on CPU"]
    Domain --> Gemini["Google Gemini"]
    Domain --> ORS["OpenRouteService"]
    Domain --> Weather["Open-Meteo"]
```

- React mounts in StrictMode, with a BrowserRouter, shared AuthProvider, layout and navigation. Home, login and signup are public pages. Dashboard, Add Ride, Analysis, History, Chat and Profile are guarded by the browser's user state. [main.jsx:1](../client/src/main.jsx#L1) · [App.jsx:15–43](../client/src/App.jsx#L15) · [Navbar.jsx:8](../client/src/components/layout/Navbar.jsx#L8)
- Axios wrappers for auth, jobs, dashboard and OCR use relative URLs and a bearer-token interceptor. Vite's development server proxies `/api`, `/jobs` and `/ocr`. Add Ride and Chat use direct Fetch calls to the local backend. [client.js:3–24](../client/src/api/client.js#L3) · [vite.config.js:10–16](../client/vite.config.js#L10) · [AddRide.jsx:51–105](../client/src/pages/AddRide.jsx#L51) · [Chat.jsx:145–165](../client/src/pages/Chat.jsx#L145)
- FastAPI assembles seven routers and calls schema initialization at startup. Actual storage is Python's `sqlite3`, with dictionary-like rows and a database file beside `database.py`. The files under `models/` define Pydantic transport types for user and job operations. Ride, route and chat types live in `schemas.py`. [main.py:7–34](../backend/app/main.py#L7) · [database.py:5–11](../backend/app/database.py#L5) · [models/user.py:7–32](../backend/app/models/user.py#L7) · [models/job.py:7–21](../backend/app/models/job.py#L7) · [schemas.py:8–81](../backend/app/schemas.py#L8)

## Backend routes and browser consumers

| Method and path | Access in source | Consumer and behavior |
| --- | --- | --- |
| GET `/` | Public | Service banner. FastAPI's default OpenAPI, Swagger UI and ReDoc routes are enabled by the constructor. [main.py:7](../backend/app/main.py#L7) · [main.py:32](../backend/app/main.py#L32) |
| POST `/api/auth/register` | Public | Signup via AuthContext. Multipart fields and required RC, creates user, returns bearer and profile. [auth.py:17–53](../backend/app/routes/auth.py#L17) |
| POST `/api/auth/login` | Public | Login via AuthContext. JSON credentials return bearer and profile. [auth.py:56–70](../backend/app/routes/auth.py#L56) |
| GET `/api/auth/me` | Bearer | AuthProvider restores session using the authenticated user's profile. [auth.py:73–75](../backend/app/routes/auth.py#L73) |
| GET `/jobs` | Bearer, owner-scoped | Dashboard and Ride History load the caller's jobs. [jobs.py:13–21](../backend/app/routes/jobs.py#L13) · [job_service.py:30–37](../backend/app/services/job_service.py#L30) |
| GET `/jobs/{job_id}` | Bearer, owner-scoped | Returns one caller-owned job. No current browser caller found. [jobs.py:24–37](../backend/app/routes/jobs.py#L24) · [job_service.py:42–49](../backend/app/services/job_service.py#L42) |
| POST `/jobs` | Bearer, owner assigned by server | Creates one job. A browser wrapper exists without a page caller. [jobs.py:40–48](../backend/app/routes/jobs.py#L40) · [job_service.py:75–109](../backend/app/services/job_service.py#L75) · [jobs.js:3–7](../client/src/api/jobs.js#L3) |
| DELETE `/jobs/{job_id}` | Bearer, owner-scoped | Ride History deletes a job. Missing or non-owned rows return 404. [jobs.py:51–64](../backend/app/routes/jobs.py#L51) · [job_service.py:114–123](../backend/app/services/job_service.py#L114) |
| GET `/api/dashboard` | Bearer, owner-scoped | Dashboard loads earnings, count, average fairness and positive differences. [dashboard.py:9–11](../backend/app/routes/dashboard.py#L9) · [dashboard_service.py:7–58](../backend/app/services/dashboard_service.py#L7) |
| POST `/api/rides/analyze` | Public, ownerless write | Add Ride submits the form. Computes fairness and immediately persists an analysis. [rides.py:14–67](../backend/app/routes/rides.py#L14) · [AddRide.jsx:81–108](../client/src/pages/AddRide.jsx#L81) |
| GET `/api/rides`, GET `/api/rides/{ride_id}` | Public, ownerless reads | Global analysis list and detail. No current browser callers found. [rides.py:70–89](../backend/app/routes/rides.py#L70) |
| POST `/api/route-info` | Public | Add Ride obtains distance, duration, location labels, pickup coordinates and weather. [route_info.py:9–15](../backend/app/routes/route_info.py#L9) · [schemas.py:55–67](../backend/app/schemas.py#L55) |
| POST `/ocr/ride` | Public | Screenshot OCR returns nullable fare, distance and duration. The wrapper has no page caller. [ocr.py:30–48](../backend/app/routes/ocr.py#L30) · [ocr.js:9–10](../client/src/api/ocr.js#L9) |
| POST `/ocr/vehicle` | Public | Signup sends an RC before account creation to prefill editable fields. [ocr.py:51–63](../backend/app/routes/ocr.py#L51) · [Signup.jsx:58–77](../client/src/pages/Signup.jsx#L58) |
| POST `/api/chat` | Public, global context | Chat resends its in-memory conversation. Backend adds the five latest `rides` across the database. [Chat.jsx:105–187](../client/src/pages/Chat.jsx#L105) · [chat.py:10–42](../backend/app/routes/chat.py#L10) |

## SQLite schema and ownership

| Table | Columns and behavior |
| --- | --- |
| `users` | Numeric ID, name, email, phone, password hash, vehicle make/model/year/fuel/mileage and creation time. Email has a table-level uniqueness constraint on a fresh schema. Initialization also attempts partial unique indexes on email and phone. [init_db.py:56–75](../backend/app/init_db.py#L56) |
| `jobs` | Numeric ID, nullable `user_id` FK, platform, fare, distance, duration, expected fare, difference, flag, shift, ride date and creation time. No stored score, analysis link, payment status or external platform ID. [init_db.py:77–95](../backend/app/init_db.py#L77) |
| `chat_messages` | Numeric ID, nullable `user_id` FK, role, message and creation time. Created at startup. Current chat reads ride context and returns provider output without inserting chat rows. [init_db.py:97–108](../backend/app/init_db.py#L97) · [chat.py:10–42](../backend/app/routes/chat.py#L10) |
| `vehicles` | Shared numeric ID, brand, model, fuel type, average mileage and maintenance rate. Six petrol two-wheelers seeded when empty. No profile relationship or catalog route is registered. [init_db.py:42–49](../backend/app/init_db.py#L42) · [init_db.py:110–153](../backend/app/init_db.py#L110) · [main.py:23–29](../backend/app/main.py#L23) |
| `rides` | Numeric ID, platform, city, offer, distance, duration, traffic, weather, three component costs, expected fare, net operating profit, fairness score, recommendation, explanation and creation time. No owner, job/date relationship, catalog foreign key, original fuel price, mileage, or maintenance rate snapshot. [init_db.py:123–145](../backend/app/init_db.py#L123) · [rides.py:46–65](../backend/app/routes/rides.py#L46) |

## End-to-end workflows

1. **Signup and vehicle profile.** Signup uploads the RC to vehicle OCR, populates five editable fields, then uploads the same file and current form values during registration. Register validates the file and runs extraction again, then stores the submitted profile fields and a bcrypt hash. Its separate `extracted_vehicle` response does not populate omitted profile fields. Signup ignores that second extraction and goes to Dashboard. Profile is a heading-only screen. The shared catalog used by Add Ride is independent of the signed-in user's profile. [Signup.jsx:58–112](../client/src/pages/Signup.jsx#L58) · [auth.py:17–53](../backend/app/routes/auth.py#L17) · [user_service.py:29–59](../backend/app/services/user_service.py#L29) · [Profile.jsx:1–13](../client/src/pages/Profile.jsx#L1) · [AddRide.jsx:214–221](../client/src/pages/AddRide.jsx#L214)
2. **Login and session.** Login submits email and password. The backend does a case-insensitive email lookup and checks the password hash, then signs a JWT. The browser keeps the token in local storage and the profile in React state, reloads the profile via `/me`, and clears local state on logout. The backend verifies a bearer token and resolves the subject to a current user on protected requests. [Login.jsx:21–37](../client/src/pages/Login.jsx#L21) · [AuthContext.jsx:10–38](../client/src/context/AuthContext.jsx#L10) · [auth_service.py:27–92](../backend/app/services/auth_service.py#L27)
3. **Route and analysis.** Add Ride optionally sends both place strings for geocoding. It fills distance, duration, weather and derives city from the pickup label. Submit sends the catalog ID and numeric ride inputs. The backend uses the catalog's mileage and maintenance unless request overrides are supplied, evaluates the shared fairness engine, commits to `rides` and returns the stored row. Add Ride navigates to an unregistered result URL. The separately registered Analysis page renders examples and a clipboard complaint template from static values. [AddRide.jsx:51–108](../client/src/pages/AddRide.jsx#L51) · [rides.py:14–67](../backend/app/routes/rides.py#L14) · [App.jsx:23–32](../client/src/App.jsx#L23) · [RideAnalysis.jsx:24–61](../client/src/pages/RideAnalysis.jsx#L24)
4. **Job creation, history and analytics.** API job creation gets the caller's mileage or a default, applies fixed cost and condition inputs, then stores expected fare, a threshold-dependent shortfall, and a flag. History loads these jobs and filters platform and flags locally. Dashboard loads both jobs and a server summary, groups fares by ride date on the client and plots cumulative earnings. There is no analysis-to-job write or join. [job_service.py:54–109](../backend/app/services/job_service.py#L54) · [RideHistory.jsx:21–68](../client/src/pages/RideHistory.jsx#L21) · [Dashboard.jsx:33–59](../client/src/pages/Dashboard.jsx#L33) · [dashboard_service.py:7–58](../backend/app/services/dashboard_service.py#L7)
5. **OCR.** Screenshot extraction uses a cached English CPU reader, flattened text and first-match regexes. RC OCR creates a reader per invocation, filters bounding-box detections, applies a mean-confidence threshold and looks for the four vehicle fields near labels, with fallbacks. Gemini can normalize the four fields and estimate mileage. The current implementation returns empty fields for declared PDFs. [ocr_service.py:10–80](../backend/app/services/ocr_service.py#L10) · [vehicle_service.py:93–127](../backend/app/services/vehicle_service.py#L93) · [vehicle_service.py:134–316](../backend/app/services/vehicle_service.py#L134) · [vehicle_service.py:323–364](../backend/app/services/vehicle_service.py#L323)
6. **Chat.** Chat keeps messages in component state and posts them with an optional Search flag. Backend formats recent platform, offer, expected fare, score and recommendation as system context. The adapter maps earlier roles to the Gemini history format and passes the final message to a new session. Provider response is displayed as assistant text and provider failure text enters the same local conversation. [Chat.jsx:105–187](../client/src/pages/Chat.jsx#L105) · [chat.py:10–42](../backend/app/routes/chat.py#L10) · [ai_service.py:36–79](../backend/app/services/ai_service.py#L36) · [gemini_service.py:283–325](../backend/app/services/gemini_service.py#L283)
