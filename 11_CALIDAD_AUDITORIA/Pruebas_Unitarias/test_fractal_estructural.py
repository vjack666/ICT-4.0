"""Causality and comparability for the isolated four-variant lab."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

LAB=Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"
sys.path.insert(0,str(LAB))
import pivote_por_movimiento
from bos_observacion import structure
from estructura_activa import confirmed_structure
from fractal_estructural import O,T,PO,PT,DAY,boundary,detect,displacement,run_frame
from estructura_reapertura_lab import confirmed_structure_reopen


def fixture(skip=()):
    base=int(datetime(2025,1,6,tzinfo=timezone.utc).timestamp())
    return [{O:base+i*DAY,T:base+(i+1)*DAY,"open":v,"low":v-.001,
             "high":v+.001,"close":v}
            for i,v in enumerate((1.,1.02,1.03,1.02,1.01,1.02,1.04,1.03,1.02,1.05,
                                 1.04,1.025,1.069,1.05,1.03,1.01)) if i not in skip]


class FractalStructuralTests(unittest.TestCase):
    def test_a_uses_existing_detector_exactly(self):
        rows=fixture()
        p,b,*_=detect(rows,DAY,.01,"A")
        self.assertEqual(p,structure(rows,DAY)["pivots"])
        self.assertEqual(b,confirmed_structure(rows,DAY,p))

    def test_weekend_hypothesis_and_weekday_missing_are_separate(self):
        rows=fixture((5,6))
        self.assertEqual(boundary(rows[4],rows[5],DAY),"EXPECTED_WEEKEND_UNVERIFIED")
        new=fixture((2,))
        self.assertEqual(boundary(new[1],new[2],DAY),"UNRESOLVED_GAP")
        _,_,a,_=detect(rows,DAY,.01,"A")
        _,_,b,_=detect(rows,DAY,.01,"B")
        self.assertNotEqual(a[rows[4][O]],a[rows[5][O]])
        self.assertEqual(b[rows[4][O]],b[rows[5][O]])

    def test_c_matches_reused_displacement_when_continuous(self):
        rows=fixture()
        self.assertEqual(displacement(rows,DAY,.01),
                         pivote_por_movimiento.directional_pivots(rows,DAY,.01))
        self.assertTrue(displacement(rows,DAY,.01))

    def test_every_synthetic_prefix_including_edges_and_states(self):
        rows=fixture((5,6,12))
        for m in ("A","B","C","D","C2"):
            nodes=[]
            def emitter(ref,method,frame,kind,t,data,links):
                for rel,parent in links:
                    self.assertIn(parent,{n[0] for n in nodes})
                nodes.append((ref,t,kind,data,links))
            run_frame(rows,DAY,.01,m,"D1",rows[0][T],emitter)
            total=nodes[:]
            for i,row in enumerate(rows):
                nodes.clear()
                run_frame(rows[:i+1],DAY,.01,m,"D1",rows[0][T],emitter)
                self.assertEqual(nodes,[x for x in total if x[1]<=row[T]])
                self.assertTrue(all(not n[3]["entry_authorized"] for n in nodes if n[2]=="BIAS"))

def reopen_fixture(opened, close=None):
    prices = [(1,1),(1,1),(1,1),(1,1),(1.15,1.19),
              (opened,opened if close is None else close),(1.24,1.17),(1.17,1.22)]
    rows = [{O:i, T:i+1, "open":o, "close":c} for i,(o,c) in enumerate(prices)]
    pivots = [{"direction":side,"level":level,PO:i,PT:i+1}
              for i,(side,level) in enumerate((("UP",1.1),("DOWN",0.9),("UP",1.2),("DOWN",1.0)))]
    return rows,pivots


class ReopeningTests(unittest.TestCase):
    def test_opening_beyond_is_gap_but_level_can_break_later(self):
        rows,pivots=reopen_fixture(1.23,1.24)
        old=confirmed_structure(rows,1,pivots)
        self.assertEqual([(e[0],e[1]) for e in old],[(6,"BOS")])
        events=confirmed_structure_reopen(rows,1,pivots,{5})
        self.assertEqual([(e[0],e[1]) for e in events],[(6,"REOPEN_JUMP"),(8,"BOS")])

    def test_cross_after_open_keeps_closed_bos(self):
        for opened in (1.18,1.2):
            rows,pivots=reopen_fixture(opened,1.23)
            self.assertEqual(confirmed_structure_reopen(rows,1,pivots,{5}),
                             confirmed_structure(rows,1,pivots))

    def test_gap_break_of_protected_level_does_not_become_choch(self):
        rows,pivots=reopen_fixture(1.18,1.23)
        rows[6].update(open=0.99,close=0.98)
        self.assertEqual(confirmed_structure(rows,1,pivots)[1][1],"CHoCH")
        events=confirmed_structure_reopen(rows,1,pivots,{6})
        self.assertEqual([(e[0],e[1],e[3]) for e in events],
                         [(6,"BOS","CONTINUACION"),(7,"REOPEN_JUMP","PROTECTED_REOPEN")])

    def test_no_reopen_is_exactly_the_original_state_machine(self):
        rows,pivots=reopen_fixture(1.23,1.24)
        self.assertEqual(confirmed_structure_reopen(rows,1,pivots,set()),
                         confirmed_structure(rows,1,pivots))

    def test_diagnostic_trace_does_not_change_the_detector(self):
        from rastrear_c2 import trace
        rows,pivots=reopen_fixture(1.23,1.24)
        target={"id":"opaque","side":"UP","level":1.2}
        opens={r[O]:r[O]+100 for r in rows}
        closes={r[T]:r[T]+100 for r in rows}
        for reopens in (set(),{5}):
            result, detail=trace(rows,1,pivots,reopens,closes,opens,{106:[target]})
            self.assertEqual(result,confirmed_structure_reopen(rows,1,pivots,reopens))
            self.assertEqual(detail["opaque"]["tested_side"],
                             {"opens_at":102,"side":"UP","matches_reviewed_level":True})

    def test_c3_needs_a_new_real_close_through_after_raw_cross(self):
        from estructura_consumo_lab import confirmed_structure_consumption
        rows=[{O:i,T:i+1,"open":o,"close":c} for i,(o,c) in enumerate(
            [(1.,1.)]*4+[(1.15,1.23),(1.23,1.15),(1.15,1.24)])]
        pivots=[{"direction":side,"level":level,PO:i,PT:i+1} for side,level,i in
            (("UP",1.1,0),("DOWN",.9,1),("UP",1.2,2),("DOWN",.8,3),("DOWN",.95,5))]
        self.assertEqual(confirmed_structure_reopen(rows,1,pivots,set()),[])
        result=confirmed_structure_consumption(rows,1,pivots,set())
        self.assertEqual([(x[0],x[1]) for x in result],[(7,"BOS")])
        self.assertEqual(confirmed_structure_consumption(rows[:6],1,pivots,set()),[])

    def test_c3_does_not_turn_an_opening_jump_into_a_bos(self):
        from estructura_consumo_lab import confirmed_structure_consumption
        rows,pivots=reopen_fixture(1.23,1.24)
        result=confirmed_structure_consumption(rows,1,pivots,{5})
        self.assertEqual([(e[0],e[1]) for e in result],[(6,"REOPEN_JUMP"),(8,"BOS")])


class H4LifecycleTests(unittest.TestCase):
    @staticmethod
    def candles(prices, step=14400):
        return [{O:i*step,T:(i+1)*step,"open":v,"close":v,"low":v/1.001,"high":v*1.001}
                for i,v in enumerate(prices)]

    def test_h4_reconstruction_all_cuts_and_variant_controls(self):
        from replay_fractal_h4 import trajectory,eligible_breaks,CONFIRMED,CANDIDATE,DISCARDED
        values=[1,1.01,1.02,1.03,1.04,1.01,1.008,1.03,1.03,1.016,1.055,1.044,1.031]
        rows=self.candles(values)
        inverse=self.candles([1/x for x in values])
        for m in "ABCD":
            a,points,refs=trajectory(rows,m,.012,closed_through=rows[-1][T])
            b,_,_=trajectory(inverse,m,.012,closed_through=inverse[-1][T])
            life=lambda ev,flip=False:sorted((x["kind"],x["at"],x["origin"],
                ("UP" if x["payload"]["side"]=="DOWN" else "DOWN") if flip else x["payload"]["side"])
                for x in ev if x["kind"]!="CANDLE")
            self.assertEqual(life(a),life(b,True))
            self.assertTrue(any(x["kind"]==DISCARDED for x in a))
            for i,row in enumerate(rows):
                actual,ps,src=trajectory(rows,m,.012,closed_through=row[T])
                self.assertEqual(actual,[x for x in a if x["at"]<=row[T]])
                self.assertEqual(ps,[x for x in points if x[PT]<=row[T]])
                self.assertEqual(eligible_breaks(rows[:i+1],ps,src),
                                 [x for x in eligible_breaks(rows,points,refs) if x[0]<=row[T]])
            by_id={e["id"]:e for e in a}
            for e in a:
                if e["kind"]==CONFIRMED:
                    candidate=by_id[e["references"]["candidate_prior"]]
                    self.assertEqual(candidate["object_id"],e["object_id"])
                    self.assertLess(candidate["at"],e["at"])
                    self.assertIsNone(candidate["payload"]["confirmation_at"])
                    self.assertFalse(e["payload"]["authority"])
            self.assertTrue(any(x["kind"]==CANDIDATE for x in a))

    def test_h4_open_gap_no_authority_and_duplicate(self):
        from replay_fractal_h4 import trajectory,eligible_breaks,CANDIDATE,DISCARDED,CONFIRMED
        rows=self.candles([1,1.01,1.02,1.03,1.01,.99])
        e,p,src=trajectory(rows,"A",.012,closed_through=rows[3][T])
        self.assertFalse(p)
        self.assertFalse(any(x["origin"]>=rows[4][O] for x in e))
        candidate=next(x for x in e if x["kind"]==CANDIDATE)
        with self.assertRaises(ValueError):
            eligible_breaks(rows,[dict(direction="UP",level=candidate["price"],**{PO:candidate["origin"],PT:candidate["at"]})],src)
        for hours,reason in ((96,"TOLERATED_INTERRUPTION_UNVERIFIED"),(97,"UNRESOLVED_GAP")):
            tail=[dict(x,**{O:x[O]+3600*hours,T:x[T]+3600*hours}) for x in rows[4:]]
            result,_,_=trajectory(rows[:4]+tail,"A",.012,closed_through=tail[-1][T])
            self.assertTrue(any(x["kind"]==DISCARDED and x["payload"]["reason"]==reason for x in result))
            self.assertFalse(any(x["kind"]==CONFIRMED and x["origin"]<tail[0][O] for x in result))
        with self.assertRaises(ValueError):
            trajectory(rows[:4]+[rows[3]],"C",.012,closed_through=rows[-1][T])

    def test_h4_msg_storage_restart(self):
        import sqlite3,tempfile
        from contextlib import closing
        from replay_fractal_h4 import packet
        from proyectar_msg_v2 import persist_frames,reconstruct
        rows=self.candles([1,1.02,1.04,1.06,1.02,1.01,1.035,1.06,1.04,1.015])
        full,_=packet(rows,"C",.012,"EURUSD",closed_through=rows[-1][T])
        prefix,_=packet(rows,"C",.012,"EURUSD",closed_through=rows[4][T])
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"msg.sqlite3"
            persist_frames(path,full["frames"]); persist_frames(path,full["frames"])
            with closing(sqlite3.connect(path)) as cx:
                self.assertEqual(reconstruct(cx,"C",rows[4][T]),prefix["frames"]["C"])



class H4ZoneControls(unittest.TestCase):
    @staticmethod
    def source(mirror=False, gap=0):
        from replay_fractal_h4 import O,T,STEP,trajectory
        prices=[(100,101,99,100),(100,105,99,104),(104,108,103,107),
                (107,108,103,104),(104,106,102,104),(104,105,101,102),
                (102,105,100,102),(102,103,99,99)]
        if gap: prices[3]=(99,100,98,99)
        rows=[]
        for i,(o,h,l,c) in enumerate(prices):
            if mirror:o,h,l,c=200-o,200-l,200-h,200-c
            t=i*STEP+(gap if i>=3 else 0)
            rows.append({O:t,T:t+STEP,"open":o,"high":h,"low":l,"close":c})
        events,_,_=trajectory(rows,"A",.02,closed_through=rows[-1][T])
        return rows,events

    def test_exact_zone_lifecycle_and_prefix_mirror(self):
        from replay_fractal_h4 import zones_h4,STEP,T
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            rows,e=self.source(mirror)
            z=zones_h4(e,[],[])
            obj=next(n["object_id"] for n in z if n["at"]==3*STEP)
            relevant=[n for n in z if n["object_id"]==obj]
            self.assertEqual([n["payload"]["classification"] for n in relevant],
                             ["ACTIVE","TOUCHED","HALF","MITIGATED","INVALIDATED"])
            self.assertTrue(all(not n["payload"]["poi_candidate"] for n in relevant))
            self.assertTrue(all((n["payload"]["low"],n["payload"]["high"])==
                                ((97,99) if mirror else (101,103)) for n in relevant))
            for row in rows:
                cut=row[T]
                self.assertEqual(zones_h4([n for n in e if n["at"]<=cut],[],[]),[n for n in z if n["at"]<=cut])
            validator=Resolver()
            for n in sorted(e+z,key=lambda n:n["at"]):
                self.assertFalse(validator.project(n)[2])

    def test_open_gap_is_not_mitigation_or_a_new_fvg(self):
        from replay_fractal_h4 import zones_h4,STEP
        for mirror in (False,True):
            _,e=self.source(mirror,gap=97*3600)
            z=zones_h4(e,[],[])
            birth=next(n for n in z if n["at"]==3*STEP)
            at_resume=3*STEP+97*3600+STEP
            self.assertEqual([(n["object_id"],n["payload"]["classification"]) for n in z if n["at"]==at_resume],
                             [(birth["object_id"],"SUSPENDED")])
            self.assertTrue(all(n["payload"]["birth_at"]!=at_resume for n in z))



    def test_price_jump_without_timestamp_gap_cannot_create_fvg(self):
        from replay_fractal_h4 import O,T,STEP,trajectory,zones_h4
        for mirror in (False,True):
            for prices in (
                [(100,101,99,100),(100,101,99,100),(105,107,104,106)],
                [(100,101,99,100),(105,107,104,106),(106,107,104,106)],
            ):
                rows=[]
                for i,(o,h,l,c) in enumerate(prices):
                    if mirror:o,h,l,c=200-o,200-l,200-h,200-c
                    rows.append({O:i*STEP,T:(i+1)*STEP,"open":o,"high":h,"low":l,"close":c})
                e,_,_=trajectory(rows,"A",.02,closed_through=rows[-1][T])
                self.assertEqual(zones_h4(e,[],[]),[])



    def test_scoped_zone_requires_exact_birth_and_structural_lineage(self):
        from copy import deepcopy
        from importlib import import_module
        from replay_fractal_h4 import trajectory,zones_h4
        from memoria_jerarquica_hsi import hierarchy_h4,authority_h4
        from proyectar_msg_v2 import Resolver
        from unittest.mock import patch
        with patch.object(sys,"path",[str(LAB/"MSG_V2"),*sys.path]):
            synthetic=import_module("MSG_V2.autoprueba_paridad_h4").series
        for mirror in (False,True):
            rows=synthetic(0,mirror)
            e,_,_=trajectory(rows,"C",.015,closed_through=rows[-1][T])
            h=hierarchy_h4(e); a=authority_h4(e,h); z=zones_h4(e,h,a)
            candidate=next(n for n in z if n["payload"]["scope"]=="EXTERNAL" and n["payload"]["birth_at"]==n["at"])
            events=sorted(e+h+a+z,key=lambda n:n["at"])
            for mode,expect in (("nominal",[]),("scope",["H4_ZONE_UNPROVEN_SCOPE"]),("price",["H4_ZONE_GEOMETRY_MISMATCH"])):
                r=Resolver()
                for n in events:
                    if n["id"]!=candidate["id"]: self.assertFalse(r.project(n)[2]);continue
                    mutated=deepcopy(n)
                    if mode=="scope":
                        mutated["references"].update(h4_zone_leg=None,h4_zone_bos=None)
                    if mode=="price": mutated["payload"]["low"]+=.001
                    self.assertEqual([x["reason"] for x in r.project(mutated)[2]],expect)
                    break



class H4ContextControls(unittest.TestCase):
    def test_context_available_at_close_but_not_open_and_never_modifies_h4(self):
        from replay_fractal_h4 import packet,STEP
        from copy import deepcopy
        rows,_=H4ZoneControls.source()
        cut=4*STEP
        dates={cut:(f"C2:D1:BIAS:{cut}:0",{"bias":"BEARISH","cap":None,"anchor":None,"parent":None}),
               6*STEP:(f"C2:D1:BIAS:{6*STEP}:0",{"bias":"NEUTRAL","cap":None,"anchor":None,"parent":None})}
        provenance={"method":"C2","symbol":"SYN","source_sha256":"a"*64}
        render=lambda cutoff,data:packet(rows,"C",.02,"SYN",closed_through=cutoff,
                                           include_zones=True,d1_context=data)[0]["frames"]["C"]
        bare=render(rows[-1][T],None)
        actual=render(rows[-1][T],(dates,provenance))
        changed=deepcopy(dates); changed[cut][1]["bias"]="BULLISH"
        opposite=render(rows[-1][T],(changed,provenance))
        for x,y,z in zip(actual,bare,opposite,strict=True):
            link=next(n for n in x["delta"]["nodes"] if n["kind"]=="H4_D1_CONTEXT")["payload"]
            if x["cut"]<cut: self.assertIsNone(link["at_close"])
            if x["cut"]==cut:
                self.assertIsNone(link["at_open"])
                self.assertEqual(link["at_close"]["bias"],"BEARISH")
            if x["cut"]==cut+STEP: self.assertEqual(link["at_open"]["known_at"],cut)
            for over in (x,z):
                self.assertEqual([n for n in over["delta"]["nodes"] if n["kind"]!="H4_D1_CONTEXT"],y["delta"]["nodes"])
                self.assertEqual(over["delta"]["unresolved"],[])
            assert render(x["cut"],({k:v for k,v in dates.items() if k<=x["cut"]},provenance))==[
                   f for f in actual if f["cut"]<=x["cut"]]

    def test_d1_reference_known_in_future_is_rejected(self):
        from replay_fractal_h4 import packet,STEP
        rows,_=H4ZoneControls.source()
        cut=3*STEP
        dates={cut:(f"C2:D1:BIAS:{cut}:0",{"bias":"BEARISH",
               "anchor":{"id":"C2:D1:EXTREME:1:0","known":cut+1}})}
        provenance={"method":"C2","symbol":"SYN","source_sha256":"a"*64}
        with self.assertRaisesRegex(ValueError,"Future"):
            packet(rows,"C",.02,"SYN",closed_through=cut,d1_context=(dates,provenance))



    def test_context_graph_rejects_unsourced_malformed_or_postdated_claims(self):
        from copy import deepcopy
        from replay_fractal_h4 import trajectory,attach_d1_context,STEP
        from memoria_jerarquica_hsi import hierarchy_h4,authority_h4,reading_h4
        from proyectar_msg_v2 import Resolver
        rows,_=H4ZoneControls.source()
        e,_,_=trajectory(rows,"C",.02,"SYN",closed_through=rows[-1][T])
        h=hierarchy_h4(e); a=authority_h4(e,h); readings=reading_h4(e,h,a)
        t=STEP
        valid={t:(f"C2:D1:BIAS:{t}:0",{"bias":"BEARISH"})}
        provenance={"method":"C2","symbol":"SYN","source_sha256":"b"*64}
        links=attach_d1_context(e,readings,valid,"SYN",provenance)
        for mode in ("source","empty_ref","malformed","future_choch","false_alignment"):
            r=Resolver()
            for n in sorted(e+h+a+readings,key=lambda n:n["at"]):
                if n["at"]>t:break
                self.assertEqual(r.project(n)[2],[])
            n=deepcopy(links[0])
            if mode=="source": n["payload"]["source"]["source_sha256"]="?"*64
            if mode=="empty_ref": n["references"]={}
            if mode=="malformed": n["payload"]["at_close"]=[]
            if mode=="future_choch": n["payload"]["at_close"]["last_choch"]=f"C2:D1:CHoCH:{t+1}:0"
            if mode=="false_alignment": n["payload"]["classification"]="ALIGNED"
            self.assertIn("H4_D1_CONTEXT_INADMISSIBLE",[x["reason"] for x in r.project(n)[2]])



    def test_d1_same_identity_cannot_be_reinterpreted_between_open_and_close(self):
        from copy import deepcopy
        from replay_fractal_h4 import trajectory,attach_d1_context,STEP
        from memoria_jerarquica_hsi import hierarchy_h4,authority_h4,reading_h4
        from proyectar_msg_v2 import Resolver
        rows,_=H4ZoneControls.source()
        e,_,_=trajectory(rows,"C",.02,"SYN",closed_through=rows[-1][T])
        h=hierarchy_h4(e); a=authority_h4(e,h); readings=reading_h4(e,h,a)
        t=STEP
        source={"method":"C2","symbol":"SYN","source_sha256":"c"*64}
        dates={t:(f"C2:D1:BIAS:{t}:0",{"bias":"BEARISH"}),
               3*t:(f"C2:D1:BIAS:{3*t}:0",{"bias":"BULLISH"})}
        events=sorted(e+h+a+readings+attach_d1_context(e,readings,dates,"SYN",source),key=lambda n:n["at"])
        for mode in ("changed_close","changed_both","missing_open","missing_before_new_close"):
            r=Resolver()
            for n in events:
                if n["kind"]=="H4_D1_CONTEXT" and n["at"]==(3 if mode=="missing_before_new_close" else 2)*t:
                    bad=deepcopy(n)
                    if mode in ("changed_close","changed_both"): bad["payload"]["at_close"]["bias"]="BULLISH"
                    if mode=="changed_both": bad["payload"]["at_open"]["bias"]="BULLISH"
                    if mode in ("missing_open","missing_before_new_close"): bad["payload"]["at_open"]=None
                    self.assertIn("H4_D1_CONTEXT_INADMISSIBLE",[x["reason"] for x in r.project(bad)[2]])
                    break
                self.assertEqual(r.project(n)[2],[])



class H4H1HandoffControls(unittest.TestCase):
    def test_h1_is_only_consumer_and_never_receives_unclosed_h4(self):
        from replay_fractal_h4 import packet,handoff_h4,STEP
        rows,_=H4ZoneControls.source()
        provenance={"method":"C2","symbol":"SYN","source_sha256":"a"*64}
        refs={STEP:(f"C2:D1:BIAS:{STEP}:0",{"bias":"BULLISH"})}
        frames=packet(rows,"C",.02,"SYN",closed_through=rows[-1][T],include_zones=True,d1_context=(refs,provenance))[0]["frames"]["C"]
        queries=[(STEP-1,"OPEN"),(STEP,"CLOSE"),(STEP+1,"OPEN"),(3*STEP,"CLOSE")]
        args=dict(symbol="SYN",method="C",source_sha256="a"*64)
        values=list(handoff_h4(frames,queries,**args))
        self.assertIsNone(values[0]["upper_context"])
        self.assertEqual(values[1]["upper_context"]["cut"],STEP)
        self.assertEqual(values[2]["upper_context"]["cut"],STEP)
        self.assertEqual(values[1]["upper_context"]["d1_context"]["validation"],"PROVISIONAL")
        self.assertTrue(all(x["entry_authorized"] is False and x["consumer_frame"]=="H1" for x in values))
        for q,v in zip(queries,values,strict=True):
            self.assertEqual(list(handoff_h4([f for f in frames if f["cut"]<=q[0]],[q],**args)),[v])
        with self.assertRaisesRegex(ValueError,"identity"):
            next(handoff_h4(frames,[queries[-1]],**{**args,"method":"D"}))



    def test_handoff_rejects_out_of_order_and_duplicate_frames(self):
        from replay_fractal_h4 import packet,handoff_h4,STEP
        rows,_=H4ZoneControls.source()
        frames=packet(rows,"C",.02,"SYN",closed_through=rows[-1][T],include_zones=True)[0]["frames"]["C"]
        for broken in (frames[:1]+[frames[2],frames[1]]+frames[3:],frames[:2]+[frames[1]]+frames[2:]):
            with self.assertRaisesRegex(ValueError,"unique and chronological"):
                list(handoff_h4(broken,[(STEP,"OPEN"),(3*STEP,"CLOSE")],symbol="SYN",method="C",source_sha256="a"*64))
