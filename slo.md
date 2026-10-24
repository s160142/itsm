---
lab3_slo:
  service: svcdesk
  route: /kb/search
  window: 30d
  slis:
    availability:
      objective: 0.99
      good: 'sum(rate(http_server_request_duration_seconds_count{job="svcdesk", http_route="/kb/search", http_response_status_code!~"5.."}[5m]))'
      valid: 'sum(rate(http_server_request_duration_seconds_count{job="svcdesk", http_route="/kb/search"}[5m]))'
      error_budget: {fraction: 0.01, minutes: 432}
    latency:
      objective: 0.95
      threshold_seconds: 0.075
      good: 'sum(rate(http_server_request_duration_seconds_bucket{job="svcdesk", http_route="/kb/search", le="0.075"}[5m]))'
      valid: 'sum(rate(http_server_request_duration_seconds_count{job="svcdesk", http_route="/kb/search"}[5m]))'
      error_budget: {fraction: 0.05, minutes: 2160}
  alerts:
    - {alert: KbSearchAvailabilityFastBurn, sli: availability, burn_rate: 14.4, long_window: 1h, short_window: 5m}
    - {alert: KbSearchAvailabilitySlowBurn, sli: availability, burn_rate: 6, long_window: 6h, short_window: 30m}
---
<!-- ai-generated: 60% - SLO values and reasoning drafted by AI from Lab 3 measurements -->

# SLO for `GET /kb/search`

## Availability

The SLI is the share of `/kb/search` requests that do not return a 5xx response. The objective is 99% over 30 days, giving an error budget of 1%, or 432 minutes. The two 60-second load runs each returned 8 status-502 responses out of 2,399 total, about 0.33%. That short sample is not a monthly failure-rate estimate, but it shows why a 99.9% objective would leave too little room for the upstream's own intermittent failures, which `svcdesk` cannot repair. A 99% target leaves a measurable margin while still treating sustained upstream failure as an SLO violation.

## Latency

The SLI is the share of `/kb/search` requests completed within 75 ms. The objective is 95%, so the 30-day error budget is 5%, or 2,160 minutes. The two measured p95 values were 59.5 ms and 66.9 ms; 75 ms is slightly above both and is an exposed histogram boundary, so the SLI counts observations at the threshold without interpolation. The measured p99 values, 154.2 ms and 160.1 ms, show a distinct slower tail. The objective allows a limited tail above 75 ms rather than claiming that all upstream searches are fast.

## Alerts

| alert | SLI | burn rate | long / short window | budget spent when it fires | severity: page or chat |
|---|---|---:|---|---|---|
| `KbSearchAvailabilityFastBurn` | availability | 14.4 | 1h / 5m | 14.4% of valid requests fail; the 30-day budget is exhausted in about 50 hours if sustained | P1, page |
| `KbSearchAvailabilitySlowBurn` | availability | 6 | 6h / 30m | 6% of valid requests fail; the 30-day budget is exhausted in 5 days if sustained | P2, chat |

Both rules require the long- and short-window burn ratios to exceed their thresholds. The fast P1 alert warrants waking someone: at that rate, waiting 12 hours would expose about 14.4% of requests to failure and consume roughly 24% of the monthly error budget. The slower P2 alert goes to chat rather than the pager; a 12-hour delay at its rate would expose about 6% of requests to failure and consume about 10% of the budget. The distinction reserves overnight pages for rapidly worsening user impact while still making slower degradation visible.

## Buckets

The ladder has 20 finite boundaries. Around the first measured p99, 154.2 ms, the ±10% band is 138.78–169.62 ms. It crosses three buckets: (0.135, 0.15], (0.15, 0.165], and (0.165, 0.18], each 15 ms wide. That is 10.8% of the band's lower edge, below the 20% limit. The second run's p99, 160.1 ms, remained in (0.15, 0.165], whose width is 9.4% of that p99; the measured histogram p99 was 162.0 ms, about 1.2% higher. The remaining boundaries retain useful coverage below the slow mode and across longer outliers without spending more than the 30-boundary limit.
