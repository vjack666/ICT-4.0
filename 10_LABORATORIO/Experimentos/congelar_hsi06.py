"""HSI-06: freeze a development candidate; no function opens any holdout."""
import argparse
import json
from pathlib import Path
import subprocess

from preparar_revision_c2 import digest, encode, freeze

FILES=(
    "10_LABORATORIO/Experimentos/fractal_estructural.py",
    "10_LABORATORIO/Experimentos/estructura_reapertura_lab.py",
    "10_LABORATORIO/Experimentos/evidencia_cruce_hsi.py",
    "10_LABORATORIO/Experimentos/memoria_jerarquica_hsi.py",
    "10_LABORATORIO/Experimentos/revision_ciega_hsi04.py",
    "10_LABORATORIO/Experimentos/replay_paridad_hsi05.py",
    "10_LABORATORIO/Experimentos/probar_replay_hsi05.py",
    "10_LABORATORIO/Experimentos/congelar_hsi06.py",
)


def candidate(c2, shadow, review, parity, browser):
    c2sum=c2["sqlite_sha256"]
    if (any(x.get("entry_authorized") is not False for x in (c2,shadow,parity))
        or shadow["opened_oos"] or parity["opened_oos"]
        or not c2sum==shadow["baseline_sha256"]==parity["producer_sha256"]
        or set(c2["scales"])!={"D1","H4","H1","M15"}
        or shadow["development_year"]!=2025
        or len(review["case_ids"])!=84 or len(review["daily_ids"])!=259):
        raise ValueError("Bad development lineage or scope.")
    n=sum(x["cuts"] for x in parity["frames"].values())
    if (browser.get("cuts")!=n or not browser.get("offline_browser")
            or browser.get("rendered_html_sha256")!=parity["replay_html_sha256"]):
        raise ValueError("Browser proof is missing or covers a different number of cuts.")
    return {"schema":"ict4.hsi06_candidate/1","status":"DEVELOPMENT_FROZEN_HOLDOUT_BLOCKED",
            "entry_authorized":False,"opened_oos":False,"allow_holdout":False,
            "context_year":2024,"evaluation_year":2025,"sealed_c2_sha256":c2sum,
            "scales":c2["scales"],"internal_ratio":shadow["internal_ratio_frozen_for_experiment"],
            "shadow_stream_sha256":{k:v["journal_sha256"] for k,v in shadow["frames"].items()},
            "chart_replay_sha256":parity["replay_html_sha256"],"blind_pack_sha256":review["pack_sha256"],
            "criteria":{"future_records":0,"modified_baseline":0,"engine_chart_replay_mismatches":0,
                        "minimum_cuts_or_bias_coverage_target":None,
                        "compare_to_frozen_c2":["opposite external directions","missed external confirmations",
                         "indeterminate and missing evidence","warning to confirmed reversal latency",
                         "coverage by regime, not a quality target"],
                        "must_not_claim_improvement_without_independent_causal_labels":True},
            "pending":["independent blind judgments for 84 cases and 259 daily closures",
                       "documented unseen window, provenance and access history",
                       "signed comparison protocol and review before reading reserve"],
            "holdout_window":None,"browser_verified_cuts":n}


def run(repo,ref,paths,out):
    # Only explicit development receipts and tracked source bytes are read.
    from hashlib import sha256
    c2,shadow,review,parity,browser=[json.loads(p.read_bytes()) for p in paths]
    x=candidate(c2,shadow,review,parity,browser)
    def git(*args):
        return subprocess.check_output(["git","-C",str(repo),*args])
    commit=git("rev-parse","--verify",ref+"^{commit}").decode().strip()
    x["source_commit"]=commit
    x["source_sha256"]={p:sha256(git("show",commit+":"+p)).hexdigest() for p in FILES}
    x["development_receipt_sha256"]={k:digest(p) for k,p in
            zip(("sealed_C2","shadow","review_manifest","render_parity","browser"),paths,strict=True)}
    # Public-safe aggregate: no series, prices, reviewer IDs or local paths.
    freeze(out,encode(x)+b"\n")
    return x


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo",type=Path)
    p.add_argument("ref")
    p.add_argument("output",type=Path)
    p.add_argument("receipts",nargs=5,type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.repo.resolve(),a.ref,[x.resolve() for x in a.receipts],a.output.resolve()),indent=2))
