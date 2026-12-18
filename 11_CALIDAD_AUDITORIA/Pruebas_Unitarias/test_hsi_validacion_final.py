"""Development-only acceptance controls for HSI-04/05/06."""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from congelar_hsi06 import candidate
from preparar_revision_c2 import digest, START
from revision_ciega_hsi04 import lock_review, compare, svg as blind_svg
from revision_ciega_hsi04 import lock_priority_review, validate_priority_submission, PRIORITY_NOTE_FIELDS
from replay_paridad_hsi05 import projection, prove_packet, AuditDom


class ReviewGate(unittest.TestCase):
    def test_no_readout_before_seal_and_no_self_review(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            m=p/"MANIFIESTO_REVISION.json"
            m.write_text(json.dumps({"case_ids":{"case":"LEVEL"},"daily_ids":["1"]}),encoding="utf-8")
            incoming=p/"test_submission.json"
            j={"manifest_sha256":digest(m),"author":"Dot","independent_attestation":True,
               "cases":{"case":{"label":"INDETERMINADO","reason":"synthetic"}},
               "daily":{"1":{"bias":"UNKNOWN","reason":"synthetic"}}}
            incoming.write_text(json.dumps(j),encoding="utf-8")
            with self.assertRaises(ValueError):
                lock_review(p,incoming)
            self.assertFalse((p/"JUICIO_CONGELADO_PRIVADO.json").exists())
            with self.assertRaises(FileNotFoundError):
                compare(p,p,p/"not-needed.csv")
            j["author"]="Synthetic fixture"
            incoming.write_text(json.dumps(j),encoding="utf-8")
            self.assertEqual(lock_review(p,incoming),lock_review(p,incoming))
            j["daily"]["1"]["bias"]="BULLISH"
            incoming.write_text(json.dumps(j),encoding="utf-8")
            with self.assertRaises(ValueError):
                lock_review(p,incoming)

    def test_priority_review_gate_checks_exact_packet_before_immutable_lock(self):
        meta={"packet_sha256":"synthetic","cuts":{"D1-01":10,"D1-02":20},
              "allowed_verdicts":["EXTERNA","INTERNA","INDETERMINADA"]}
        rows=[{"id":k,"A":"INDETERMINADA","B":"INDETERMINADA",**{f:"synthetic" for f in PRIORITY_NOTE_FIELDS}}
              for k in meta["cuts"]]
        valid={"packet_sha256":"synthetic","author":"Synthetic fixture","independent_attestation":True,
               "submission":rows}
        for invalid in ({**valid,"packet_sha256":"other"},{**valid,"author":"Dot"},
                        {**valid,"independent_attestation":False},{**valid,"submission":rows[:1]},
                        {**valid,"submission":[rows[0],{**rows[1],"id":"D1-01"}]},
                        {**valid,"submission":[rows[0],{**rows[1],"A":None}]},
                        {**valid,"submission":[rows[0],{**rows[1],"incertidumbre":" "}] }):
            with self.assertRaises(ValueError):
                validate_priority_submission(meta,invalid)
        with TemporaryDirectory() as tmp:
            d=Path(tmp)/"Backtesting"/"Local"; d.mkdir(parents=True)
            submission=d/"ENTREGA_D1_PRIORITARIA.json"
            submission.write_text(json.dumps(valid),encoding="utf-8")
            with patch("revision_ciega_hsi04.verify_priority_packet",return_value=meta):
                a=lock_priority_review(d,d/"synthetic.zip",submission)
                self.assertEqual(a,lock_priority_review(d,d/"synthetic.zip",submission))
                self.assertFalse(a["certification_passed"])
                rows[0]["B"]="EXTERNA"
                submission.write_text(json.dumps(valid),encoding="utf-8")
                with self.assertRaises(ValueError):
                    lock_priority_review(d,d/"synthetic.zip",submission)

    def test_blind_card_rejects_future_level_or_candle(self):
        b={"open_broker_epoch":599,"closed_by_broker_epoch":600,"open":1.2,"close":1.19,
           "high":1.25,"low":1.18}
        p={"known":600,"level":1.2}
        with self.assertRaises(ValueError):
            blind_svg({"candles":[b],"cut":600,"focus_level":p})
        with self.assertRaises(ValueError):
            blind_svg({"candles":[b],"cut":599,"focus_level":None})


class ReplayGate(unittest.TestCase):
    def test_born_and_expired_fvg_matches_graph_and_replay(self):
        rows=[{"open_broker_epoch":START+i*900,"closed_by_broker_epoch":START+(i+1)*900,
               "open":1.2,"high":1.25,"low":1.15,"close":1.22} for i in range(4)]
        times=[x["closed_by_broker_epoch"] for x in rows]
        base={"known":times[0],"state":{"principal":{"bias":"BULLISH","anchor":None,"last_choch":None,
            "parent":{"id":"parent"}},"internal":{"direction":"DOWN","parent_id":"parent","last_choch":None}},
            "marker":None}
        line={"id":"parent","price":1.19,"kind":"BOS","origin":times[0]-900,
              "known":times[0],"scope":"PRINCIPAL"}
        square={"id":"zone","kind":"FVG","known":times[1],"origin":times[0],
                "end":times[3],"high":1.21,"low":1.19,"scope":"PRINCIPAL","state":"ACTIVE"}
        steps=[]
        for t in times:
            p=projection(rows,[base],[square],{"parent":line},t,"M15")
            prove_packet(p)
            steps.append(any(x["id"]=="zone" for x in p["marks"]))
            for mark in p["marks"]:
                self.assertNotIn("end",mark)
        self.assertEqual(steps,[False,True,True,False])
        self.assertEqual(p["state"]["phase"],"RETRACEMENT_CANDIDATE")
        broken=AuditDom()
        with self.assertRaises(ValueError):
            broken.feed('<line data-record=\'{ "kind": "FVG" }\' y1="1" y2="2">')

    def test_freeze_blocks_reserve_and_mismatched_browser(self):
        c2={"sqlite_sha256":"x","entry_authorized":False,
            "scales":{"D1":.1,"H4":.1,"H1":.1,"M15":.1}}
        h={"development_year":2025,"baseline_sha256":"x","entry_authorized":False,"opened_oos":False,
           "internal_ratio_frozen_for_experiment":.5,"frames":{"D1":{"journal_sha256":"j"}}}
        review={"case_ids":list(range(84)),"daily_ids":list(range(259)),"pack_sha256":"p"}
        parity={"producer_sha256":"x","entry_authorized":False,"opened_oos":False,
                "frames":{"D1":{"cuts":2}},"replay_html_sha256":"v"}
        browser={"offline_browser":"synthetic","cuts":2,"rendered_html_sha256":"v"}
        frozen=candidate(c2,h,review,parity,browser)
        self.assertFalse(frozen["allow_holdout"])
        self.assertIsNone(frozen["holdout_window"])
        with self.assertRaises(ValueError):
            candidate(c2,h,review,parity,{**browser,"rendered_html_sha256":"unrelated"})
        with self.assertRaises(ValueError):
            candidate(c2,{**h,"opened_oos":True},review,parity,browser)

class EpisodeReviewAcceptance(unittest.TestCase):
    def test_blind_reply_defaults_and_future_timestamps_are_rejected(self):
        from revision_ciega_hsi04 import validate_episode_submission
        import copy
        template={"manifest_sha256":"source","reviewer":"","unexposed_to_engine_verdicts":None,
                  "cases":{"one":{"phase":"","evidence":"","known_protection":None,"decision_cut":None}}}
        cuts={"one":1325548800}
        good=copy.deepcopy(template)
        good.update(reviewer="Identified reviewer",unexposed_to_engine_verdicts=True)
        good["cases"]["one"].update(phase="Indeterminado",evidence="No hay cierre con soporte.")
        self.assertEqual(good,validate_episode_submission(template,cuts,good))
        for field,val in (("phase"," "),("known_protection",float("nan")),("decision_cut",cuts["one"]+1)):
            bad=copy.deepcopy(good);bad["cases"]["one"][field]=val
            with self.assertRaises(ValueError):
                validate_episode_submission(template,cuts,bad)
        structured=copy.deepcopy(good)
        structured["cases"]["one"]["known_protection"]={"price":"1.23",
            "confirmed_by_broker_epoch":cuts["one"],"date_broker_axis":"2012-01-03"}
        self.assertEqual(validate_episode_submission(template,cuts,structured),structured)
        structured["cases"]["one"]["known_protection"]["confirmed_by_broker_epoch"]+=1
        with self.assertRaises(ValueError):
            validate_episode_submission(template,cuts,structured)
        bad=copy.deepcopy(good);bad["unexposed_to_engine_verdicts"]=False
        with self.assertRaises(ValueError):
            validate_episode_submission(template,cuts,bad)

    def test_lock_records_internal_scope_without_passing_freeze_gate(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from zipfile import ZipFile
        from hashlib import sha256
        from revision_ciega_hsi04 import lock_episode_review
        from preparar_revision_c2 import digest,encode
        import json
        with TemporaryDirectory() as temp:
            d=Path(temp)/"Backtesting"/"Local";d.mkdir(parents=True)
            cut=1325548800
            rows={"A":{"cut":cut,"candles":[{"open_broker_epoch":cut-86400,"closed_by_broker_epoch":cut}]}}
            manifest=encode({"sha256_evidence":sha256(encode(rows)).hexdigest(),"cases":["A"]})
            template={"manifest_sha256":sha256(manifest).hexdigest(),"reviewer":"Internal blind",
                      "unexposed_to_engine_verdicts":True,"cases":{"A":{"evidence":"Insufficient"}}}
            packet=d/"synthetic.zip"
            with ZipFile(packet,"w") as z:
                for name,data in {"EVIDENCIA_OHLC.json":encode(rows),"MANIFIESTO.json":manifest,
                                  "PLANTILLA.json":encode(template),"FICHAS_CIEGAS.html":b"html",
                                  "RUBRICA.md":b"rubric"}.items():
                    z.writestr(name,data)
            submission=d/"return.json";submission.write_text(json.dumps(template),encoding="utf-8")
            with patch("revision_ciega_hsi04.D1_EPISODE_PACKETS",{packet.name:(digest(packet),1)}):
                receipt=lock_episode_review(d,packet,submission,reviewer_scope="internal_blind")
                self.assertFalse(receipt["independence_verified"])
                self.assertFalse(receipt["freeze_authorized"])
                self.assertFalse(receipt["verdicts_compared"])
                self.assertEqual(receipt,lock_episode_review(d,packet,submission,reviewer_scope="internal_blind"))
