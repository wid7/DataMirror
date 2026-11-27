"""Transform MobSF's declared permissions into user-facing data."""

import json
from pathlib import Path

from .trackers import normalize_trackers


CATALOG = json.loads((Path(__file__).parent / "catalog.json").read_text(encoding="utf-8"))
PREFIX = "android.permission."


def normalize_permission(name: str) -> dict:
    # Full names (e.g. com.google.android.gms.permission.AD_ID) are matched first,
    # then android.permission.* names by their short key (e.g. CAMERA).
    entry = CATALOG.get(name)
    if entry is None and name.startswith(PREFIX):
        entry = CATALOG.get(name.removeprefix(PREFIX))
    if entry:
        return {"name": name, **entry, "known": True}
    key = name.removeprefix(PREFIX)
    return {
        "name": name,
        "category": "기타·미분류",
        "title": key.replace("_", " ") if name.startswith(PREFIX) else name,
        "description": "이 권한의 쉬운 설명은 아직 등록되지 않았습니다. 원래 권한명을 확인하세요.",
        "known": False,
    }


def normalize_report(report: dict, file_name: str, scan_hash: str) -> dict:
    """MobSF's permissions may be a mapping or a list across versions."""
    raw = report.get("permissions")
    if isinstance(raw, dict):
        names = raw.keys()
    elif isinstance(raw, list):
        names = (item if isinstance(item, str) else item.get("name") for item in raw if isinstance(item, (str, dict)))
    else:
        raise ValueError("MobSF 결과에 권한 목록이 없습니다.")

    permissions = [normalize_permission(name) for name in sorted({name for name in names if isinstance(name, str) and name})]
    return {
        "id": scan_hash,
        "fileName": file_name,
        "appName": report.get("app_name") or file_name,
        "packageName": report.get("package_name") or "",
        "permissions": permissions,
        "trackers": normalize_trackers(report),
        "source": "mobsf",
    }


def compare_reports(left: dict, right: dict) -> dict:
    left_names = {permission["name"] for permission in left["permissions"]}
    right_names = {permission["name"] for permission in right["permissions"]}
    return {
        "common": sorted(left_names & right_names),
        "leftOnly": sorted(left_names - right_names),
        "rightOnly": sorted(right_names - left_names),
    }
