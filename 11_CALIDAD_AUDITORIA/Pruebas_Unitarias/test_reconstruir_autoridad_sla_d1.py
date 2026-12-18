import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from reconstruir_autoridad_sla_d1 import O, parent_context


def p(key,side,level,origin=10,known=20):
    return {"id":key,"side":side,"level":level,"origin":origin,"known":known}


class ScopeControls(unittest.TestCase):
    def setUp(self):
        self.a=p("parent_low","DOWN",100,1,3)
        self.cap=p("parent_high","UP",150,15,25)
        self.open={"anchor":self.a,"cap":self.cap,"birth":55,"cut":58}
        self.closed={"anchor":self.a}
        self.b={O:60,"close":135}
        self.outer={"id":"orig-bos","allocation_cut":9}
        self.event={"kind":"BOS","protection":p("local_low","DOWN",115),
                    "target":p("local_high","UP",130)}

    def scope(self,event=None,opened=None,closed=None,previous=None,wick=False,gap=False,role="inner"):
        return parent_context(role,self.b,event or self.event,opened or self.open,
                              closed or self.closed,previous,wick,gap,self.outer)

    def test_nested_break_preserves_original_parent_across_continuations(self):
        parent,scope,_=self.scope()
        self.assertEqual((parent["known_at"],scope),(9,"INTERNAL_CANDIDATE"))
        self.assertEqual(parent["allocation_event_id"],"orig-bos")
        self.assertEqual(self.scope(role="outer")[1],"EXTERNAL_CANDIDATE")

    def test_outside_future_and_parent_change_are_not_external_promotions(self):
        e={**self.event,"target":p("outside","UP",150)}
        self.assertEqual(self.scope(event=e)[1:],("UNKNOWN","NOT_STRICTLY_INSIDE_PARENT"))
        future={**self.open,"cap":p("late","UP",150,15,61)}
        self.assertEqual(self.scope(opened=future)[1:],("UNKNOWN","OUTER_CONTEXT_NOT_KNOWN_AT_OPEN"))
        self.assertEqual(self.scope(closed={"anchor":None})[1:],("UNKNOWN","PARENT_ANCHOR_NOT_PRESERVED"))

    def test_choch_requires_previous_same_parent_and_is_not_external(self):
        e={**self.event,"kind":"CHOCH","target":self.event["protection"]}
        self.assertEqual(self.scope(event=e)[1],"UNKNOWN")
        parent,scope,_=self.scope()
        self.assertEqual(self.scope(event=e,previous={"scope":scope,"parent":parent})[1:],
                         ("INTERNAL_CANDIDATE","OWN_INTERNAL_ANCHOR_CROSS"))

    def test_path_gap_or_prior_breach_cannot_grant_authority(self):
        self.assertEqual(self.scope(wick=True)[1:],("UNKNOWN","ORIGIN_WICK_BREACHED_BEFORE_BOS"))
        self.assertEqual(self.scope(gap=True,role="outer")[1:],("UNKNOWN","UNRESOLVED_PATH"))
