# Lot 04 — Deep mining (v1.3)

Independent extension of the v1.2 `mining` engine. The original registry, 15 skills and `miner.batch.v1` remain unchanged. Metadata is not a validated scientific claim. Run on Linux/POSIX or a hosted container with Python 3.10+ and SQLite FTS5, using persistent storage.

See the French guide for exact CLI commands. `python -m deep_mining --store ./deep-store sources` lists ten adapters and six pending sources. `add`, `run`, `document`, `search`, `records`, `prospects`, `events`, `campaigns`, and `verify` support bounded campaigns, resume, raw content storage, provenance and local search. Network access is opt-in (`--online`). Maximum 25 results/page, 20 pages/campaign, 20 attempts/invocation, 4 MiB metadata response, 24 MiB document. Socket timeouts are not total execution deadlines. Periodic triggering is external; coordinate quotas with the original engine.

Ten adapters: Crossref, OpenAlex, Zenodo, arXiv, HAL, Europe PMC, GitHub, Internet Archive, Software Heritage and NASA NTRS. The last two have experimental paging parameters. OpenAlex credentials and quotas require verification. EPO OPS, WIPO, Hackster, Instructables, NVIDIA Research and SIGGRAPH remain candidates, not implemented connectors.

Full-document paths: public arXiv PDFs are stored as bytes (no PDF text extraction; license unknown by default); Europe PMC open-access PMCID XML body text is indexed with declared license metadata. Figures and supplements are not fetched. Other sources provide metadata only. No arbitrary URL fetch, redirect following, or access-control bypass. License declarations are not legal clearance to redistribute.

Incomplete records enter tailings; malformed received responses remain stored with SHA-256 and event provenance. Identical byte blobs are deduplicated, occurrences remain separate. Candidate hosts are collected but never crawled automatically. Integrity checks cover referenced bytes and foreign keys, not scientific authenticity. Errors before receipt have no blob. External content is untrusted data.

All ten actual connectivity probes failed DNS resolution in the build environment (`LIVE_PROBE.json`). No live campaign or deployment succeeded. Offline fixtures are not a substitute for live validation. See `TEST_REPORT.txt` for executed tests and the French guide for source documentation.
