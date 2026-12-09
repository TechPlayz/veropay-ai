# VeroPay AI privacy and data handling

VeroPay AI was created by team RUNTIME ERRORS for SYNAPTRIX 2026. Use synthetic accounts, documents, conversations and rides during development and testing. [Original attribution](README.md#-team)

## Implemented protections

| Data | Handling |
| --- | --- |
| Account and vehicle profile | SQLite holds the name, email, phone, bcrypt password hash and submitted vehicle fields. The user's profile is returned after authentication. Bearer tokens appear in issuance responses for login, signup and onboarding. Password values and hashes are excluded from response models. [Account models](backend/app/models/user.py) · [Auth routes](backend/app/routes/auth.py) |
| Browser session | A signed bearer token is kept in local storage to preserve session restoration across reloads. It expires after 60 minutes by default. Logout clears it from the browser. JavaScript on the same origin can read it, so script compromise can expose the token until expiry. A stolen token remains usable until expiry or signing-key rotation. [Session code](client/src/context/AuthContext.jsx) · [Token validation](backend/app/services/auth_service.py) |
| Jobs and analyses | Jobs retain their existing owner boundary. New analyses receive an owner from the validated session. Ride list, detail and chat exclude analyses with no owner. The browser sends a separate optional city field for storage. Typed pickup and drop-off values are used only for route lookup. Use a city name in the optional analysis field. [Ride routes](backend/app/routes/rides.py) · [Add Ride](client/src/pages/AddRide.jsx) |
| Ride screenshots and RC images | Authenticated ride OCR and token-gated RC prefill decode bounded images and process them with local EasyOCR when its models are provisioned. PNG, JPEG and single-frame WebP are supported. PDFs are rejected. OCR input is re-encoded without metadata. The application stores neither raw uploads nor full OCR transcripts. Multipart processing can spool transient uploads to temporary storage, and the framework closes the upload handles. [Upload validation](backend/app/routes/ocr.py) · [OCR initialization](backend/app/services/ocr_service.py) |
| RC signup | An optional five-minute onboarding token authorizes local prefill. The registration form accepts editable vehicle fields without the file. Vehicle fields are never sent to Gemini by these workflows. OCR can select unrelated document text by mistake, so review fields before submitting. [Vehicle extraction](backend/app/services/vehicle_service.py) · [Signup](client/src/pages/Signup.jsx) |
| Route and weather | If configured, OpenRouteService receives both locations and their coordinates to calculate the route. If separately enabled, Open-Meteo receives approximate pickup coordinates rounded to two decimals. The response contains distance, duration and nullable weather. Unavailable data remains unknown and users can enter all three values manually. [Routing adapter](backend/app/services/location_service.py) |
| Completed jobs and payouts | A worker can record actual payout on an owned completed job. Dashboard and anomaly review use these local records. Unrecorded payouts remain unknown. Anomalies use saved expected and received values locally. |
| Chat | The signed-in worker can send up to 12 messages of 4,000 characters each. When Gemini is configured, the provider receives these messages and up to five estimates for the current account, containing recognized platform labels and estimate figures. Chat sends no addresses, IDs or documents in retrieved context. Submitted free text may contain anything the sender chooses to include. Keep identifiers and documentary details out of chat. Web grounding is disabled. The current app does not persist messages server-side. [Chat route](backend/app/routes/chat.py) · [Gemini adapter](backend/app/services/gemini_service.py) |

The backend reads runtime configuration from the process and performs no dotenv discovery. Input validation and provider errors use sanitized responses. Database files and deployment credentials require restricted access. Raw provider errors, addresses, bearer tokens and documents should stay out of deployment logs. [Configuration](backend/app/config.py) · [Request handling](backend/app/main.py) · [Setup](README.md#local-setup-and-verification)

The simulation endpoint does not write financial records. Training and model evaluation use only generated fictional records, and never use user payouts for training. The demo creates a new database, calls no application provider and requires the normal password flow. Seeded accounts display a synthetic-data badge. No remote assets or telemetry were added. [Demo setup](README.md#launch-the-synthetic-demo)

## Planned protections and remaining limits

- Define retention and deletion for profiles, analyses, documents, disputes, logs and backups. The existing job delete operation covers that job only.
- Evaluate an HttpOnly session design, server-side revocation, deployment key rotation and shared rate-limit storage before multi-instance operation.
- Review provider retention policies and deployment logging before a live rollout. Optional future vehicle egress would require explicit informed consent and validated, allowlisted data.
- Use TLS and trusted deployment origins. Keep production request/body limits enabled at the edge, keep transient storage restricted, and review CSP and frontend dependencies before collecting real user data.

[API access matrix](docs/API_ACCESS_MATRIX.md) · [Phase 1A report](docs/PHASE_1A_REPORT.md) · [Implementation roadmap](docs/IMPLEMENTATION_ROADMAP.md)
