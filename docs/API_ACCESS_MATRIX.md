# Phase 1A API access matrix

Access tokens authenticate an existing VeroPay account. Onboarding tokens have a separate audience, last five minutes, and authorize only local RC prefill. An invalid or missing required token returns 401. A missing or other account's ride returns the same 404.

| Method and path | Access | Scope and limits |
| --- | --- | --- |
| GET `/` | Public | Service status. |
| GET `/openapi.json`, `/docs`, `/redoc` | Public | Default FastAPI service metadata. |
| POST `/api/auth/onboarding` | Public | 10 requests per IP per 10 minutes. Issues a purpose-limited token. |
| POST `/api/auth/register` | Public | 6 requests per IP per 10 minutes. Profile fields only, with no raw RC attachment. |
| POST `/api/auth/login` | Public | 12 requests per IP per 5 minutes. Invalid credentials return 401. |
| GET `/api/auth/me` | Access token | Current account profile. |
| GET `/jobs`, POST `/jobs` | Access token | Current account's jobs. The server sets ownership on create. |
| GET `/jobs/{job_id}`, DELETE `/jobs/{job_id}` | Access token | Current account's job. Missing or non-owned jobs return 404. |
| GET `/api/dashboard` | Access token | Current account's job aggregates. |
| POST `/api/rides/analyze` | Access token | Computes Version 1 fairness and saves an owner-linked analysis. |
| GET `/api/rides`, GET `/api/rides/{ride_id}` | Access token | Current account only. Rows with null ownership are excluded. |
| POST `/api/chat` | Access token | 15 requests per account per minute. Up to 12 messages, 4,000 characters each, and five owner-scoped estimates. Web grounding requests return 422. |
| POST `/api/route-info` | Access token | 10 requests per account per minute. Returns distance, duration and nullable weather. |
| POST `/ocr/ride` | Access token | 8 requests per account per minute. Local screenshot OCR. |
| POST `/ocr/vehicle` | Onboarding token | 6 requests per IP per 10 minutes. Local RC image prefill. |

Rate limits are fixed-window counters in application memory. They apply at the operation layer, after request parsing and validation, and before provider use or bcrypt verification/hashing. Limit responses include `Retry-After`. Each action retains at most 4,096 active callers per process and rejects new callers while that action's bucket is full. Limits reset on restart and are per worker. Ensure the server sees a trustworthy client IP behind a proxy. Shared edge rate limiting is needed if deploying multiple workers or replicas. [Limiter implementation](../backend/app/limits.py)

Upload limits and compatibility notes are in the [Phase 1A report](PHASE_1A_REPORT.md).
