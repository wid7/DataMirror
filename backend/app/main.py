"""DataMirror API. The MobSF key never reaches the browser."""

import io
import os
import zipfile
from pathlib import Path

import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .permissions import compare_reports, normalize_report


app = FastAPI(title="DataMirror API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"chrome-extension://[a-p]{32}",
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class CompareRequest(BaseModel):
    left: dict
    right: dict


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "mobsfConfigured": bool(os.getenv("MOBSF_API_KEY"))}


@app.post("/api/compare")
def compare(payload: CompareRequest) -> dict:
    try:
        return compare_reports(payload.left, payload.right)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="비교할 분석 결과 형식이 올바르지 않습니다.") from exc


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...)) -> dict:
    file_name = Path(file.filename or "").name
    if not file_name.lower().endswith(".apk"):
        raise HTTPException(status_code=400, detail="APK 파일만 업로드할 수 있습니다.")

    max_bytes = int(os.getenv("MAX_APK_MB", "50")) * 1024 * 1024
    data = await file.read(max_bytes + 1)
    await file.close()
    if not data or len(data) > max_bytes:
        raise HTTPException(status_code=413, detail="파일이 비어 있거나 허용 크기를 초과했습니다.")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if "AndroidManifest.xml" not in archive.namelist():
                raise ValueError("missing manifest")
    except (zipfile.BadZipFile, ValueError) as exc:
        raise HTTPException(status_code=400, detail="유효한 APK 파일이 아닙니다.") from exc

    api_key = os.getenv("MOBSF_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="MobSF API 키가 설정되지 않았습니다.")
    mobsf_url = os.getenv("MOBSF_URL", "http://127.0.0.1:8000").rstrip("/")
    headers = {"Authorization": api_key}

    try:
        async with httpx.AsyncClient(base_url=mobsf_url, headers=headers, timeout=300.0) as client:
            upload = await client.post("/api/v1/upload", files={"file": (file_name, data, "application/vnd.android.package-archive")})
            upload.raise_for_status()
            upload_data = upload.json()
            scan_hash = upload_data.get("hash")
            if not scan_hash:
                raise ValueError("MobSF 업로드 응답에 분석 ID가 없습니다.")
            scan = await client.post("/api/v1/scan", data={"hash": scan_hash})
            scan.raise_for_status()
            report = scan.json()
            if "permissions" not in report:
                result = await client.post("/api/v1/report_json", data={"hash": scan_hash})
                result.raise_for_status()
                report = result.json()
            return normalize_report(report, file_name, scan_hash)
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=f"MobSF 분석에 실패했습니다: {str(exc)[:180]}") from exc
