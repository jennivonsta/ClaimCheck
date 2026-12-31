"""Generate a standalone HTML copy with precomputed API responses."""
import json
from pathlib import Path
from app import report, ROOT

page = (ROOT / "index.html").read_text(encoding="utf-8")
snapshots = {key: report(key) for key in ("all", "A", "B")}
page = page.replace("<script>", "<script>\nconst snapshots=" +
                    json.dumps(snapshots).replace("<", r"\u003c") + ";")
page = page.replace("SYNTHETIC DATA", "OFFLINE DEMO · SYNTHETIC DATA")
page = page.replace("const response=await fetch(url);", """
 const response={ok:true,json:async()=>snapshots[byId('plan').value]};""")
page = page.replace("byId('json').href=url;", """
 byId('json').href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],
 {type:'application/json'}));""")
(ROOT / "ClaimCheck.html").write_text(page, encoding="utf-8")
