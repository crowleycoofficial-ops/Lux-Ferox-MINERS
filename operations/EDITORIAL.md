# Editorial exchange

The independent Substack archive on Lux Ferox is imported into a distinct public editorial registry, never into scientific evidence, training data or SKYWatch observation records. The adapter verifies the SHA-256 and length against the published website manifest and rejects unknown schemas, sources, duplicate IDs and promotion claims. It preserves titles, dates, topic labels, coverage and full-text hashes; no article bodies are copied into MINERS. Schedule: every six hours, or manual dispatch. The first collection requires the website's `substack-miners.json` and corresponding manifest to be deployed.

Test: `python3 -m unittest operations.test_collect_editorial -v`.
