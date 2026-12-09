# VeroPay AI 2.0

**Intelligent Earnings Analysis and Fair Compensation Platform for Gig Workers**

VeroPay AI 2.0 helps gig workers compare offers with operating costs, track received payouts, and review unusual payments. The college demo uses a labelled fictional dataset.

The React and Vite workspace calls a FastAPI backend that stores owner-scoped analyses and jobs in SQLite. The backend computes fairness estimates, decision scores, dashboard indicators, and shift plans locally. Optional scikit-learn models and statistical baselines use fixed-seed synthetic data. Routing, weather and chat use optional configured providers. EasyOCR requires pre-provisioned local model files.

## What you can demonstrate

1. **Analyze Ride** compares the original Version 1 estimate with a Version 2 breakdown that includes energy, unpaid pickup, waiting, maintenance, tolls, deductions and a target hourly rate.
2. **Ride History** records completed jobs and actual payouts. Analyzed offers appear separately and earn nothing until a completed job has a recorded payout.
3. **Dashboard** charts received earnings by day, week and platform. It also shows known expenses, estimated net earnings, score coverage and recent analyses.
4. **Payment Anomalies, Earnings Prediction, and What-If Simulator** compare payouts, estimate net earnings on a planned trip, and test the impact of changing assumptions. Prediction and anomaly evaluation use fixed-seed synthetic records. The app labels the algorithm in use.
5. **Shift Planner** uses dynamic programming to compare a feasible half-hour schedule with an equal-duration baseline.
6. **Ride Decision** shows editable scoring weights and contributions. **Earnings Health Index** summarizes the selected dashboard jobs with explicit data coverage.
7. **Algorithm Lab** plots the shared synthetic holdout and compares the statistical baselines with Isolation Forest and Linear Regression when scikit-learn is installed.
8. **Profile, RC prefill, route and weather lookup, screenshot OCR, and AI Assistant** retain their authenticated flows and provider-disabled behavior. Manual input works without providers.

## Local setup and verification

Use Python **3.12** and Node.js **20.19+ in the 20.x line or 22.12+**. The repository uses React, Vite, Tailwind, FastAPI, SQLite and Recharts. The backend requires PyJWT and bcrypt for normal authentication. The optional scikit-learn install enables Isolation Forest and Linear Regression. Without it the app uses labelled statistical fallbacks.

From the repository root in PowerShell, prepare the workspace-local environment if needed. Use an official registry or an existing workspace-local wheel source approved for your environment.

```powershell
if (-not (Test-Path backend/venv/Scripts/python.exe)) { python -m venv backend/venv }
$projectTemp = Join-Path $PWD '.dev-tmp'
New-Item -ItemType Directory -Force $projectTemp | Out-Null
$env:TEMP = $projectTemp
$env:TMP = $projectTemp
.\backend\venv\Scripts\python.exe -m pip --disable-pip-version-check --no-cache-dir install --index-url https://pypi.org/simple -r backend/requirements-test.txt
# Optional, for the scikit-learn algorithms
.\backend\venv\Scripts\python.exe -m pip --disable-pip-version-check --no-cache-dir install --index-url https://pypi.org/simple -r backend/requirements-ml.txt
Set-Location client
npm ci --cache .\.npm-cache --registry https://registry.npmjs.org
```

If the workspace already has the dependencies, skip installation. Authentication dependencies were available for verification. The optional scikit-learn install was blocked, so the lab displays measured baselines in this environment. [Test results](docs/TEST_RESULTS.md)

### Launch the synthetic demo

Open two terminals at the repository root. In the first terminal, run the demo from `backend/` and choose a new fictional password when prompted.

```powershell
Set-Location backend
.\venv\Scripts\python.exe -B demo.py
```

In the second terminal, start the frontend.

```powershell
Set-Location client
npm run dev
```

Open `http://localhost:5173` and sign in as `demo@veropay.example` using the password you chose. Each start creates a new SQLite file under `backend/demo-data/` with 42 fictional analyses, 38 completed jobs and 36 recorded payouts. The demo uses the standard login and keeps routing, external AI and OCR model access disabled.

### Run an empty local workspace

Use the same frontend command and choose a **new** SQLite path. For normal startup, set the required values in the process environment or in `backend/.env`. The backend loads this exact file before evaluating settings, regardless of the working directory. Process variables take priority. The demo supplies its own settings and skips dotenv loading. [Settings template](backend/.env.example)

```powershell
Set-Location backend
$env:VEROPAY_DATABASE_PATH = Join-Path $PWD 'veropay-college-local.sqlite'
if (Test-Path $env:VEROPAY_DATABASE_PATH) { throw 'Select a new database path for this example.' }
$env:VEROPAY_JWT_SECRET = .\venv\Scripts\python.exe -B -c "from secrets import token_urlsafe; print(token_urlsafe(48))"
.\venv\Scripts\python.exe -B -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

The demo and normal backend use the same port, so run one at a time. The Vite proxy routes API calls to the local backend. A separately hosted frontend can configure `VITE_API_BASE_URL` and the API's CORS allowlist.

## Verify

From `backend/`, run `python -B -m unittest discover -s tests -v` using the workspace environment. From `client/`, run `npm run lint` and `npm run build`. Database tests use disposable files under `backend/tests/`.

[Complete working report](docs/COMPLETE_PROJECT_WORKING_REPORT.md) · [Algorithms](docs/ALGORITHMS.md) · [Implementation status](docs/IMPLEMENTATION_STATUS.md) · [Privacy](PRIVACY.md) · [Test results](docs/TEST_RESULTS.md) · [Final implementation report](docs/FINAL_IMPLEMENTATION_REPORT.md)
