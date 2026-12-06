import copy
import unittest
from operations.hermeneutica import audit,cues,digest
from operations.test_propagation import fixture as graph

def fixture():
    prop=graph()
    prop["mentions"]=prop["mentions"][:1];prop["transmissions"]=[]
    text="Selon le rapport, ce phénomène pourrait être possible. Aucune preuve concluante."
    quote="ce phénomène pourrait être possible"
    lo=text.index(quote);hi=lo+len(quote)
    f=dict(claim_id="c1",speaker_chain=["reporter","report"],voice="reported",modality="possible",polarity="positive",stance="neutral",qualifiers=["selon le rapport"])
    return dict(schema="lf.skywatch.hermeneutica.v1",propagation=prop,snapshots=[dict(source_id="primary",text=text,sha256=digest(text))],
                annotations=[dict(mention_id="a",span=[lo,hi],context_span=[0,len(text)],frame=copy.deepcopy(f))],
                proposals=[dict(id="p1",mention_id="a",mode="paraphrase",text="Selon le rapport, ce phénomène est possible. Aucune preuve concluante.",frame=copy.deepcopy(f))])
def flags(f):return audit(f)["proposals"][0]["review_flags"]
class HermeneuticaTests(unittest.TestCase):
    def test_hash_and_context(self):
        f=fixture();r=audit(f);a=r["annotations"][0];s=f["snapshots"][0]["text"];lo,hi=a["span"]
        self.assertEqual(a["passage_sha256"],digest(s[lo:hi]))
        self.assertIn("evidence-limitation",a["outside_passage_cues"])
        self.assertEqual(r["annotation_count"],1)
        self.assertNotIn(s,str(r))
    def test_tamper(self):
        f=fixture();f["snapshots"][0]["text"]+="!"
        with self.assertRaises(ValueError):audit(f)
    def test_span(self):
        f=fixture();f["annotations"][0]["span"]=[-1,4]
        with self.assertRaises(ValueError):audit(f)
    def test_context_crop(self):
        f=fixture();f["annotations"][0]["context_span"]=f["annotations"][0]["span"]
        with self.assertRaises(ValueError):audit(f)
    def test_context_excludes_span(self):
        f=fixture();f["annotations"][0]["context_span"]=[0,5]
        with self.assertRaises(ValueError):audit(f)
    def test_exact_quote(self):
        f=fixture();p=f["proposals"][0];p["mode"]="quotation";lo,hi=f["annotations"][0]["span"];p["text"]=f["snapshots"][0]["text"][lo:hi]
        self.assertNotIn("quotation-mismatch",flags(f))
        p["text"]+="!"
        self.assertIn("quotation-mismatch",flags(f))
    def test_attribution(self):
        f=fixture();f["proposals"][0]["frame"]["speaker_chain"]=["reporter"];f["proposals"][0]["frame"]["voice"]="author"
        self.assertIn("attribution-change-review",flags(f));self.assertIn("voice-change-review",flags(f))
    def test_hedge(self):
        f=fixture();f["proposals"][0]["frame"]["modality"]="asserted"
        self.assertIn("certainty-increase-review",flags(f))
    def test_unknown_modality(self):
        f=fixture();f["proposals"][0]["frame"]["modality"]="unknown"
        self.assertIn("modality-change-review",flags(f))
    def test_negation(self):
        f=fixture();f["proposals"][0]["frame"]["polarity"]="negative"
        self.assertIn("polarity-change-review",flags(f))
    def test_stance(self):
        f=fixture();f["proposals"][0]["frame"]["stance"]="contradicts"
        self.assertIn("stance-change-review",flags(f))
    def test_claim(self):
        f=fixture();f["proposals"][0]["frame"]["claim_id"]="c2"
        self.assertIn("claim-change-review",flags(f))
    def test_qualifier(self):
        f=fixture();f["proposals"][0]["frame"]["qualifiers"]=["new limitation"]
        self.assertIn("qualifier-loss-review",flags(f));self.assertIn("qualifier-addition-review",flags(f))
    def test_lexical_screen(self):
        self.assertIn("uncertainty",cues("It might be possible."))
        self.assertIn("reported-speech",cues("D’après le rapport."))
        self.assertIn("evidence-limitation",cues("No evidence was established."))
        self.assertIn("negation",cues("Ce n’est pas confirmé."))
        self.assertIn("conditional",cues("Il pourrait le faire."))
    def test_context_omission(self):
        f=fixture();f["proposals"][0]["text"]="Le phénomène existe."
        self.assertIn("context-cue-omission-review",flags(f));self.assertIn("lexical-cue-loss-review",flags(f))
    def test_annotation_conflict(self):
        f=fixture();f["annotations"][0]["frame"]["modality"]="asserted"
        with self.assertRaises(ValueError):audit(f)
    def test_missing_annotation(self):
        f=fixture();f["annotations"]=[]
        with self.assertRaises(ValueError):audit(f)
    def test_missing_reported_speaker(self):
        f=fixture();f["proposals"][0]["frame"]["speaker_chain"]=["reporter"]
        with self.assertRaises(ValueError):audit(f)
    def test_private(self):
        f=fixture();f["propagation"]["chronology"]["sources"][0]["visibility"]="private"
        with self.assertRaises(ValueError):audit(f)
    def test_no_promotion(self):
        f=fixture();p=f["proposals"][0];p["text"]=f["snapshots"][0]["text"]
        self.assertEqual(audit(f)["proposals"][0]["status"],"no-structural-discrepancy-detected")
        self.assertIn("No semantic equivalence",audit(f)["scope"])
if __name__=="__main__":unittest.main()
