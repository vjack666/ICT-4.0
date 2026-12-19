import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from memoria_jerarquica_hsi import advance, as_of, corridor, run, FRAMES
from evidencia_cruce_hsi import CONTINUOUS, UNRESOLVED, O, T


def level(side, price, origin=100, known=300):
    return {"id":f"{side}:{origin}:{price}","side":side,"level":price,
            "origin":origin,"known":known}


def bar(op, close, start=900):
    return {O:start,T:start+900,"open":op,"close":close,"high":max(op,close)+1,"low":min(op,close)-1}


class HsiNestedState(unittest.TestCase):
    def test_parent_corridor_cannot_use_a_future_cap(self):
        external={"bias":"BULLISH","parent":{"id":"main","known":500},
                  "anchor":level("DOWN",90),"cap":level("UP",115,600,1000)}
        self.assertIsNone(corridor(external,900))
        self.assertEqual(corridor(external,1000),(90,115))

    def test_warning_does_not_flip_principal_or_confirm_reversal(self):
        for direction in ("UP","DOWN"):
            mirror=direction=="DOWN"
            v=lambda x:200-x if mirror else x
            flip=lambda s:({"UP":"DOWN","DOWN":"UP"}[s] if mirror else s)
            anchor=level(flip("DOWN"),v(98))
            initial={"direction":direction,"anchor":anchor,"warning":None}
            before=bar(v(101),v(101),0); now=bar(v(101),v(97))
            points={"UP":[level("UP",109)],"DOWN":[level("DOWN",96)]}
            state,marker=advance(initial,points,before,now,(85,115),CONTINUOUS,900)
            self.assertIsNone(state["direction"])
            self.assertEqual(state["warning"],[flip("DOWN"),1800])
            self.assertEqual(marker,("CHOCH",anchor))
            self.assertEqual(initial["direction"],direction)
            self.assertEqual(initial["anchor"],anchor)

    def test_fresh_pair_required_after_warning(self):
        initial={"direction":None,"anchor":None,"warning":["DOWN",1800]}
        prev=bar(103,101,2700); current=bar(101,96,3600)
        old={"UP":[level("UP",106,900,2700)],"DOWN":[level("DOWN",99,1800,2700)]}
        fresh={**old,"UP":[level("UP",106,1800,2700)]}
        self.assertEqual(advance(initial,old,prev,current,(85,115),CONTINUOUS,900),
                         (initial,None))
        state,marker=advance(initial,fresh,prev,current,(85,115),CONTINUOUS,900)
        self.assertEqual(state["direction"],"DOWN")
        self.assertIsNone(state["warning"])
        self.assertEqual(marker[0],"BOS")

    def test_gap_and_outer_boundary_do_not_activate_internal(self):
        anchor=level("DOWN",98)
        cur={"direction":"UP","anchor":anchor,"warning":None}
        before=bar(101,101,0); now=bar(101,97)
        pts={"UP":[level("UP",109)],"DOWN":[level("DOWN",96)]}
        self.assertEqual(advance(cur,pts,before,now,(90,115),UNRESOLVED,900),(cur,None))
        self.assertEqual(advance(cur,pts,before,now,(97,115),CONTINUOUS,900),(cur,None))

    def test_as_of_ignores_later_events(self):
        first={"known":7,"state":{"bias":"UP"}}
        other={"known":12,"state":{"bias":"TRANSITION"}}
        self.assertEqual(as_of([first,other],10),as_of([first],10))
        self.assertIsNone(as_of([first,other],6))
        self.assertEqual(as_of([first,other],12),other["state"])

    def test_two_directions_in_same_frame_including_daily(self):
        for frame,step in FRAMES.items():
            with self.subTest(frame=frame):
                rows=[]
                for i,c in enumerate((107,107,103,99)):
                    b=bar(107 if i<3 else 103,c,i*step)
                    rows.append({**b,T:(i+1)*step})
                outer={"bias":"BULLISH","parent":{"id":"main","known":step},
                        "anchor":level("DOWN",90,0,step),"cap":level("UP",120,step,2*step),
                        "last_choch":None,"boundary":CONTINUOUS}
                snaps={b[T]:outer for b in rows}
                pivots=[level("UP",112,step,2*step),level("DOWN",105,step,2*step),
                        level("UP",108,2*step,3*step),level("DOWN",101,2*step,3*step)]
                with patch("memoria_jerarquica_hsi.micro_pivots", return_value=pivots):
                    events,_=run(rows,snaps,step,0.005,frame)
                s=as_of(events,4*step)
                self.assertEqual(s["principal"]["bias"],"BULLISH")
                self.assertEqual(s["principal"]["anchor"]["level"],90)
                self.assertEqual(s["internal"]["direction"],"DOWN")
                self.assertEqual(s["internal"]["parent_id"],"main")
                self.assertEqual(events[-1]["marker"]["parent_known"],step)
                self.assertIsNone(as_of(events,3*step)["internal"]["direction"])


class H4AuthorityAblationControls(unittest.TestCase):
    def test_single_gate_and_interaction_admit_different_opportunities(self):
        from auditar_autoridad_h4 import ablation_rates,SPLIT,allowed_after_removal
        def witness(*flags,direction="BULLISH",large=True):
            return dict(blockers=list(flags),direction=direction,large=large)
        for side in ("BULLISH","BEARISH"):
            row=dict(cut=SPLIT,persists_without_grant=True,competing=[{"id":"a"},{"id":"b"}],
                     probes=[witness(direction=side,large=False),witness("BOS_EXTERNO",direction=side),
                             witness("BOS_EXTERNO","LINAJE",direction=side)])
            r=ablation_rates([row])
            self.assertEqual(r["extra_unsupported_if_removed"]["BOS_EXTERNO"],1)
            self.assertEqual(r["extra_unsupported_if_removed"]["LINAJE"],0)
            self.assertEqual(r["extra_unsupported_if_removed"]["BOS_EXTERNO+LINAJE"],2)
            self.assertEqual(r["unique_pair_interactions"],{"BOS_EXTERNO+LINAJE":1})
            self.assertEqual(r["counts"]["below_cutoff_accredited"],1)
            self.assertEqual(r["counts"]["above_cutoff_unaccredited"],2)
            self.assertEqual(r["counts"]["retired_if_requires_fresh_grant_every_close"],1)
            self.assertEqual(r["counts"]["ambiguous_candidates_if_admitted_without_abstention"],2)
        with self.assertRaises(ValueError):
            allowed_after_removal({"USE_FUTURE"},("USE_FUTURE",))

    def test_episode_splits_on_gap_or_changed_signature(self):
        from auditar_autoridad_h4 import fold_episodes
        r=fold_episodes([dict(op=a,cut=b,sig=c) for a,b,c in
                         ((0,4,"AD"),(4,8,"AD"),(12,16,"AD"),(16,20,"AC"))],lambda x:x["sig"])
        self.assertEqual([(x["start"],x["end"],x["closes"]) for x in r],[(4,8,2),(16,16,1),(20,20,1)])

    def test_causal_level_and_reciprocal_are_not_directional_priorities(self):
        from auditar_autoridad_h4 import causal_level,reflect_authority_frames
        n=dict(kind="FRACTAL_CONFIRMED",origin=5,at=10,price=2.0,payload={"side":"UP"})
        self.assertFalse(causal_level(n,9))
        self.assertTrue(causal_level(n,10))
        self.assertFalse(causal_level(dict(n,kind="FRACTAL_CANDIDATE"),10))
        candle=dict(price=8.0,payload=dict(open=4.0,close=8.0,high=16.0,low=2.0))
        reading=dict(payload=dict(bias="BEARISH",outer={"protection":{"price":4.0,"side":"UP"}}))
        frames=[dict(cut=20,delta=dict(nodes=[n,candle,reading],edges=[]))]
        rev=list(reflect_authority_frames(frames))
        a,b,c=rev[0]["delta"]["nodes"]
        self.assertEqual((a["payload"]["side"],a["price"]),("DOWN",0.5))
        self.assertEqual((b["payload"]["high"],b["payload"]["low"]),(0.5,0.0625))
        self.assertEqual((c["payload"]["bias"],c["payload"]["outer"]["protection"]["price"]),("BULLISH",0.25))
        self.assertEqual(list(reflect_authority_frames(rev)),frames)


class H4AuthorityGenealogyControls(unittest.TestCase):
    def test_lineage_cannot_include_future_parent(self):
        from auditar_autoridad_h4 import ancestry_nodes
        events={"now":{"at":40},"later":{"at":50},"earlier":{"at":20}}
        refs={"now":{"hierarchy_parent":"earlier","h4_state_previous":"later"}}
        self.assertEqual(ancestry_nodes((events,refs,{},{}),["now"],40),["earlier","now"])
        refs["now"]["hierarchy_parent"]="later"
        with self.assertRaisesRegex(ValueError,"Noncausal genealogy"):
            ancestry_nodes((events,refs,{},{}),["now"],40)

    def test_blind_archive_prohibits_future_candles_and_semantic_hints(self):
        from auditar_autoridad_h4 import blind_genealogy_packet, START,STEP
        from tempfile import TemporaryDirectory
        from zipfile import ZipFile
        import json
        bars={}
        for i in range(3):
            start=START+i*STEP; close=start+STEP
            bars[close]={"payload":{O:start,T:close,"open":2.0,"high":2.5,"low":1.5,
                                   "close":2.25,"secret_verdict":"DO_NOT_EXPORT"}}
        k=START+2*STEP
        with TemporaryDirectory() as tmp, TemporaryDirectory() as tmp2:
            a=blind_genealogy_packet(Path(tmp),{("HIDDEN_SYMBOL",k):(bars,{"HIDDEN_STRATUM"})})
            b=blind_genealogy_packet(Path(tmp2),{("HIDDEN_SYMBOL",k):(bars,{"HIDDEN_STRATUM"})})
            self.assertEqual(a,b)
            with ZipFile(Path(tmp)/"H4_REVISION_METODOLOGICA_CIEGA_PRIVADA.zip") as z:
                self.assertNotIn("CLAVE_SELLADA_NO_ENTREGAR_H4.json",z.namelist())
                for name in z.namelist():
                    self.assertFalse(any(v in z.read(name) for v in (b"HIDDEN_STRATUM",b"HIDDEN_SYMBOL",b"DO_NOT_EXPORT")))
                case,=json.loads(z.read("EVIDENCIA_H4.json"))["cases"].values()
                self.assertEqual(len(case["candles"]),2)
                self.assertEqual(case["candles"][-1][T],case["cut"])
                self.assertEqual(case["candles"][0]["open"],100)
                self.assertNotEqual(case["candles"][0][O],START)


class H4HierarchyControls(unittest.TestCase):
    @staticmethod
    def stream(mirror=False, gap=0):
        step=14400
        change=lambda p: 220-p if mirror else p
        closes=[110]*13+[121,119,99,104]
        pivots={1:("DOWN",100,0),3:("UP",120,2),5:("DOWN",105,4),
                7:("UP",115,6),9:("DOWN",106,8),11:("UP",111,10)}
        events=[]
        for i,last in enumerate(closes):
            op=i*step+(gap if i>=13 else 0); t=op+step
            p=change(last)
            events.append(dict(id=f"bar{i}",kind="CANDLE",origin=op,available_at=t,at=t,price=p,
                               object_id=f"bar{i}",lane="data",references={},
                               payload={O:op,T:t,"open":p,"close":p,"high":p+1,"low":p-1}))
            if i in pivots:
                side,price,j=pivots[i]
                if mirror:side={"UP":"DOWN","DOWN":"UP"}[side]
                events.append(dict(id=f"p{i}",kind="FRACTAL_CONFIRMED",origin=j*step,available_at=t,at=t,
                                   price=change(price),object_id=f"o{i}",lane="data",references={},payload={"side":side}))
        return events

    def test_atomic_same_close_does_not_turn_other_pivot_into_start(self):
        from memoria_jerarquica_hsi import hierarchy_h4,authority_h4,reading_h4
        for mirror in (False,True):
            events=self.stream(mirror)
            first=next(e for e in events if e["id"]=="p1")
            second=next(e for e in events if e["id"]=="p3")
            first["at"]=first["available_at"]=second["at"]
            events=sorted(events,key=lambda e:(e["at"],e["kind"]!="CANDLE"))
            i=events.index(second)
            other=events.copy(); other[i-1],other[i]=events[i],events[i-1]
            h=hierarchy_h4(events,atomic=True); a=authority_h4(events,h,atomic=True)
            hb=hierarchy_h4(other,atomic=True); ab=authority_h4(other,hb,atomic=True)
            self.assertEqual(h,hb); self.assertEqual(a,ab)
            self.assertEqual(reading_h4(events,h,a),reading_h4(other,hb,ab))
            both=[x for x in h if x["at"]==second["at"]]
            self.assertEqual([x["payload"]["batch_decision"] for x in both],["REJECTED","REJECTED"])
            self.assertTrue(all("hierarchy_start" not in e["references"] for e in both))
            self.assertTrue(any(x["payload"]["classification"]=="EXTERNAL_REFERENCE" and x["at"]>second["at"] for x in h))
            self.assertFalse(any(x["kind"]=="BOS" and x["at"]<=second["at"] for x in a))

    def test_atomic_graph_rejects_same_close_start(self):
        from memoria_jerarquica_hsi import hierarchy_h4
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            events=self.stream(mirror)
            first,second=(next(e for e in events if e["id"]==k) for k in ("p1","p3"))
            first["at"]=first["available_at"]=second["at"]
            events.sort(key=lambda e:(e["at"],e["kind"]!="CANDLE"))
            h=hierarchy_h4(events,atomic=True)
            target=next(e for e in h if e["references"]["hierarchy_end"]=="p3")
            target["references"]["hierarchy_start"]="p1"
            resolve=Resolver()
            for e in sorted(events+h,key=lambda e:e["at"]):
                _,_,unresolved,_,_=resolve.project(e)
                if e is target:
                    self.assertEqual([x["reason"] for x in unresolved],["HIERARCHY_BATCH_START_NOT_PREKNOWN"])

    def test_atomic_conflict_remembers_two_preknown_alternatives_without_grant(self):
        from memoria_jerarquica_hsi import hierarchy_h4
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            events=self.stream(mirror)
            p5,p7=(next(e for e in events if e["id"]==k) for k in ("p5","p7"))
            p5["at"]=p5["available_at"]=p7["at"]
            # Earlier high and low are confirmed, with two simultaneous new,
            # structurally contained legs under their common existing root.
            p9,p11=(next(e for e in events if e["id"]==k) for k in ("p9","p11"))
            p5["at"]=p5["available_at"]=6*14400
            p9["at"]=p9["available_at"]=p11["at"]
            events=sorted(events,key=lambda e:(e["at"],e["kind"]!="CANDLE"))
            h=hierarchy_h4(events,atomic=True)
            pair=[x for x in h if x["at"]==p11["at"] and x["kind"]=="HIERARCHY_LEG"]
            self.assertEqual(len(pair),2)
            self.assertTrue(all(x["payload"]["batch_decision"]=="UNRESOLVED" for x in pair))
            self.assertTrue(all("hierarchy_proposed_parent" in x["references"] and
                                "hierarchy_parent" not in x["references"] for x in pair))
            resolve=Resolver()
            self.assertFalse(any(resolve.project(e)[2] for e in sorted(events+h,key=lambda x:x["at"])))

    def test_history_nested_scope_expansion_invalidation_and_symmetry(self):
        from memoria_jerarquica_hsi import hierarchy_h4
        from proyectar_msg_v2 import Resolver
        bycase=[]
        for mirror in (False,True):
            events=self.stream(mirror)
            out=hierarchy_h4(events)
            tags=[e["payload"]["classification"] for e in out]
            self.assertIn("EXTERNAL_REFERENCE",tags)
            self.assertIn("NESTED_INTERNAL",tags)
            self.assertIn("RETRACEMENT",tags)
            self.assertIn("EXPANSION",tags)
            self.assertIn("INVALIDATED",tags)
            self.assertGreaterEqual(max(e["payload"].get("depth",0) for e in out),2)
            self.assertTrue(all(e["payload"]["authority"] is False for e in out))
            for cut in [x["at"] for x in events if x["kind"]=="CANDLE"]:
                self.assertEqual(hierarchy_h4([e for e in events if e["at"]<=cut]),
                                 [e for e in out if e["at"]<=cut])
            resolve=Resolver()
            self.assertFalse(any(resolve.project(e)[2] for e in sorted(events+out,key=lambda x:x["at"])))
            bycase.append(tags)
        self.assertEqual(*bycase)

    def test_reopening_does_not_promote_and_exact_large_gap_resets(self):
        from memoria_jerarquica_hsi import hierarchy_h4
        for gap,expected in ((96*3600,"GAP_NOT_EXPANSION"),(96*3600+1,"DISCONTINUITY")):
            out=hierarchy_h4(self.stream(gap=gap))
            kinds=[x["payload"]["classification"] for x in out]
            self.assertIn(expected,kinds)
            self.assertNotIn("EXPANSION",kinds)
            self.assertFalse(any(x["payload"]["authority"] for x in out))

    def test_projector_rejects_manipulated_origin_and_late_parent(self):
        from copy import deepcopy
        from memoria_jerarquica_hsi import hierarchy_h4
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            events=self.stream(mirror)
            hierarchy=hierarchy_h4(events)
            child=next(e for e in hierarchy if e["payload"]["classification"]=="NESTED_INTERNAL")
            start_id=child["references"]["hierarchy_start"]
            parent=next(e for e in hierarchy if e["id"]==child["references"]["hierarchy_parent"])
            for alteration,expected in (
                ("nominal",None),
                ("child_origin","HIERARCHY_LEG_MISMATCHED_PIVOTS"),
                ("late_parent","HIERARCHY_PARENT_NOT_KNOWN_AT_LEG_ORIGIN"),
            ):
                with self.subTest(mirror=mirror,alteration=alteration):
                    stream=deepcopy(sorted(events+hierarchy,key=lambda e:e["at"]))
                    resolve=Resolver()
                    for event in stream:
                        if alteration=="child_origin" and event["id"]==child["id"]:
                            event["origin"]=parent["at"]-1
                        elif alteration=="late_parent" and event["id"]==start_id:
                            event["origin"]=parent["at"]-1
                        _,edges,unresolved,_,_=resolve.project(event)
                        if event["id"]==child["id"]:
                            self.assertEqual(
                                [u["reason"] for u in unresolved if u["relation"]=="hierarchy_parent"],
                                [expected] if expected else [],
                            )
                            self.assertEqual(any(e["relation"]=="hierarchy_parent" for e in edges),expected is None)
                            break

class H4AuthorityControls(unittest.TestCase):
    @staticmethod
    def scenario(mirror=False, jump=False, gap=0, no_scope=False, gap_at=7, transfer=False, transfer_jump=False, outer_jump=False):
        values=[110,110,115,112,110,109,110,116,119,121,119,121,104,99]
        points={1:("DOWN",100,0),3:("UP",120,2),5:("DOWN",105,4),6:("UP",115,5)}
        if transfer:
            values=values[:10]+[119,121,123,124,128]
            points.update({11:("DOWN",108,10),13:("UP",127,12)})
        sideflip={"UP":"DOWN","DOWN":"UP"}
        v=lambda x:220-x if mirror else x
        events=[]; prev=110
        for i,c in enumerate(values):
            op=i*14400+(gap if i>=gap_at else 0); t=op+14400
            opening=(116 if jump and i==7 else 128 if transfer_jump and i==14 else 121 if outer_jump and i==9 else prev)
            lo,hi=sorted((v(min(opening,c)-.5),v(max(opening,c)+.5)))
            events.append(dict(id=f"c{i}",kind="CANDLE",at=t,origin=op,available_at=t,
                               object_id=f"c{i}",price=v(c),lane="data",references={},
                               payload={O:op,T:t,"open":v(opening),"close":v(c),"high":hi,"low":lo}))
            if i in points:
                side,price,j=points[i]
                events.append(dict(id=f"p{i}",kind="FRACTAL_CONFIRMED",at=t,origin=j*14400,
                    available_at=t,object_id=f"pivot{i}",price=v(price),lane="data",references={},
                    payload={"side":sideflip[side] if mirror else side}))
            prev=c
        from memoria_jerarquica_hsi import authority_h4, hierarchy_h4
        h=[] if no_scope else hierarchy_h4(events)
        return events,h,authority_h4(events,h)

    def test_internal_break_never_grants_external_authority_and_choch_is_warning(self):
        from memoria_jerarquica_hsi import authority_h4, hierarchy_h4
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            events,h,out=self.scenario(mirror)
            breaks=[(e["kind"],e["lane"],e["at"]//14400) for e in out if e["kind"] in {"BOS","CHOCH"}]
            self.assertEqual(breaks,[("BOS","inner",8),("BOS","outer",10),("CHOCH","inner",13),("CHOCH","outer",14)])
            self.assertTrue(any(e["payload"]["classification"]=="REPEATED_CROSS" for e in out))
            warnings=[e for e in out if e["kind"]=="CHOCH"]
            self.assertTrue(all(e["payload"]["transition"]=="WARNING_NOT_REVERSAL" for e in warnings))
            self.assertEqual(sum(e["kind"]=="H4_AUTHORITY" and e["payload"]["validity"]=="ACTIVE" for e in out),2)
            self.assertTrue(all(e["payload"]["entry_authorized"] is False for e in out))
            for cut in [b["at"] for b in events if b["kind"]=="CANDLE"]:
                prefix=[e for e in events if e["at"]<=cut]
                self.assertEqual(authority_h4(prefix,hierarchy_h4(prefix)),[e for e in out if e["at"]<=cut])
            resolver=Resolver()
            for e in sorted(events+h+out,key=lambda e:e["at"]):
                self.assertFalse(resolver.project(e)[2])

    def test_gap_and_unscoped_cross_do_not_acquire_authority(self):
        for mirror in (False,True):
            for kwargs in (dict(jump=True),dict(gap=14400),dict(gap=96*3600+1),dict(no_scope=True)):
                _,_,out=self.scenario(mirror,**kwargs)
                self.assertFalse(any(e["kind"]=="BOS" and e["lane"]=="inner" for e in out))
                if kwargs.get("no_scope"):
                    self.assertTrue(any(e["payload"]["classification"]=="LOCAL_BREAK" for e in out))
                    self.assertFalse(any(e["kind"] in {"BOS","CHOCH","H4_AUTHORITY"} for e in out))
                if kwargs.get("jump"):
                    self.assertTrue(any(e["payload"].get("opening_gap") for e in out))

    def test_unverified_gap_suspends_without_inventing_a_choch(self):
        for mirror in (False,True):
            _,_,out=self.scenario(mirror,gap=96*3600+1,gap_at=12)
            acquired=[e for e in out if e["kind"]=="H4_AUTHORITY" and e["payload"]["validity"]=="ACTIVE"]
            suspended=[e for e in out if e["kind"]=="H4_AUTHORITY" and e["payload"]["validity"]=="SUSPENDED"]
            self.assertEqual({e["lane"] for e in acquired},{"outer","inner"})
            self.assertEqual({e["lane"] for e in suspended},{"outer","inner"})
            self.assertFalse(any(e["kind"]=="CHOCH" for e in out))

    def test_external_replacement_requires_its_own_closed_break(self):
        for mirror in (False,True):
            for jump in (False,True):
                _,h,out=self.scenario(mirror,transfer=True,transfer_jump=jump)
                self.assertTrue(any(x["payload"]["classification"]=="EXTERNAL_REPLACEMENT_CANDIDATE" for x in h))
                transfers=[x for x in out if x["kind"]=="BOS" and x["lane"]=="outer" and x["payload"]["transition"]=="REPLACE"]
                self.assertEqual(len(transfers),0 if jump else 1)
                if transfers:
                    self.assertTrue({"h4_previous_authority","h4_previous_protection","h4_new_protection"}.issubset(transfers[0]["references"]))
                    self.assertEqual(transfers[0]["at"],15*14400)

    def test_geometric_expansion_is_not_authority_on_an_open_jump(self):
        for mirror in (False,True):
            _,h,out=self.scenario(mirror,outer_jump=True)
            cut=10*14400
            self.assertTrue(any(x["at"]==cut and x["payload"]["classification"]=="EXPANSION" for x in h))
            self.assertTrue(any(x["at"]==cut and x["lane"]=="outer" and x["payload"]["classification"]=="OPEN_JUMP" for x in out))
            self.assertFalse(any(x["at"]==cut and x["lane"]=="outer" and x["kind"] in {"BOS","H4_AUTHORITY"} for x in out))



class H4ReadingControls(unittest.TestCase):
    def test_mirrored_choch_loses_bias_without_granting_reversal(self):
        from memoria_jerarquica_hsi import reading_h4
        for mirror,expected in ((False,"BULLISH"),(True,"BEARISH")):
            e,h,a=H4AuthorityControls.scenario(mirror)
            out=reading_h4(e,h,a)
            at=lambda index: next(n["payload"] for n in reversed(out) if n["at"]<=(index+1)*14400)
            self.assertEqual(at(0)["bias"],"UNKNOWN")
            self.assertEqual(at(3)["classification"],"NEUTRAL")
            self.assertEqual(at(7)["inner"]["direction"],expected)
            self.assertEqual(at(7)["bias"],"UNKNOWN")
            self.assertEqual(at(9)["bias"],expected)
            self.assertEqual(at(10)["bias"],expected)
            self.assertEqual(at(10)["momentum"],"UNKNOWN")
            self.assertEqual(at(10)["classification"],"PROTECTED_UNRESOLVED")
            self.assertEqual(at(11)["momentum"],"UNKNOWN")
            self.assertEqual(at(13)["bias"],"TRANSITION")
            self.assertEqual(at(13)["outer"]["remembered"],expected)
            self.assertIsNone(at(13)["outer"]["protection"])
            self.assertIsNotNone(at(13)["outer"]["previous_protection"])

    def test_mirrored_gap_suspends_without_recovering_from_price_alone(self):
        from memoria_jerarquica_hsi import reading_h4
        for mirror,expected in ((False,"BULLISH"),(True,"BEARISH")):
            e,h,a=H4AuthorityControls.scenario(mirror,gap=96*3600+1,gap_at=12)
            n=reading_h4(e,h,a)[-1]["payload"]
            self.assertEqual(n["bias"],"UNKNOWN")
            self.assertEqual(n["outer"]["status"],"SUSPENDED")
            self.assertEqual(n["outer"]["remembered"],expected)
            self.assertIsNone(n["outer"]["protection"])

    def test_actual_bos_replaces_protector_but_open_jump_does_not(self):
        from memoria_jerarquica_hsi import reading_h4
        for mirror in (False,True):
            for jump in (False,True):
                e,h,a=H4AuthorityControls.scenario(mirror,transfer=True,transfer_jump=jump)
                out=reading_h4(e,h,a)
                n=out[-1]["payload"]["outer"]
                self.assertEqual(n["protection"]["id"],"p1" if jump else "p11")
                self.assertEqual(None if n["previous_protection"] is None else n["previous_protection"]["id"],None if jump else "p1")
                if not jump:
                    self.assertEqual(out[-1]["payload"]["classification"],"EXPANSION")
                    self.assertEqual(out[-1]["payload"]["momentum"],"BEARISH" if mirror else "BULLISH")

    def test_reconstruction_is_append_only_and_graph_rejects_wrong_lane(self):
        from memoria_jerarquica_hsi import reading_h4,hierarchy_h4,authority_h4
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            events,h,a=H4AuthorityControls.scenario(mirror)
            out=reading_h4(events,h,a)
            for cut in [e["at"] for e in events if e["kind"]=="CANDLE"]:
                prefix=[e for e in events if e["at"]<=cut]
                hh=hierarchy_h4(prefix)
                self.assertEqual(reading_h4(prefix,hh,authority_h4(prefix,hh)),[n for n in out if n["at"]<=cut])
            resolver=Resolver()
            check=False
            for n in sorted(events+h+a+out,key=lambda e:e["at"]):
                if not check and n["kind"]=="H4_READING" and n["references"]["h4_state_inner"] and not n["references"]["h4_state_outer"]:
                    bad={**n,"references":{**n["references"],"h4_state_outer":n["references"]["h4_state_inner"]}}
                    self.assertEqual([u["reason"] for u in resolver.project(bad)[2]],["H4_WRONG_STATE_SCOPE"])
                    check=True
                    break  # A rejected node cannot be the predecessor of any accepted reading.
                else: self.assertEqual(resolver.project(n)[2],[])
            self.assertTrue(check)

    def test_opposition_does_not_downgrade_external_bias(self):
        from memoria_jerarquica_hsi import reading_h4
        from copy import deepcopy
        for mirror,expected,opposing in ((False,"BULLISH","BEARISH"),(True,"BEARISH","BULLISH")):
            events,h,a=H4AuthorityControls.scenario(mirror)
            limit=10*14400
            e=[n for n in events if n["at"]<=limit]; hh=[n for n in h if n["at"]<=limit]
            aa=deepcopy([n for n in a if n["at"]<=limit])
            inner=next(n for n in aa if n["kind"]=="H4_AUTHORITY" and n["lane"]=="inner")
            inner["payload"]["direction"]="UP" if mirror else "DOWN"
            state=reading_h4(e,hh,aa)[-1]["payload"]
            self.assertEqual((state["bias"],state["inner"]["direction"],state["momentum"],state["classification"],state["conflict"]),
                             (expected,opposing,opposing,"CONFLICT",True))



class H4ReadingGraphControls(unittest.TestCase):
    def test_stale_authority_forged_bias_and_wrong_previous_are_rejected(self):
        from copy import deepcopy
        from memoria_jerarquica_hsi import reading_h4
        from proyectar_msg_v2 import Resolver
        for mirror in (False,True):
            e,h,a=H4AuthorityControls.scenario(mirror)
            source=sorted(e+h+a+reading_h4(e,h,a),key=lambda n:n["at"])
            grant=next(n for n in a if n["kind"]=="H4_AUTHORITY" and n["lane"]=="outer" and n["payload"]["validity"]=="ACTIVE")
            for mode,reason in (
                ("stale","H4_READING_STALE_OR_UNLINKED_AUTHORITY"),
                ("bias","H4_READING_DISAGREES_WITH_AUTHORITY"),
                ("protection","H4_READING_DISAGREES_WITH_AUTHORITY"),
                ("previous","H4_READING_NOT_LINKED_TO_LATEST_PRIOR"),
                ("none","H4_READING_STALE_OR_UNLINKED_AUTHORITY"),
                ("array","INVALID_VALUE_TYPE"),
                ("momentum","H4_READING_INVALID_MOMENTUM_PHASE_OR_CONFLICT"),
                ("conflict","H4_READING_INVALID_MOMENTUM_PHASE_OR_CONFLICT"),
            ):
                with self.subTest(mirror=mirror,mode=mode):
                    events=deepcopy(source)
                    resolver=Resolver()
                    for n in events[:-1]: self.assertEqual(resolver.project(n)[2],[])
                    n=events[-1]; self.assertEqual(n["kind"],"H4_READING")
                    if mode=="stale": n["references"]["h4_state_outer"]=grant["id"]
                    elif mode=="bias": n["payload"]["bias"]="BULLISH"
                    elif mode=="protection": n["payload"]["outer"]["protection"]={"price":123}
                    elif mode=="previous": n["references"]["h4_state_previous"]=None
                    elif mode=="array": n["references"]["h4_state_outer"]=[]
                    elif mode=="momentum": n["payload"]["momentum"]="INCORRECT"
                    elif mode=="conflict": n["payload"]["conflict"]=True
                    else: n["references"]["h4_state_outer"]=None
                    self.assertIn(reason,[x["reason"] for x in resolver.project(n)[2]])

    def test_reopened_sqlite_rebuilds_without_dashboard_and_detects_missing_chain(self):
        from contextlib import closing
        from copy import deepcopy
        from pathlib import Path
        import sqlite3,tempfile
        from memoria_jerarquica_hsi import reading_h4
        from proyectar_msg_v2 import project,persist_frames,reconstruct,fold_h4_readings
        for mirror in (False,True):
            e,h,a=H4AuthorityControls.scenario(mirror)
            readings=reading_h4(e,h,a)
            cuts=[n["at"] for n in e if n["kind"]=="CANDLE"]
            states={lane:{c:"UNKNOWN" for c in cuts} for lane in ("outer","inner")}
            frames,_=project(sorted(e+h+a+readings,key=lambda n:n["at"]),cuts,states,{c:"CONTINUOUS" for c in cuts})
            with tempfile.TemporaryDirectory() as temp:
                path=Path(temp)/"graph.sqlite3"
                persist_frames(path,{"C":frames})
                with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as cx:
                    rebuilt=reconstruct(cx,"C",cuts[-1])
                for f in rebuilt: f["dashboard"]={}
                for cut,node in fold_h4_readings(rebuilt):
                    self.assertEqual(node["payload"],next(n["payload"] for n in reversed(readings) if n["at"]<=cut))
                bad=deepcopy(rebuilt)
                bad[-1]["delta"]["edges"]=[x for x in bad[-1]["delta"]["edges"] if x["relation"]!="h4_state_previous"]
                with self.assertRaisesRegex(ValueError,"lineage"): list(fold_h4_readings(bad))
                bad[-1]["delta"]["nodes"]=[n for n in bad[-1]["delta"]["nodes"] if n["kind"]!="H4_READING"]
                with self.assertRaisesRegex(ValueError,"Missing H4 reading"): list(fold_h4_readings(bad))
