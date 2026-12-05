# Lot 05 — Industrial Mining / v1.4

Cumulative extension. The fifteen skills, original contracts and previous engines are unchanged. This is a local prototype, not a deployed service. Network access is opt-in. The French guide provides complete CLI examples and operational details; commands are identical in both languages.

Install on Linux or a remote POSIX container with persistent storage, Python 3.10+, SQLite FTS5: `python -m pip install -r requirements.txt -r industrial_mining/requirements.txt`. Run `python -m unittest discover -s tests -v`. PyMuPDF is optional for PDF extraction (AGPLv3 or commercial license; verify obligations). The PDF tests require it.

## Sources and scheduling

Ten inherited network adapters plus EPO OPS (externally obtained OAuth bearer token via `EPO_OPS_TOKEN`), NVIDIA and SIGGRAPH bibliographic candidates via Crossref affiliation/container-title queries. These two are not direct site connectors and coverage is not exhaustive. WIPO, Hackster and Instructables support authorized local imports only. No bulk scraping of PATENTSCOPE. No link following or redirects. EPO token acquisition and renewal are external; no live validation.

`python -m industrial_mining --store ./industrial-store sources` lists sources. Use `add SOURCE QUERY --limit 5 --pages 2` and `tick --online --workers 4 --daily 40 --max-requests 4` after the shared CLI prefix. Offline is default. One SQLite writer, bounded network threads, at most one page per host per tick, max 8 workers. Persistent rolling 24-hour host quota (default 40 attempts), shared by Crossref and its proxies. Reservations count before sending, including crashes; pages advance only after success. 429/503 honor Retry-After with a 60-second minimum. Socket timeouts are not a global deadline. Provider-specific quotas may be stricter; no cross-store or previous-engine quota coordination. External scheduling needed; no background service or exactly-once network guarantee.

## Document analysis and recovery

Use `import SOURCE FORMAT PATH --locator LOCATOR --license UNKNOWN` or `import-deep OLD_STORE DOCUMENT_ID`, then `assay DOCUMENT_ID`, `show ASSAY_ID`, `search QUERY`, `verify`. Import-deep reads the old DB without modifying it and checks source SHA-256. Full PDF/XML downloading remains in lot 04. File size cap 24 MiB. PDF extracts page text, heuristic tables, image metadata and candidate equation lines, with limits. XML extracts text, tagged tables, formula XML, captions and references; attachments are not downloaded. CSV and UTF-8 text are bounded. No OCR, figure interpretation, guaranteed table/LaTeX reconstruction, or semantic scientific verification. Original bytes are retained. The bounded subprocess is not a security sandbox; use an unprivileged network-disabled container for untrusted inputs.

Assay JSON (`assay.v1`) retains source hash, provenance and declared license. Routes: ore (unverified extraction), mixed (partial), tailings (failed or no text). Raw failed API responses received within limits are preserved. Search uses FTS5. Verification checks hash and referential integrity, not scientific truth or authenticity. Conversion to `miner.batch.v1` remains manual. See French guide for exact limits, commands, source references and caveats. Local fixture and synthetic PDF tests only; no source is certified live, no deployment or skill installation performed.
