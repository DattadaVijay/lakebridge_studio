import os
import json
import subprocess
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Lakebridge Engine API")

INPUT_DIR  = Path("/workspace/input")
OUTPUT_DIR = Path("/workspace/output")

for d in [INPUT_DIR, OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

SWITCH_CONFIG  = "/root/.databricks/labs/lakebridge/state/venv/lib/python3.12/site-packages/databricks/labs/switch/lsp/config.yml"
SWITCH_OUTPUT  = "/Volumes/lakebridge/studio/output"
SWITCH_MODEL   = "databricks-meta-llama-3-3-70b-instruct"


class TranspileRequest(BaseModel):
    engine:         str
    source_dialect: str


def run_cmd(cmd: str, env: dict = None):
    result = subprocess.run(
        cmd, shell=True, capture_output=True, text=True, env=env
    )
    return result.stdout, result.stderr, result.returncode


def get_env():
    env = os.environ.copy()
    for k in ["DATABRICKS_TOKEN_AUDIENCE", "DATABRICKS_ACCOUNT_ID",
              "DATABRICKS_WORKSPACE_ID"]:
        env.pop(k, None)
    return env


def patch_sdk():
    for venv in [
        "/root/.databricks/labs/lakebridge/state/venv/lib/python3.12/site-packages/databricks/sdk/config.py",
    ]:
        p = Path(venv)
        if p.exists():
            content = p.read_text()
            if "patched: skip multi-auth" not in content:
                content = content.replace(
                    'raise ValueError(f"validate: more than one authorization method configured: {names}")',
                    'pass  # patched: skip multi-auth'
                )
                p.write_text(content)


def lakebridge_installed():
    return Path("/root/.databricks/labs/lakebridge").exists()


def patch_switch_config():
    """Set the model endpoint in switch_config.yml."""
    cfg = Path("/root/.databricks/labs/lakebridge/state/venv/lib/python3.12/site-packages/databricks/labs/switch/resources/switch_config.yml")
    if cfg.exists():
        content = cfg.read_text()
        if "endpoint_name:" not in content or "databricks-meta-llama" not in content:
            content = content.replace(
                "endpoint_name:",
                "endpoint_name: " + SWITCH_MODEL + " #"
            )
            cfg.write_text(content)


@app.get("/health")
def health():
    return {"status": "ok", "lakebridge_installed": lakebridge_installed()}


@app.post("/upload-content")
def upload_content(payload: dict):
    dest = INPUT_DIR / payload["filename"]
    dest.write_text(payload["content"])
    return {"filename": payload["filename"]}


@app.delete("/input/clear")
def clear_input():
    for f in INPUT_DIR.glob("*.sql"):
        f.unlink()
    return {"cleared": True}


@app.get("/input/files")
def list_input_files():
    return {"files": [f.name for f in INPUT_DIR.glob("*.sql")]}


@app.get("/input/{filename}")
def get_input(filename: str):
    path = INPUT_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return {"filename": filename, "content": path.read_text()}


@app.post("/analyze")
def analyze(payload: dict):
    if not lakebridge_installed():
        raise HTTPException(status_code=400, detail="Lakebridge not installed.")

    patch_sdk()
    env = get_env()

    report_path = OUTPUT_DIR / "analysis_report.json"

    cmd = (
        f'databricks labs lakebridge analyze '
        f'--source-directory {INPUT_DIR} '
        f'--source-tech "MS SQL Server" '
        f'--report-file {OUTPUT_DIR}/analysis_report.xlsx '
        f'--generate-json true'
    )

    stdout, stderr, rc = run_cmd(cmd, env=env)

    if not report_path.exists():
        raise HTTPException(status_code=500, detail=f"Analysis failed: {stderr}")

    with open(report_path) as f:
        analysis = json.load(f)

    return {"status": "ok", "analysis": analysis}


@app.post("/transpile")
def transpile(req: TranspileRequest):
    if not lakebridge_installed():
        raise HTTPException(status_code=400, detail="Lakebridge not installed.")

    patch_sdk()
    env = get_env()

    engine_configs = {
        "bladebridge": "/root/.databricks/labs/remorph-transpilers/bladebridge/lib/config.yml",
        "morpheus":    "/root/.databricks/labs/remorph-transpilers/databricks-morph-plugin/lib/config.yml",
        "switch":      SWITCH_CONFIG,
    }

    if req.engine not in engine_configs:
        raise HTTPException(status_code=400, detail=f"Unknown engine: {req.engine}")

    if req.engine == "switch":
        output_dir = OUTPUT_DIR / "switch"
        output_dir.mkdir(parents=True, exist_ok=True)
        cmd = (
            f"databricks labs lakebridge llm-transpile "
            f"--input-source {INPUT_DIR} "
            f"--output-ws-folder /Workspace/Users/dattada.vijay@gmail.com/lakebridge_output "
            f"--source-dialect {req.source_dialect} "
            f"--catalog-name lakebridge "
            f"--schema-name studio "
            f"--volume output "
            f"--foundation-model databricks-meta-llama-3-3-70b-instruct "
            f"--accept-terms true"
        )
    else:
        output_dir = OUTPUT_DIR / req.engine
        output_dir.mkdir(parents=True, exist_ok=True)
        cmd = (
            f"databricks labs lakebridge transpile "
            f"--transpiler-config-path {engine_configs[req.engine]} "
            f"--input-source {INPUT_DIR} "
            f"--source-dialect {req.source_dialect} "
            f"--output-folder {output_dir} "
            f"--skip-validation true"
        )

    stdout, stderr, rc = run_cmd(cmd, env=env)

    # Read output files
    files = {}
    if req.engine == "switch":
        return {
            "status": "ok" if rc == 0 else "error",
            "stdout": stdout,
            "stderr": stderr,
            "files":  {},
            "message": "Switch output written to /Workspace/Users/dattada.vijay@gmail.com/lakebridge_output in your Databricks workspace."
        }
    else:
        for f in output_dir.glob("*.sql"):
            files[f.name] = f.read_text()

    return {
        "status": "ok" if rc == 0 else "error",
        "stdout": stdout,
        "stderr": stderr,
        "files":  files
    }