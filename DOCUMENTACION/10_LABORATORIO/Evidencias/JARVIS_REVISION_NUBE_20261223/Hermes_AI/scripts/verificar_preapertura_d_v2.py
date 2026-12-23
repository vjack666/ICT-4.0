"""Read-only D preflight: project existing H4 relations at the event cut."""
import argparse, collections as C, hashlib, json, pathlib, sqlite3

START, STOP = 1704067200, 1767225600  # development-only 2024–2025, broker epoch
REL = ("h4_target","h4_leg","h4_crossing_candle","h4_previous_authority","h4_previous_protection",
       "h4_reference_protection","h4_new_protection")
CORE = {"h4_target","h4_leg","h4_crossing_candle"}

def classify(first_known, opening):
    if first_known is None: return "unresolved"
    if first_known < opening: return "before"
    if first_known == opening: return "tie"
    return "after"

def digest(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def project(path):
    out={}
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        for method in ("A","B","C","D"):
            nodes, objects, ambiguous_objects, edges = {}, {}, set(), C.defaultdict(list)
            frames=0
            for cut,s in db.execute("SELECT cut,payload FROM frames WHERE method=? AND cut>=? AND cut<? ORDER BY cut",(method,START,STOP)):
                frames+=1
                d=json.loads(s)["delta"]
                for n in d.get("nodes",[]):
                    key=n["id"]
                    nodes.setdefault(key,(cut,n))
                    oid=n.get("object_id")
                    if oid:
                        prev=objects.setdefault(oid,key)
                        if prev!=key: ambiguous_objects.add(oid)
                for e in d.get("edges",[]):
                    if e.get("relation") in REL:
                        edges[e["from"]].append((cut,e))
            events=C.Counter(); result=C.defaultdict(C.Counter); ablation=C.Counter(); risks=C.Counter()
            for key,(known,n) in nodes.items():
                if n["kind"] not in ("BOS","CHOCH"): continue
                opening=int(n["end_time"]); kind=n["kind"]; events[kind]+=1
                labels=C.defaultdict(set)
                for ek,e in edges.get(key,[]):
                    if ek>known:
                        risks["edge_arrived_after_event"]+=1
                        continue
                    r=e["relation"]; oid=e.get("target_object_id")
                    direct=nodes.get(e["to"])
                    if direct and oid and direct[1].get("object_id") not in (None,oid):
                        labels[r].add("conflicting_identity"); continue
                    ref=direct or (nodes.get(objects.get(oid)) if oid not in ambiguous_objects else None)
                    target_cut=ref[0] if ref and ref[0]<=known else None
                    mark=classify(target_cut,opening)
                    if r=="h4_crossing_candle":
                        mark="event_candle" if ref and ref[1]["kind"]=="CANDLE" and target_cut==known else "unresolved"
                    labels[r].add(mark)
                for r in REL:
                    marks=labels.get(r,set())
                    result[r][next(iter(marks)) if len(marks)==1 else ("ambiguous" if marks else "not_stored")]+=1
                if all(labels.get(r)=={k} for r,k in (("h4_target","before"),("h4_leg","before"),("h4_crossing_candle","event_candle"))):
                    result["packet"][kind+"_strict"]+=1
                    for r in CORE:
                        masked=dict(labels); masked.pop(r)
                        if all(masked.get(rr)=={k} for rr,k in (("h4_target","before"),("h4_leg","before"),("h4_crossing_candle","event_candle"))):
                            ablation[r]+=1
                    if any(labels.get(r)=={"before"} for r in ("h4_previous_protection","h4_reference_protection")):
                        result["packet"][kind+"_with_prior_protection"]+=1
            assert frames>0 and events
            assert all(sum(result[r].values())==sum(events.values()) for r in REL)
            assert not ablation
            out[method]={"frames":frames,"events":events,"coverage":dict(result),"risks":risks,
                         "strict_packet_after_masking_any_required_edge":dict.fromkeys(sorted(CORE),0)}
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("source",type=pathlib.Path)
    a=p.parse_args()
    assert classify(9,10)=="before" and classify(10,10)=="tie" and classify(11,10)=="after" and classify(None,10)=="unresolved"
    before=digest(a.source)
    outcomes=project(a.source)
    assert digest(a.source)==before
    print(json.dumps({"scope":"D H4-to-H4 preflight only","clock":"broker epoch, not certified UTC",
          "source_sha256":before,"controls":"chronology boundaries, per-relation denominators, relation masking, input hash preserved",
          "variants_are_not_independent":True,"authority_certified":False,"results":outcomes},ensure_ascii=True,indent=2))

if __name__=="__main__": main()
