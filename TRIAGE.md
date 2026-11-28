---
lab5_triage:
  image: ghcr.io/s160142/itsm@sha256:9077c04406cf8b7b13648e6f8f96e1058cead13eb61b3476703d1b4b166f8a28           # the digest the image job printed on main, lower case (P-10)
  sarif_receipt: 490                                         # the issue number of the sarif receipt whose files are in bakeoff/sarif/ (P-10)
---
<!-- ai-generated: 33% -->
# Triage

The receipted SARIF reports two findings on the service itself, both from Semgrep. The other scanner findings are confined to the deliberately seeded `lab5-canary/` tree; the remaining Trivy exception is documented below.

| Tool | Rule | Decision | Reason |
|---|---|---|---|
| trivy | CVE-2025-47273 | ignore | Trivy reads setuptools 70.3.0 from pip's embedded BOM, while the image installs setuptools 84.2.1 in the Dockerfile. The ignore is limited to this CVE and expires 2027-01-15; recheck the package metadata and remove the exception when the stale BOM finding disappears. |
| semgrep | dockerfile.security.missing-user.missing-user | accept | Real finding at Dockerfile:38: Uvicorn runs as root. Accept this only for the course/lab image: Compose adds no privileged mode or capabilities and uses a named data volume. Before any deployment outside the lab, switch to an unprivileged user and make /data writable for it. |
| semgrep | python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected | false-positive | At src/svcdesk/kb.py:30-34 the URL base comes from operator configuration (Compose sets http://kb-index:8080), not the request. The user-controlled query is percent-encoded with quote(..., safe=''), so a request cannot supply a file:// scheme or change the upstream host. |

## Bake-off

The canary labels contain 11 defects. Gitleaks found 2 (TP), with 0 false positives (FP), 9 misses (FN), precision 1.0, recall 0.1818 and F1 0.3077. Grype also found 2, with 0 FP and 9 FN (precision 1.0, recall 0.1818, F1 0.3077). OSV-Scanner had the same counts and scores as Grype. Semgrep found 5, with 0 FP and 6 FN (precision 1.0, recall 0.4545, F1 0.625); it had the highest recall in this run. Trivy found 4, with 0 FP and 7 FN (precision 1.0, recall 0.3636, F1 0.5333). I would consider Semgrep as an additional reviewed gate because it detected the most labelled defects without a false alarm in this sample, while keeping the existing secret and dependency gates for their high-impact classes; this small result is not enough to claim Semgrep is generally superior. The perfect observed precision is encouraging but surprising beside the low recall: every scanner missed most of the set, and Grype and OSV-Scanner produced identical matrices. No scanner found A08 (weak crypto), A12 (access control) or C05 (secret). These misses span different classes but are all planted application/configuration defects rather than vulnerable package-manifest entries, illustrating the need for context-specific analysis as well as signatures. Every recall is only an upper bound on performance: the benchmark has 11 deliberately seeded examples, covers a narrow set of patterns and files, and says nothing about unseeded weaknesses or production prevalence.
