---
lab3_first_draft:
  source: ai
  tool: "2026-10-10"
  ladder: [0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1, 2.5, 5, 7.5, 10]
  verdict: refuted
  evidence: {p99_seconds: TODO, bucket: [TODO, TODO], relative_width: TODO}
lab3_flawed_ladder:
  verdict: refuted
  evidence: {p99_seconds: TODO, bucket: [TODO, TODO], relative_width: TODO}
---
<!-- ai-generated: 80% - initial prompt and response drafted by AI; evidence and analysis are pending measurement -->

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

TODO: after `./itsmlab.sh load 3`, record the measured p99, containing bucket, relative width, and verdict arithmetic.

## The draft alert rule

TODO: after designing the final SLO and alerts, explain what was kept or changed from the assistant's example.

## Verdict on the instructor's flawed ladder

TODO: after measurement, record the p99, containing bucket, relative width, and why the instructor's ladder is refuted.
