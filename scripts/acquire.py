"""Download public sources unchanged with response metadata and SHA256."""
from pathlib import Path
import concurrent.futures, csv, hashlib, json, ssl, urllib.request, urllib.error
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/"00_project/acquisition_targets.json"
def download(r):
    path=ROOT/r["path"]
    meta=path.with_suffix(path.suffix+".metadata.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    if meta.exists() and path.exists():
        old=json.loads(meta.read_text())
        if old.get("sha256")==hashlib.sha256(path.read_bytes()).hexdigest(): return old
    if meta.exists():
        old=json.loads(meta.read_text())
        if old.get("status")=="failed": return old
    result={**r,"accessed_at":datetime.now(timezone.utc).isoformat()}
    try:
        req=urllib.request.Request(r["url"],headers={"User-Agent":"HistoricalResearch/2.0 (academic source preservation)"})
        with urllib.request.urlopen(req,timeout=40) as resp:
            raw=resp.read()
            result.update(http_status=resp.status,final_url=resp.url,content_type=resp.headers.get("Content-Type",""),
                          size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),status="acquired")
            path.write_bytes(raw)
            if r.get("expected")=="pdf" and not raw.startswith(b"%PDF"):
                result["status"]="wrong_format_response_preserved"
            if r.get("expected")=="zip" and not raw.startswith(b"PK"):
                result["status"]="wrong_format_response_preserved"
            if r.get("expected") in ("dta","xlsx","xls") and b"<html" in raw[:500].lower():
                result["status"]="wrong_format_response_preserved"
    except Exception as e:
        result.update(status="failed",error=f"{type(e).__name__}: {e}")
    meta.write_text(json.dumps(result,indent=2,ensure_ascii=False))
    return result

if __name__=="__main__":
    targets=json.loads(CAT.read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(download,targets))
    (ROOT/"02_source_registry/acquisition_log.json").write_text(json.dumps(results,indent=2,ensure_ascii=False))
    print(json.dumps([{"id":r["source_id"],"status":r["status"],"bytes":r.get("size_bytes"),
                      "error":r.get("error")} for r in results],indent=2))
