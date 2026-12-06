import unittest
from operations.propagation import audit

def fixture():
    sources=[]
    for k,pub,origin in (("primary","2020-01-01","one"),("copy","2020-01-02","two"),("translation","2020-01-03","three"),("unknown","2020-01-04",None)):
        sources.append(dict(id=k,url="https://example.org/"+k,title=k,publication_date=pub,kind="primary-document" if k=="primary" else "secondary-report",visibility="public",origin_group=origin,origin_status="traced" if origin else "unknown"))
    claims=[dict(id=k,statement="Synthetic statement "+k,layer="information",event_date=None,status="unassessed",evidence=[],limitations=["Synthetic fixture"],alternatives=[]) for k in ("c1","c2")]
    def mention(key,source,modality="possible"):
        return dict(id=key,source_id=source,claim_id="c1",event_id=None,locator="paragraph 1",modality=modality,stance="neutral")
    def edge(a,b,k):
        return {"from":a,"to":b,"kind":k,"citation_source_id":"copy","citation_locator":"paragraph 2"}
    return dict(schema="lf.skywatch.propagation.v1",chronology=dict(schema="lf.skywatch.chronology.v1",sources=sources,claims=claims,events=[],relations=[]),
                mentions=[mention("a","primary"),mention("b","copy","asserted"),mention("c","translation"),mention("d","unknown")],
                transmissions=[edge("a","b","paraphrase"),edge("b","c","translation")])
class PropagationTests(unittest.TestCase):
    def test_derivation(self):
        r=audit(fixture());self.assertEqual(r["claim_summaries"][0]["distinct_sources"],4)
        self.assertEqual(r["claim_summaries"][0]["graph_root_mentions"],2)
        self.assertEqual(r["claim_summaries"][0]["declared_root_groups"],1)
        self.assertEqual(r["mentions"][2]["graph_root_mentions"],["a"])
    def test_escalation(self):
        self.assertEqual(audit(fixture())["review_flags"]["certainty-increase-review"],1)
    def test_unknown_origin(self):
        self.assertEqual(audit(fixture())["mentions"][3]["unknown_origin_roots"],1)
    def test_claim_change(self):
        f=fixture();f["mentions"][1]["claim_id"]="c2"
        self.assertEqual(audit(f)["review_flags"]["claim-change-review"],2)
        self.assertNotIn("certainty-increase-review",audit(f)["review_flags"])
    def test_stance_change(self):
        f=fixture();f["mentions"][1]["stance"]="contradicts"
        self.assertEqual(audit(f)["review_flags"]["stance-change-review"],2)
    def test_reverse(self):
        f=fixture();f["chronology"]["sources"][0]["publication_date"]="2021-01-01"
        self.assertEqual(audit(f)["review_flags"]["reverse-publication-order-review"],1)
    def test_cycle(self):
        f=fixture();f["transmissions"].append({"from":"c","to":"a","kind":"quotation","citation_source_id":"primary","citation_locator":"p.3"})
        r=audit(f);self.assertTrue(r["cycle_detected"]);self.assertEqual(r["cycle_or_downstream_nodes"],["a","b","c"])
        self.assertIsNone(r["claim_summaries"][0]["declared_root_groups"])
    def test_multiple_parents(self):
        f=fixture();f["transmissions"].append({"from":"d","to":"c","kind":"summary","citation_source_id":"translation","citation_locator":"p.4"})
        self.assertEqual(audit(f)["mentions"][2]["graph_root_mentions"],["a","d"])
    def test_missing_citation(self):
        f=fixture();f["transmissions"][0]["citation_locator"]=""
        with self.assertRaises(ValueError):audit(f)
    def test_duplicate(self):
        f=fixture();f["transmissions"].append(f["transmissions"][0].copy())
        with self.assertRaises(ValueError):audit(f)
    def test_duplicate_mention(self):
        f=fixture();f["mentions"].append(dict(f["mentions"][0],id="duplicate"))
        with self.assertRaises(ValueError):audit(f)
    def test_no_inferred_link(self):
        f=fixture();f["transmissions"]=[]
        self.assertEqual(audit(f)["claim_summaries"][0]["graph_root_mentions"],4)
        self.assertIn("No automatic",audit(f)["scope"])
    def test_private(self):
        f=fixture();f["chronology"]["sources"][0]["visibility"]="private"
        with self.assertRaises(ValueError):audit(f)
    def test_unknown_event(self):
        f=fixture();f["mentions"][0]["event_id"]="unknown"
        with self.assertRaises(ValueError):audit(f)
    def test_chronology_binding(self):
        f=fixture();f["chronology"]["events"]=[dict(id="pub",claim_id="c1",stage="public-release",label="Synthetic release",dates=[dict(date=dict(precision="year",value="2021"),source_id="primary",locator="p.1")])]
        f["mentions"][0]["event_id"]="pub"
        self.assertEqual(audit(f)["transmissions"][0]["temporal_order"],"after")
        f["mentions"][1]["event_id"]="pub"
        with self.assertRaises(ValueError):audit(f)
    def test_no_causal_or_audience_fields(self):
        f=fixture();f["transmissions"][0]["audience"]=100
        with self.assertRaises(ValueError):audit(f)
if __name__=="__main__":unittest.main()
