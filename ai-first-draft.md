---
lab3_first_draft:
  source: ai
  tool: "2026-10-10"
  ladder: [0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1, 2.5, 5, 7.5, 10]
  verdict: refuted
  evidence: {p99_seconds: 0.1542, bucket: [0.1, 0.25], relative_width: 0.973}
lab3_flawed_ladder:
  verdict: refuted
  evidence: {p99_seconds: 0.1542, bucket: [0.04, 0.5], relative_width: 2.983}
---
<!-- ai-generated: 80% - initial exchange AI-generated; measurement evidence and analysis drafted from the student's load output -->

## Prompt

Design an initial Prometheus histogram bucket ladder, in seconds, for a Python `svcdesk` endpoint `GET /kb/search` that calls a variable-latency upstream knowledge-base index. Before any profile measurements are available, suggest a generic ladder and one multiwindow, multi-burn-rate availability alert rule. State assumptions and do not claim the ladder resolves the actual p99 without measurement.

## Answer

No measurements of the `kb-index` profile are available yet, so this is only a starting point. For the histogram, use the Python Prometheus client's default finite boundaries in seconds: `[0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1, 2.5, 5, 7.5, 10]`. This covers a broad range, but the wider intervals may make a p99 estimate imprecise; measure the real profile and redesign the ladder around its p99 before relying on it.

Assuming a 99% availability objective, an example fast-burn alert can compare the `/kb/search` 5xx fraction over both a one-hour and a five-minute window against `14.4 * (1 - 0.99)`. The long and short windows must both exceed the threshold:

```promql
(
  sum(rate(http_server_request_duration_seconds_count{job="svcdesk", http_route="/kb/search", http_response_status_code=~"5.."}[1h]))
  /
  sum(rate(http_server_request_duration_seconds_count{job="svcdesk", http_route="/kb/search"}[1h]))
) > 14.4 * (1 - 0.99)
and
(
  sum(rate(http_server_request_duration_seconds_count{job="svcdesk", http_route="/kb/search", http_response_status_code=~"5.."}[5m]))
  /
  sum(rate(http_server_request_duration_seconds_count{job="svcdesk", http_route="/kb/search"}[5m]))
) > 14.4 * (1 - 0.99)
```

Treat this as an example, not a finished SLO decision: choose the final objective, windows, threshold and severity from the service's measured behavior and the lab rules. The bucket ladder above is deliberately unvalidated and should be judged against the measured p99.

## Verdict on the draft ladder

The first `./itsmlab.sh load 3` measured p99 (q) at 0.1542 s. The default ladder places it in (0.1, 0.25], whose width is (0.25 - 0.1) / 0.1542 = 0.973 of q, so it does not resolve q under M-11. The histogram's own p99 was 0.1963 s, 27.3% above q, outside M-12's 25% tolerance. The ladder's verdict is therefore refuted.

## The draft alert rule

The example's 99% objective and 14.4 burn rate were retained in `KbSearchAvailabilityFastBurn`, with its 1h and 5m windows and P1 severity. I added `KbSearchAvailabilitySlowBurn` at burn rate 6 over 6h and 30m with P2 severity. Both rules filter `/kb/search` and use the availability SLI; `promtool` tests and the checker probes are the validation for their behavior.

## Verdict on the instructor's flawed ladder

At the same measured q of 0.1542 s, the instructor's ladder places the p99 in (0.04, 0.5]. Its width is (0.5 - 0.04) / 0.1542 = 2.983 of q, so it is far above the 0.20 limit and is refuted. The `kb-index` direct p99 was 0.1526 s; the proxied q is 1.0% higher. The run returned 2,399 HTTP responses (2,391 status 200 and 8 status 502).

After replacing the default buckets with the designed 20-boundary ladder, a second run measured q = 0.1601 s and the histogram's own p99 = 0.1620 s, a 1.2% difference. The bucket containing q was (0.15, 0.165], 9.4% of q wide; the designed ladder resolved q.
