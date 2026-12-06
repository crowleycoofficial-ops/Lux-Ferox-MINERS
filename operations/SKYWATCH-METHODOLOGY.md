# SKYWatch — documentary evidence and information mediation

Public source registry and scholarly discovery queries. These are source pointers, not endorsements, observations, or verified findings. The registry does not contain shared-drive identifiers, private editorial drafts, contact details or private communications. Research in restricted corpora must be performed separately under the applicable access and publication permissions.

## Evidence layers

Physical: observations and measurement uncertainty. Technology: scientific literature, distinguishing proposals and demonstrated results. Institutional: dated statements, administrative records and archival provenance. Information: framing, attribution, transmission, correction and source independence. Methodology: reproducibility and uncertainty. A source may be relevant to several layers; a catalogue entry or institutional statement does not establish a physical claim. Do not infer independence from multiple copies of the same primary source.

For subsequent case analysis record the event date separately from publication date, cited source and version, direct versus indirect evidence, known limitations, competing hypotheses, and explicit unknowns. Keep source authenticity separate from claim assessment. Missing information is not proof of any proposed explanation. Do not publish shared documents automatically. No acquisition of private conversations or operational sensor information is configured.

Run `python3 -m unittest -v operations.test_skywatch_sources` and `python3 operations/skywatch_sources.py`. The existing weekly collector now also runs four bounded scholarly metadata searches, reported under methodology_searches; the archived MAGNUM OPUS distribution is unchanged.
