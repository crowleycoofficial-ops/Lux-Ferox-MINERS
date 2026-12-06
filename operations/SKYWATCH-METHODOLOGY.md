# SKYWatch — documentary evidence and information mediation

Public source registry and scholarly discovery queries. These are source pointers, not endorsements, observations, or verified findings. The registry does not contain shared-drive identifiers, private editorial drafts, contact details or private communications. Research in restricted corpora must be performed separately under the applicable access and publication permissions.

## Evidence layers

Physical: observations and measurement uncertainty. Technology: scientific literature, distinguishing proposals and demonstrated results. Institutional: dated statements, administrative records and archival provenance. Information: framing, attribution, transmission, correction and source independence. Methodology: reproducibility and uncertainty. A source may be relevant to several layers; a catalogue entry or institutional statement does not establish a physical claim. Do not infer independence from multiple copies of the same primary source.

For subsequent case analysis record the event date separately from publication date, cited source and version, direct versus indirect evidence, known limitations, competing hypotheses, and explicit unknowns. Keep source authenticity separate from claim assessment. Missing information is not proof of any proposed explanation. Do not publish shared documents automatically. No acquisition of private conversations or operational sensor information is configured.

Run `python3 -m unittest -v operations.test_skywatch_sources` and `python3 operations/skywatch_sources.py`. The existing weekly collector now also runs four bounded scholarly metadata searches, reported under methodology_searches; the archived MAGNUM OPUS distribution is unchanged.

## Claim audit (offline)

`operations.claim_audit.audit` validates a public-source claim envelope and counts distinct traced source origins, not independent confirmations. Unknown origins are explicitly counted and never counted as distinct traced origins. A documented institutional or information statement requires a cited primary document; the state does not authenticate the document or establish physical truth. A physical claim cannot be promoted by this audit. Evidence links need a precise locator and an explicit relation (supports, contradicts, context). Event date and publication date are separate; unknown dates are null. Limitations are mandatory. The validator checks structure and declared visibility, not actual permission or source authenticity; review publication authorization before exporting any real data. Only synthetic fixtures are shipped.

## Chronology (offline)

`operations.chronology.audit` accepts a lf.skywatch.chronology.v1 envelope with sources, claims, events and relations. Each event has an identifier, optional existing claim_id, stage, label and attributed date assertions (date: {precision,value}, source_id, locator). Date values support exact days, months, years, inclusive explicit ranges and unknown/null. Relations assert earlier/later with a source and locator; no causal relationships are inferred. Stages are distinct and never automatically ordered: classification, declassification, release and reporting are separate. Conflicting date assertions remain unresolved; compatible assertions use the outer interval, not artificial precision. Same-day order remains unknown. Reports flag reverse order, cycles (including downstream nodes), and definite reverse ordering of indirect endpoints. There is no timestamp inference from file metadata. Inputs are reviewed public-source declarations, not automatically verified public permissions or authenticated claims. Only synthetic tests are committed; restricted materials stay at source.
