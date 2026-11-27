"""Turn MobSF's tracker results into plain Korean for users.

MobSF matches the app's code against the Exodus Privacy tracker list.
A match only means the tracker's code is inside the app. It does not
prove the tracker runs or what data it sends.
"""

# Exodus Privacy category names -> Korean labels shown on screen.
CATEGORY_KO = {
    "Advertisement": "광고",
    "Analytics": "사용 통계",
    "Crash reporting": "오류 보고",
    "Identification": "사용자 식별",
    "Location": "위치 활용",
    "Profiling": "성향 분석",
}


def _split_categories(raw) -> list[str]:
    """MobSF gives categories as "A, B" text; accept a list too."""
    if isinstance(raw, list):
        parts = raw
    elif isinstance(raw, str):
        parts = raw.split(",")
    else:
        return []
    labels = []
    for part in parts:
        if not isinstance(part, str) or not part.strip():
            continue
        label = CATEGORY_KO.get(part.strip(), part.strip())
        if label not in labels:
            labels.append(label)
    return labels


def normalize_trackers(report: dict) -> list[dict] | None:
    """Return trackers found by MobSF.

    None  -> MobSF gave no tracker information (show "정보 없음").
    []    -> MobSF checked and found no known tracker.
    """
    raw = report.get("trackers")
    if isinstance(raw, dict):
        items = raw.get("trackers")
    elif isinstance(raw, list):
        items = raw
    else:
        return None
    if not isinstance(items, list):
        return None

    found: dict[str, dict] = {}
    for item in items:
        if isinstance(item, str):
            name, categories, url = item, [], ""
        elif isinstance(item, dict):
            name = item.get("name")
            categories = _split_categories(item.get("categories"))
            url = item.get("url") if isinstance(item.get("url"), str) else ""
        else:
            continue
        if not isinstance(name, str) or not name.strip():
            continue
        # Only keep https links so a strange value can't become a script link.
        safe_url = url if url.startswith("https://") else ""
        found.setdefault(name.strip(), {"name": name.strip(), "categories": categories, "url": safe_url})

    return sorted(found.values(), key=lambda tracker: tracker["name"].lower())
