# Phase 1A test results

Executed 7 December 2026 using the workspace's existing dependencies. Python 3.12.4 and Node 20.20.2 were available. No dependency installation, provider requests or OCR model downloads occurred.

| Check | Result |
| --- | --- |
| Backend discovery with `python -B -m unittest discover -s tests -v` | Five foundation tests passed. Discovery reported one module import error because PyJWT was absent. bcrypt was also absent. The 12 API integration tests in that module were not run. |
| In-process API wiring smoke with temporary auth stand-ins | Passed manual registration, ride creation/list wiring, disabled chat and routing, PDF rejection, upload size rejection, and disabled local OCR. |
| In-process authorization and scoping smoke | Passed factory rejection of a missing key, missing-bearer rejection before providers, and ride and chat scoping for two synthetic identities supplied through a test-only dependency override. |
| Frontend lint using workspace Oxlint | Passed with one existing Fast Refresh warning for the auth context's mixed exports. |
| Frontend production build using workspace Vite | Passed. Vite reported its large-bundle warning, and the initial build also reported a plugin timing warning. Build output was written to ignored directories under client/dist/. |
| Live provider, real OCR and existing-data validation | Not run. Phase 1A uses mocked provider calls and synthetic databases. |

The smoke checks used disposable workspace databases and mocked providers. They did not exercise real JWT signature validation, password hashing or token expiry. All 31 backend Python files parsed successfully. The review checked 84 local documentation links and found all targets.

The passed foundation cases cover the lack of an implicit database path, missing signing settings, fresh schema creation and vehicle seeding, repeatable legacy migration with null ownership and FK checks, and rate-limit caller isolation/expiry. [Foundation tests](../backend/tests/test_foundation.py)

The blocked integration suite covers real startup validation and synthetic database isolation, valid and invalid login, malformed/expired/incomplete/wrong-algorithm tokens, anonymous endpoint rejection before providers, server-assigned ride ownership, separate account lists, cross-account detail rejection, ownerless exclusion, two-account chat context, chat bounds and errors, unsupported and oversized uploads, manual registration, disabled providers, missing weather, and HTTP rate limiting. [API tests](../backend/tests/test_api.py)

To run the full suite, provide a workspace-local Python 3.12 environment with `requirements-test.txt` satisfied and run the discovery command from `backend/`. The installed Starlette emits a deprecation notice for the httpx test transport. The available version worked in the wiring smoke. [Test dependency file](../backend/requirements-test.txt)
