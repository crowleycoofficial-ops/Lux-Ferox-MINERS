import unittest
from operations.chronology import audit,interval,compare

def d(p,v):return {"precision":p,"value":v}
def fixture():
    sources=[dict(id="s",url="https://example.org/report",title="Synthetic report",publication_date=None,kind="primary-document",visibility="public",origin_group=None,origin_status="unknown")]
    def event(key,stage,date):
        return dict(id=key,claim_id=None,stage=stage,label="Synthetic "+stage,dates=[dict(date=date,source_id="s",locator="p. 1")])
    return dict(schema="lf.skywatch.chronology.v1",sources=sources,claims=[],events=[
        event("e","event",d("year","2000")),event("r","public-release",d("month","2020-02")),event("m","media-report",d("day","2020-03-01"))],
        relations=[dict(earlier="e",later="r",source_id="s",locator="p. 2"),dict(earlier="r",later="m",source_id="s",locator="p. 3")])
class ChronologyTests(unittest.TestCase):
    def test_leap_month(self):
        self.assertEqual(interval(d("month","2020-02"))[1].isoformat(),"2020-02-29")
    def test_invalid_date(self):
        for x in [d("day","2021-02-29"),d("month","2020-13"),d("year","0000"),d("range",["2020-02-01","2020-01-01"]),d("unknown","2020")]:
            with self.assertRaises(ValueError):interval(x)
    def test_separate_stages(self):
        r=audit(fixture());self.assertEqual(r["event_count"],3);self.assertEqual(r["relation_states"],{"compatible":2})
        self.assertFalse(r["order_cycle_detected"])
    def test_unknown(self):
        f=fixture();f["events"][0]["dates"][0]["date"]=d("unknown",None)
        self.assertEqual(audit(f)["relations"][0]["state"],"unknown")
    def test_conflict(self):
        f=fixture();f["events"][0]["dates"].append(dict(date=d("year","2001"),source_id="s",locator="p. 4"))
        r=audit(f);self.assertEqual(r["events"][0]["date_state"],"conflicting-dates");self.assertIsNone(r["events"][0]["asserted_range"])
    def test_no_fake_precision(self):
        f=fixture();f["events"][0]["dates"].append(dict(date=d("day","2000-02-01"),source_id="s",locator="p. 4"))
        self.assertEqual(audit(f)["events"][0]["asserted_range"],["2000-01-01","2000-12-31"])
    def test_reverse(self):
        f=fixture();f["events"][0]["dates"][0]["date"]=d("year","2021")
        self.assertEqual(audit(f)["relations"][0]["state"],"contradicted")
    def test_same_day(self):
        f=fixture();f["events"][1]["dates"][0]["date"]=d("day","2020-03-01")
        self.assertEqual(audit(f)["relations"][1]["state"],"same-day-order-unknown")
    def test_overlap(self):
        self.assertEqual(compare(interval(d("year","2020")),interval(d("month","2020-02"))),"overlap-or-undetermined")
    def test_cycle(self):
        f=fixture();f["relations"].append(dict(earlier="m",later="e",source_id="s",locator="p. 4"))
        self.assertTrue(audit(f)["order_cycle_detected"])
    def test_indirect_reverse(self):
        f=fixture();f["events"][0]["dates"][0]["date"]=d("year","2021");f["events"][1]["dates"][0]["date"]=d("unknown",None)
        self.assertEqual(audit(f)["indirect_reverse_order"],[{"earlier":"e","later":"m"}])
    def test_missing_source(self):
        f=fixture();f["events"][0]["dates"][0]["source_id"]="missing"
        with self.assertRaises(ValueError):audit(f)
    def test_no_causal_relation(self):
        f=fixture();f["relations"][0]["causes"]=True
        with self.assertRaises(ValueError):audit(f)
    def test_no_private(self):
        f=fixture();f["sources"][0]["visibility"]="private"
        with self.assertRaises(ValueError):audit(f)
    def test_missing_claim(self):
        f=fixture();f["events"][0]["claim_id"]="missing"
        with self.assertRaises(ValueError):audit(f)
if __name__=="__main__":unittest.main()
