# CONCENTRATOR — Lot 07 / v1.6

Deterministic offline prototype; inherited stores remain unchanged. See [French guide](README.md) for all commands and precise limits.

```sh
python -m pip install -r requirements.txt -r industrial_mining/requirements.txt
python -m unittest discover -s tests -v
python registry.py ingest examples/lot07/concentrator.batch.json --store ./demo-registry
python -m concentrator run --registry-store ./demo-registry --output ./concentrates
python -m concentrator run --registry-store ./registry-store --mining-store ./industrial-store --output ./concentrates
python -m concentrator verify ./concentrates/<sha256>.json
```

At least one input store is required; pause both writers for cross-store consistency. Output `concentrate.v1` is an atomic, content-addressed JSON snapshot. It groups identical NFC/whitespace-normalized claims by route, preserving originals, provenance, licenses, statuses and links; it does not establish semantic equivalence or source independence. Eleven heuristic functional families, fifteen explicitly supported unit dimensions, decimal normalization, and lexical Jaccard suggestions (>=0.8, at least five shared words). Absolute temperature must be explicitly identified. Unknown/ambiguous units, ranges and uncertainties are retained rather than guessed. Provide numeric strings for original decimal precision beyond Python float decoding. Measurement differences under textually matching conditions are review candidates, not proven contradictions. No free-text measurement extraction, semantic deduplication, translation or claim promotion.

`terril` preserves residual references and unresolved measurements; `isolation` keeps quarantine separate. Reverse automatic ingestion by Lot 06 is not yet implemented. `pending_tasks` is the separate, hash-checked documentary dispatch queue, not generated claims; original documents remain in the industrial store. Input integrity and reference consistency are checked; notice/recovery payloads are not recomputed from originals. Snapshot verification is integrity-only, not a signature or scientific validation.

Structural candidate density is counted per MiB of batch JSON, not original documents. It counts candidates with a declared function and a next check, including hypotheses and unverified claims. Distinct groups, status, unit and residue counts are also reported. No real-world yield is claimed. Bounds: 1,000 records, batches and tasks each; 16 MiB registry input, 16 MiB dispatch payloads, 64 MiB verified blobs; fail on exceedance. Lexical links capped at 1,000, explicitly flagged when truncated. No incremental large-scale processing, LLM invocation, network operation or deployment. Local synthetic tests only.
