"""Read-only historical A12U stage input diagnostic, no build or download.
Project-authored, repository source terms. Presence-only is NOT verified.
"""
import argparse
import hashlib
import json
from pathlib import Path

def main():
    manifest=json.loads(Path(__file__).with_name("stage_inputs.json").read_text(encoding="utf-8"))
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage",choices=manifest["stages"],required=True)
    parser.add_argument("--work",type=Path,required=True,help="local root expected by the historical stage")
    args=parser.parse_args()
    stage=manifest["stages"][args.stage]
    results=[]
    for row in stage["inputs"]:
        p=args.work/row["path"]
        if not p.is_file(): state="MISSING"
        elif ("size" in row and p.stat().st_size!=row["size"]) or p.stat().st_size<row.get("min_size",0):
            state="FAIL_LENGTH"
        elif "sha256" in row:
            with p.open("rb") as f: actual=hashlib.file_digest(f,"sha256").hexdigest()
            state="PASS" if actual==row["sha256"] else "FAIL_SHA256"
        elif "prefix_sha256" in row:
            with p.open("rb") as f: actual=hashlib.sha256(f.read(row["prefix_size"])).hexdigest()
            state="PASS_PREFIX_ONLY" if actual==row["prefix_sha256"] else "FAIL_PREFIX"
        else: state="PRESENT_NOT_VERIFIED"
        results.append({"path":row["path"],"status":state,"note":row.get("note")})
    report={"stage":args.stage,"source":stage["source"],"inputs":results,
            "expected_historical_output_sha256":stage["output_sha256"],
            "result":"NO-GO" if any(r["status"] in ("MISSING","FAIL_LENGTH","FAIL_SHA256","FAIL_PREFIX") for r in results) else "PREFLIGHT_ONLY_NOT_BUILD_PASS"}
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
