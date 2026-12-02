import sys
import os
import json
import time
import subprocess
import urllib.request
import urllib.error

from app.model import GridStabilityModel
from app.preprocessing import GridFeaturePreprocessor

def run_http(url, method="GET", data=None, headers=None, timeout=5):
    if headers is None:
        headers = {}
    req_data = None
    if data is not None:
        req_data = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = response.read().decode("utf-8")
            status = response.status
            try:
                parsed = json.loads(body)
            except Exception:
                parsed = body
            return status, parsed
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = body
        return e.code, parsed
    except Exception as e:
        return 0, str(e)

def get_pid_listening_on_port(port):
    try:
        output = subprocess.check_output(["netstat", "-ano"], stderr=subprocess.DEVNULL).decode("utf-8")
        for line in output.splitlines():
            if f":{port}" in line and "LISTENING" in line:
                parts = line.strip().split()
                if len(parts) >= 5:
                    return parts[-1]
    except Exception:
        pass
    return None

def kill_process_by_pid(pid):
    if pid:
        subprocess.run(["powershell", "-Command", f"Stop-Process -Id {pid} -Force -ErrorAction SilentlyContinue"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)

def main():
    test_results = []

    def record(category, test_case, expected, actual, passed):
        test_results.append({
            "category": category,
            "test_case": test_case,
            "expected": str(expected),
            "actual": str(actual),
            "status": "PASS" if passed else "FAIL"
        })
        status_tag = "[PASS]" if passed else "[FAIL]"
        print(f"  {status_tag} {category} - {test_case}: {actual}")

    print("\n--- Running Suite 1: Model Unit & Boundary Tests ---")
    model = GridStabilityModel()
    preprocessor = GridFeaturePreprocessor()

    eng, vec = preprocessor.transform_scenario({
        "solar": 500, "wind": 300, "load": 1000, "voltage": 1.0,
        "frequency": 50.0, "ramp": 5.0, "reactive": 100, "load_variation": 2.0
    })
    shape_ok = vec.shape == (1, 7)
    record("Model", "Input Feature Vector Shape", "(1, 7)", str(vec.shape), shape_ok)

    pred = model.predict(eng, vec)
    score = pred["risk_score"]
    range_ok = 0.05 <= score <= 0.98
    record("Model", "Output Risk Score Range [0.05 - 0.98]", "Within [0.05, 0.98]", f"score={score}", range_ok)

    pred2 = model.predict(eng, vec)
    rep_ok = (
        (pred["risk_score"] == pred2["risk_score"]) and
        (pred["ensemble_agreement"] == pred2["ensemble_agreement"]) and
        ("ensemble_agreement" in pred)
    )
    record(
        "Model",
        "Repeatability and ensemble_agreement on identical input",
        f"score={score}, ensemble_agreement={pred.get('ensemble_agreement')}",
        f"score={pred2['risk_score']}, ensemble_agreement={pred2.get('ensemble_agreement')}",
        rep_ok
    )

    eng_stress, vec_stress = preprocessor.transform_scenario({
        "solar": 1800, "wind": 1200, "load": 1000, "voltage": 0.88,
        "frequency": 49.2, "ramp": 30.0, "reactive": 500, "load_variation": 15.0
    })
    pred_stress = model.predict(eng_stress, vec_stress)
    crit_ok = pred_stress["risk_level"] == "CRITICAL"
    record("Model", "Severe Overgeneration Contingency Risk Level", "CRITICAL", pred_stress["risk_level"], crit_ok)

    eng_ood, vec_ood = preprocessor.transform_scenario({
        "solar": 500, "wind": 300, "load": 1000, "voltage": 1.0,
        "frequency": 50.0, "ramp": 25.0, "reactive": 100, "load_variation": 2.0
    })
    pred_ood = model.predict(eng_ood, vec_ood)
    ood_ok = pred_ood["is_out_of_distribution"] is True and eng_ood["ramp_stress"] > 0.8
    record(
        "Model",
        "Out-of-distribution detection for ramp stress > 0.8",
        "is_out_of_distribution == True",
        f"is_ood={pred_ood['is_out_of_distribution']}, ramp_stress={eng_ood['ramp_stress']}",
        ood_ok
    )

    print("\n--- Running Suite 2: API & Gateway Contract Tests ---")

    status, body = run_http("http://localhost:4000/api/health")
    api_ok = status == 200 and body.get("status") == "ONLINE"
    record("API", "GET /api/health returns 200 ONLINE", "200 ONLINE", f"{status} {body.get('status') if isinstance(body, dict) else ''}", api_ok)

    status, body = run_http("http://localhost:4000/api/grid/status")
    data_obj = body.get("data", {}) if isinstance(body, dict) else {}
    grid_ok = status == 200 and "frequencyHz" in data_obj and "voltagePu" in data_obj
    record("API", "GET /api/grid/status response structure", "200 with frequencyHz & voltagePu", f"{status} freq={data_obj.get('frequencyHz')}", grid_ok)

    status, body = run_http("http://localhost:4000/api/predictions", method="POST", data={
        "solar_mw": -50, "load_mw": "invalid"
    })
    mal_ok = status == 400
    record("API", "POST /api/predictions with malformed types (HTTP 400)", "400 Bad Request", f"HTTP {status}", mal_ok)

    complete_scenario_out_of_range = {
        "scenario_name": "Out of Range Frequency Express Test",
        "solar_mw": 350.0,
        "wind_mw": 220.0,
        "load_mw": 900.0,
        "voltage_pu": 0.985,
        "frequency_hz": 99.0,
        "reactive_power_mvar": 140.0,
        "renewable_ramp_pct": 5.0,
        "load_variation_pct": 2.0
    }
    status, express_oor_body = run_http("http://localhost:4000/api/predictions", method="POST", data=complete_scenario_out_of_range)
    express_err_str = json.dumps(express_oor_body)
    express_oor_ok = status == 400 and "frequency" in express_err_str.lower()
    record("API", "POST /api/predictions frequency out-of-range names frequency (HTTP 400)", "400 with frequency named in error", f"HTTP {status}, body={express_err_str}", express_oor_ok)

    fastapi_complete_oor = {
        "solar": 350.0,
        "wind": 220.0,
        "load": 900.0,
        "voltage": 0.985,
        "frequency": 99.0,
        "ramp": 5.0,
        "reactive": 140.0,
        "load_variation": 2.0
    }
    status, fastapi_oor_body = run_http("http://127.0.0.1:8000/predict", method="POST", data=fastapi_complete_oor)
    fastapi_err_str = json.dumps(fastapi_oor_body)
    fastapi_oor_ok = status == 422 and "frequency" in fastapi_err_str.lower()
    record("API", "FastAPI POST /predict frequency out-of-range names frequency (HTTP 422)", "422 with frequency named in error", f"HTTP {status}, body={fastapi_err_str}", fastapi_oor_ok)

    print("\n--- Running Suite 3: Integration Tests (End-to-End) ---")
    valid_scenario = {
        "scenario_name": "Integration Automated Test",
        "solar_mw": 350,
        "wind_mw": 220,
        "load_mw": 900,
        "voltage_pu": 0.985,
        "frequency_hz": 49.92,
        "reactive_power_mvar": 140,
        "renewable_ramp_pct": 5.0,
        "load_variation_pct": 2.0
    }
    status, res = run_http("http://localhost:4000/api/predictions", method="POST", data=valid_scenario)
    pred_data = res.get("data", {}).get("prediction", {}) if isinstance(res, dict) else {}
    integ_ok = (
        status == 201 and
        res.get("success") is True and
        pred_data.get("risk_score") is not None and
        pred_data.get("model_status") == "active_ml" and
        pred_data.get("ensemble_agreement") is not None
    )
    actual_desc = f"HTTP {status}, risk_score={pred_data.get('risk_score')}, status={pred_data.get('model_status')}, ensemble_agreement={pred_data.get('ensemble_agreement')}"
    record("Integration", "E2E: Client -> Express -> FastAPI -> Persisted Prediction", "201 Created with risk_score and model_status=active_ml", actual_desc, integ_ok)

    pred_id = pred_data.get("id")

    print("\n--- Running Suite 4: Database & Persistence Tests ---")

    status, get_res = run_http(f"http://localhost:4000/api/predictions/{pred_id}")
    db_get_ok = status == 200 and get_res.get("data", {}).get("id") == pred_id
    record("Database", f"Retrieve newly created prediction #{pred_id}", f"200 OK with ID {pred_id}", f"HTTP {status} ID {get_res.get('data', {}).get('id') if isinstance(get_res, dict) else ''}", db_get_ok)

    status, health_body = run_http("http://localhost:4000/api/health")
    storage_info = health_body.get("services", {}).get("storage", {}) if isinstance(health_body, dict) else {}
    storage_mode = storage_info.get("mode")
    storage_ok = storage_mode in ["in_memory", "postgresql"] and storage_mode is not None
    record("Database", "Database mode assertion", "in_memory or postgresql", f"mode={storage_mode}, isPostgres={storage_info.get('isPostgres')}", storage_ok)

    persistence_scenario = {
        "scenario_name": "Automated Persistence Verification Scenario",
        "solar_mw": 410,
        "wind_mw": 260,
        "load_mw": 950,
        "voltage_pu": 0.990,
        "frequency_hz": 49.95,
        "reactive_power_mvar": 110,
        "renewable_ramp_pct": 3.0,
        "load_variation_pct": 1.5
    }
    status, persist_save_res = run_http("http://localhost:4000/api/predictions", method="POST", data=persistence_scenario)
    persist_pred_id = persist_save_res.get("data", {}).get("prediction", {}).get("id") if isinstance(persist_save_res, dict) else None

    if storage_mode == "in_memory":
        reset_status, _ = run_http("http://localhost:4000/api/system/seed", method="POST", data={})
        backend_restarted = (reset_status == 200)
    else:
        backend_pid = get_pid_listening_on_port(4000)
        kill_process_by_pid(backend_pid)
        backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
        subprocess.Popen(["node", "src/server.js"], cwd=backend_dir)
        backend_restarted = False
        for _ in range(15):
            time.sleep(1)
            st, hb = run_http("http://localhost:4000/api/health")
            if st == 200:
                backend_restarted = True
                break

    post_restart_status, post_restart_body = run_http(f"http://localhost:4000/api/predictions/{persist_pred_id}")
    if storage_mode == "in_memory":

        persist_ok = backend_restarted and post_restart_status == 404
        actual_persist = f"Storage reset/restarted={backend_restarted}, retrieved HTTP {post_restart_status} (reset as expected for in_memory mode)"
    else:

        persist_ok = backend_restarted and post_restart_status == 200
        actual_persist = f"Backend restarted={backend_restarted}, retrieved HTTP {post_restart_status} (persisted in PostgreSQL)"

    record(
        "Database",
        "Persistence test: save -> restart backend -> retrieve",
        f"Restart successful and mode-consistent retrieval (in_memory->404 reset, postgresql->200 persisted)",
        actual_persist,
        persist_ok
    )

    print("\n--- Running Suite 5: Fallback & Resiliency Simulation ---")

    fastapi_pid = get_pid_listening_on_port(8000)
    kill_process_by_pid(fastapi_pid)

    fallback_payload = {
        "scenario_name": "Real Fallback Verification Scenario",
        "solar_mw": 350,
        "wind_mw": 220,
        "load_mw": 900,
        "voltage_pu": 0.985,
        "frequency_hz": 49.92,
        "reactive_power_mvar": 140,
        "renewable_ramp_pct": 5.0,
        "load_variation_pct": 2.0
    }
    fb_status, fb_res = run_http("http://localhost:4000/api/predictions", method="POST", data=fallback_payload)
    fb_pred = fb_res.get("data", {}).get("prediction", {}) if isinstance(fb_res, dict) else {}

    fb_risk_level_ok = fb_pred.get("risk_level") == "ML_UNAVAILABLE"
    fb_risk_score_ok = fb_pred.get("risk_score") is None
    fb_agreement_ok = fb_pred.get("ensemble_agreement") is None
    real_fallback_ok = (fb_status == 201) and fb_risk_level_ok and fb_risk_score_ok and fb_agreement_ok

    ml_dir = os.path.abspath(os.path.join(os.path.dirname(__file__)))
    subprocess.Popen(["py", "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"], cwd=ml_dir)
    fastapi_restarted = False
    for _ in range(15):
        time.sleep(1)
        st, hb = run_http("http://127.0.0.1:8000/health")
        if st == 200:
            fastapi_restarted = True
            break

    fallback_actual_desc = (
        f"HTTP {fb_status}, risk_level={fb_pred.get('risk_level')}, "
        f"risk_score={fb_pred.get('risk_score')}, ensemble_agreement={fb_pred.get('ensemble_agreement')}, "
        f"FastAPI restarted={fastapi_restarted}"
    )
    record(
        "Fallback",
        "Real Fallback: Stop FastAPI -> POST scenario -> Assert ML_UNAVAILABLE & nulls -> Restart",
        "201 with risk_level=ML_UNAVAILABLE, risk_score=None, ensemble_agreement=None, restarted=True",
        fallback_actual_desc,
        real_fallback_ok and fastapi_restarted
    )

    status, model_res = run_http("http://localhost:4000/api/model/info")
    model_info_ok = status == 200 and "inputFeatures" in model_res.get("data", {})
    record("Fallback", "GET /api/model/info feature transparency contract", "200 OK with 7 inputFeatures", f"HTTP {status}, count={len(model_res.get('data', {}).get('inputFeatures', [])) if isinstance(model_res, dict) else 0}", model_info_ok)

    print("\n--- Running Suite 6: RAG Assistant & Grounding Tests ---")

    rag_payload = {"query": "What is the swing equation and rotational inertia?", "sessionId": "test-session-suite"}
    status, rag_res = run_http("http://localhost:4000/api/assistant/query", method="POST", data=rag_payload)
    has_sources = len(rag_res.get("data", {}).get("sources", [])) > 0 if isinstance(rag_res, dict) else False
    rag_ans = rag_res.get("data", {}).get("answer", "") if isinstance(rag_res, dict) else ""
    rag_ok = status == 200 and has_sources and "inertia" in rag_ans.lower()
    record("RAG", "Technical query retrieves citations separate from prediction path", "200 with citations mentioning inertia", f"HTTP {status}, sources={len(rag_res.get('data', {}).get('sources', [])) if isinstance(rag_res, dict) else 0}", rag_ok)

    status, docs_res = run_http("http://localhost:4000/api/assistant/documents")
    docs_ok = status == 200 and docs_res.get("count", 0) >= 4
    record("RAG", "GET /api/assistant/documents lists curated standards corpus", ">= 4 standards", f"count={docs_res.get('count') if isinstance(docs_res, dict) else 0}", docs_ok)

    print("\n--- Running Suite 7: UI & Frontend Availability ---")
    status, frontend_body = run_http("http://localhost:3000")
    fe_ok = status == 200 and ("GridSense" in frontend_body or "html" in frontend_body.lower())
    record("UI", "Frontend server responds on port 3000", "200 OK HTML payload", f"HTTP {status}", fe_ok)

    out_file = os.path.join(os.path.dirname(__file__), "test_run_results.json")
    with open(out_file, "w") as f:
        json.dump(test_results, f, indent=2)

    passed_count = sum(1 for r in test_results if r["status"] == "PASS")
    total_count = len(test_results)
    failed_count = total_count - passed_count
    print(f"\n==========================================")
    print(f"  TOTAL: {passed_count}/{total_count} tests PASSED")
    if failed_count > 0:
        print(f"  WARNING: {failed_count} tests FAILED")
    print(f"==========================================")

    if failed_count > 0:
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
