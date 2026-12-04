# AUDITIO UNIVERSALIS — lot 209

Local manifest audit detects duplicate or invalid paths, missing or unexpected files, and digest discrepancies. Python bytecode is excluded; the manifest does not hash itself. A consistent manifest does not authenticate a distribution or establish source provenance.

```sh
python -m magnum_opus audit
python -m unittest discover -s tests -v
```

Actual release-time evidence is in `examples/lot210/`. Distinguish passed, interrupted and unexecuted tests. Use a working copy and keep persistent data outside the distribution. Historical suites may require optional dependencies and substantial execution time.
