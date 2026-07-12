from __future__ import annotations

import json
import os
from pathlib import Path

import requests
import streamlit as st


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
SAMPLE_PATH = Path("data/sample_drift_events.json")

st.set_page_config(page_title="Terraform Security Drift", layout="wide")
st.title("Terraform Security Drift Self-Healing Framework")
st.caption("Policy-driven, risk-aware, and dry-run by default")

col1, col2, col3 = st.columns(3)
try:
    metrics = requests.get(f"{API_URL}/metrics", timeout=3).json()
    col1.metric("Processed events", metrics.get("total_events", 0))
    col2.metric("Average risk score", metrics.get("average_risk_score", 0))
    col3.metric(
        "Pending approvals",
        metrics.get("by_decision", {}).get("require_approval", 0),
    )
except requests.RequestException:
    st.warning("API is not reachable. Start it with: uvicorn app.api:app --reload")

st.subheader("Run a sample drift event")
samples = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))
labels = {f"{item['policy_hint']} — {item['drift_type']}": item for item in samples}
selected_label = st.selectbox("Scenario", list(labels))
approved = st.checkbox("Record human approval", value=False)

if st.button("Process selected event", type="primary"):
    try:
        response = requests.post(
            f"{API_URL}/events/process",
            json={"event": labels[selected_label], "approved": approved},
            timeout=10,
        )
        response.raise_for_status()
        result = response.json()
        st.success(result["remediation"]["message"])
        left, right = st.columns(2)
        left.json(result["policy"])
        right.json(result["risk"])
        st.json(result["remediation"])
    except requests.RequestException as exc:
        st.error(f"Could not process event: {exc}")

st.subheader("Recent audit events")
try:
    rows = requests.get(f"{API_URL}/audit?limit=100", timeout=3).json()
    st.dataframe(rows, use_container_width=True)
except requests.RequestException:
    st.info("Audit data will appear after the API is running.")
