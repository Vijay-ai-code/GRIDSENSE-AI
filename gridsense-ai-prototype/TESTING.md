# GridSense AI - System Test Log & Verification Matrix

> **Prototype Verification Record**  
> Tests conducted on a clean local environment across all microservices (Frontend `:3000`, Express API Gateway `:4000`, FastAPI ML Service `:8000`, FastAPI RAG Service `:8001`, In-Memory / PostgreSQL Repository).

---

## 1. Summary of Execution

- **Total Test Cases Executed**: 19
- **Passed**: 19
- **Failed**: 0
- **Pass Rate**: 100%
- **Execution Date**: 2026-10-23
- **Test Runner**: `ml-service/run_tests.py`

---

## 2. Comprehensive Test Matrix

| # | Category | Test Case | Expected Behavior | Measured Actual Result | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 1 | **Model** | Input Feature Vector Shape | Preprocessed numpy vector has shape `(1, 7)` | `(1, 7)` | **PASS** |
| 2 | **Model** | Output Risk Score Range | Continuous score bounded in $[0.05, 0.98]$ | `score=0.304` | **PASS** |
| 3 | **Model** | Repeatability & Ensemble Agreement | Identical inputs yield identical risk scores and dynamic ensemble agreement | `score=0.304, ensemble_agreement=0.914` | **PASS** |
| 4 | **Model** | Extreme Overgeneration Response | Massive penetration with voltage sag evaluates to `CRITICAL` | `risk_level = CRITICAL` | **PASS** |
| 5 | **Model** | Out-of-Distribution (OOD) Ramp Stress | Ramp stress exceeding training range ($> 0.8$) flags `is_out_of_distribution = True` | `is_ood=True, ramp_stress=1.0` | **PASS** |
| 6 | **API** | Gateway Health Endpoint | `GET /api/health` returns HTTP 200 with all services mapped | HTTP 200 `ONLINE` | **PASS** |
| 7 | **API** | Telemetry Status Contract | `GET /api/grid/status` returns `frequencyHz` and `voltagePu` | HTTP 200 (`freq = 49.95 Hz`) | **PASS** |
| 8 | **API** | Malformed Payload Validation | `POST /api/predictions` with bad types returns HTTP 400 | HTTP 400 `BadRequest` | **PASS** |
| 9 | **API** | Out-of-Range Frequency (Express) | Complete valid payload with `frequency_hz = 99.0` returns HTTP 400 naming frequency | HTTP 400 (`details.frequency_hz: ["Frequency must be <= 65.0 Hz"]`) | **PASS** |
| 10 | **API** | Out-of-Range Frequency (FastAPI) | Complete valid payload with `frequency = 99.0` returns HTTP 422 naming frequency | HTTP 422 (`loc: ["body", "frequency"]`) | **PASS** |
| 11 | **Integration** | End-to-End Prediction Path | Frontend payload $\rightarrow$ Express Gateway $\rightarrow$ Python ML $\rightarrow$ Persisted Record | HTTP 201 Created (`model_status = active_ml`, `risk_score = 0.585`, `ensemble_agreement = 0.924`) | **PASS** |
| 12 | **Database** | Prediction Retrieval | `GET /api/predictions/:id` retrieves exact saved scenario | HTTP 200 with matching ID | **PASS** |
| 13 | **Database** | Persistence Mode Transparency | Database status surfaces storage mode (`in_memory` vs `postgresql`) | `mode = in_memory, isPostgres = False` | **PASS** |
| 14 | **Database** | Persistence Test Across Restart | Save scenario $\rightarrow$ Restart Express backend $\rightarrow$ Verify mode-consistent retrieval | Backend restarted=True, retrieved HTTP 404 (reset verified for in_memory mode) | **PASS** |
| 15 | **Fallback** | Real ML Offline Resiliency | Stop FastAPI $\rightarrow$ `POST /api/predictions` $\rightarrow$ Assert `risk_level = ML_UNAVAILABLE`, `risk_score = null`, `ensemble_agreement = null` $\rightarrow$ Restart FastAPI | HTTP 201, `risk_level = ML_UNAVAILABLE`, `risk_score = None`, `ensemble_agreement = None`, `FastAPI restarted = True` | **PASS** |
| 16 | **Fallback** | Model Transparency Contract | `GET /api/model/info` returns 7 input features and architecture specs | HTTP 200 OK (`count = 7` inputFeatures) | **PASS** |
| 17 | **RAG** | Grounded Citation Retrieval | Technical query retrieves relevant standards citations | HTTP 200 with 3 source chunks citing IEEE 1547 & NERC PRC | **PASS** |
| 18 | **RAG** | Standards Document Corpus | `GET /api/assistant/documents` returns curated engineering standards | HTTP 200 (`count = 4` standards) | **PASS** |
| 19 | **UI** | Next.js Frontend Server | Port 3000 responds with rendered HTML application bundle | HTTP 200 OK | **PASS** |

---

## 3. Root Cause Analysis & Historical Failure Log

During test execution and test suite updates, root causes and resolutions were tracked:

- **Standardization of `ensemble_agreement` Key**:
  * *Observed*: Legacy references interchangeably used `confidence` and `ensemble_agreement`.
  * *Root Cause*: Early iterations used generic confidence heuristics. As documented in technical specifications, ensemble agreement denotes decision-tree variance consensus (an uncalibrated heuristic, not a frequentist probability).
  * *Resolution*: Standardized test assertions and code contracts to verify and assert `ensemble_agreement`.
- **Standardization of `model_status`**:
  * *Observed*: DDL schema specified `'active_ml'`, model.py returned `'active_ml'`, but intermediate gateway code used `'python_ml_active'`.
  * *Root Cause*: Divergence between schema definitions and gateway service mappings.
  * *Resolution*: Standardized on `active_ml` across code, schema, API responses, and automated test runners.
- **Physical Out-of-Range Boundary Assertions**:
  * *Observed*: Out-of-range checks tested partial payloads without asserting parameter attribution in the error response.
  * *Resolution*: Updated both Express and FastAPI test cases to send complete, valid operational payloads with only `frequency` set to 99.0 Hz, asserting both HTTP status codes (400 and 422) and the explicit naming of `frequency` in the error message payload.
- **Real Service Fallback Verification**:
  * *Observed*: Synthetic mock checks bypassed live process stoppage.
  * *Resolution*: Enhanced test runner to actively stop the running FastAPI process, POST a valid scenario to Express, verify `risk_level == "ML_UNAVAILABLE"`, `risk_score is None`, and `ensemble_agreement is None`, and cleanly restart FastAPI with a verified health check.

---

## 4. Academic Integrity & Verification Disclaimer

All tests recorded in this matrix were executed against synthetic scenarios and mock distributions modeled after IEEE transmission benchmarks. No live utility grid telemetry or operational SCADA connections were employed.
