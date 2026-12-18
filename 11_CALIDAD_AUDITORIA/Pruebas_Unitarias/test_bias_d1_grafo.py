from math import log
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"10_LABORATORIO/Experimentos"))
from bias_d1_grafo import DAY, construir, escala_2024, export_graphml


def bars(values):
    return [dict(high=h,low=l,close=c,open_broker_epoch=i*DAY,closed_by_broker_epoch=(i+1)*DAY)
            for i,(h,l,c) in enumerate(values,start=1)]


class BiasGraph(unittest.TestCase):
    def setUp(self):
        self.rows=bars([(101,99,100),(104,101,103),(104,100,103.8),(104,101,102),
                        (100,98,99),(101,99,100)])
        self.scale=log(1.01)

    def test_prefix_rebuild_and_real_graph_edges(self):
        whole=construir(self.rows,self.scale,"synthetic")
        for i,row in enumerate(self.rows,1):
            part=construir(self.rows[:i],self.scale,"synthetic")
            cut=row["closed_by_broker_epoch"]
            expect={k:v for k,v in whole["nodes"].items() if v["known_at"]<=cut}
            self.assertEqual(part["nodes"],expect)
            self.assertEqual(part["edges"],[e for e in whole["edges"] if e["from"] in expect])
            self.assertEqual(part["cards"],whole["cards"][:i])
        root=ET.fromstring(export_graphml(whole))
        self.assertEqual(len(root.findall(".//{*}node")),len(whole["nodes"]))
        self.assertEqual(len(root.findall(".//{*}edge")),len(whole["edges"]))
        for n in whole["cards"]:self.assertFalse(whole["nodes"][n]["entry_authorized"])

    def test_unverified_gap_never_promotes_a_reference(self):
        r=bars([(101,99,100),(104,101,103),(104,100,103.8),(104,101,102),
                (100,98,99),(101,99,100)])
        r[-1].update(open_broker_epoch=8*DAY,closed_by_broker_epoch=9*DAY)
        g=construir(r,self.scale,"synthetic")
        self.assertTrue(any(n["kind"]=="SALTO_NO_VERIFICADO" for n in g["nodes"].values()))
        last=g["nodes"][g["cards"][-1]]
        self.assertIsNone(last["bias"])
        self.assertNotEqual(last["status"],"ESTRUCTURA_LOCAL")

    def test_scale_refuses_post_calibration_and_out_of_order_rows(self):
        self.assertGreater(escala_2024(self.rows,0,8*DAY),0)
        with self.assertRaises(ValueError):escala_2024(self.rows,0,7*DAY)
        with self.assertRaises(ValueError):construir(list(reversed(self.rows)),self.scale,"synthetic")
