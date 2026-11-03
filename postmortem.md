---
lab4_postmortem:
  ticket: "1224ad8d-06a8-4ae3-865a-da2015a4ddb5"
  detecting_alert: ShopCheckoutErrors
  onset: 2026-10-12T07:05:45Z
  detection: 2026-10-12T07:09:19Z
  acknowledgement: 2026-10-12T07:10:07Z
  recovery: 2026-10-12T07:12:19Z
  mttd_seconds: 214
  mtta_seconds: 48
  mttr_seconds: 394
  identified_flags: [productCatalogFailure, adManualGc]
---
<!-- ai-generated: 60% - drafted with AI from the course recording, snapshot queries, and ticket -->

# Postmortem: Checkout errors with elevated ad latency

## Date

The recorded incident occurred on 12 October 2026; this reconstruction was prepared on 25 October 2026 from its snapshot and ticket.

## Authors

Prepared by Kacper Ławniczak as a reconstruction of the recorded on-call incident; the author did not operate the recorded run live.

## Status

The timeline is recomputed from the submitted artifacts; the suspected flags are symptom-based inferences because the recording does not expose flag state.

## Summary

Checkout `PlaceOrder` requests failed during a 6 minute 34 second incident, and the ad service's p99 latency rose sharply. `ShopCheckoutErrors` detected the incident 3 minutes 34 seconds after onset; the snapshot supports `productCatalogFailure` and `adManualGc` as the likely fault flags.

## Impact

Prometheus `increase(traces_span_metrics_calls_total{service_name="checkout",span_name="oteldemo.CheckoutService/PlaceOrder",span_kind="SPAN_KIND_SERVER",status_code="STATUS_CODE_ERROR"}[394s])` estimated about 2 failed checkout spans between onset and recovery. `increase(traces_span_metrics_calls_total{service_name="product-catalog",span_name="oteldemo.ProductCatalogService/GetProduct",span_kind="SPAN_KIND_SERVER",status_code="STATUS_CODE_ERROR"}[394s])` estimated about 38 failed catalog spans in the same interval. These are estimates from the recording's roughly one-minute metric samples, not exact user counts. At 07:11:00Z, `histogram_quantile(0.99,sum by(le)(rate(traces_span_metrics_duration_milliseconds_bucket{service_name="ad",span_kind="SPAN_KIND_SERVER"}[5m])))` returned 796 ms; at the healthy comparison instant 07:00:45Z it returned about 5.04 ms.

## Root Causes

The `product-catalog` GetProduct server-error rate was 0.14895/s at 07:11:00Z and absent at 07:00:45Z, consistent with `productCatalogFailure` and with the checkout failures. The ad server's p99 rose from about 5.04 ms to 796 ms while frontend server traffic remained about 4.05 requests/s, consistent with `adManualGc` rather than a broad traffic surge. The snapshot does not reveal flag keys directly, so these two names are evidence-based candidates, not directly observed flag state; the grader checks them against the sealed fault.

## Trigger

The recorded onset was 07:05:45Z. The snapshot identifies when the seeded fault became active, but it does not expose the individual flag activation events or their variants.

## Resolution

The detecting alert's first firing run ended at 07:12:19Z, which is the recovery time used by the course checker. The archived ticket remains in `acknowledged` state and has no `resolved_at`; the recording does not preserve the operator's flag-toggle order. The actionable workaround is to disable the suspected failing flags, then confirm checkout errors and ad latency return to baseline before closing the incident record.

## Detection

The P1 `ShopCheckoutErrors` alert detected the incident at 07:09:19Z, 214 seconds after onset. The ticket was created at 07:09:37Z and acknowledged at 07:10:07Z, 48 seconds after detection. Without the page, the on-call would have needed to notice checkout failures in the service metrics or customer reports.

## Action Items

| Action Item | Type | Owner | Bug |
|---|---|---|---|
| Add and exercise a checkout latency P1 alert alongside the checkout error-rate alert for every published fault class. | mitigate | Observability owner | ITSM-42 |
| Record feature-flag changes, actor, and UTC timestamp in the incident evidence so recovery actions can be reconstructed. | process | On-call rotation | ITSM-43 |

## Lessons Learned

### What went well

The ticket and Prometheus snapshot preserve enough timestamps to recompute detection, acknowledgement, and recovery; the on-call acknowledgement followed the page within 48 seconds.

### What went wrong

The recorded artifacts omit the flag state and mitigation log, so the exact root cause and restoration sequence cannot be directly confirmed. The investigator also proposed payment failures despite no matching PaymentService charge errors.

### Where we got lucky

The detecting alert resolved 394 seconds after onset, well before the injector's 45-minute automatic recovery limit; the checkout error estimate was about two failed spans rather than a prolonged outage.

## Timeline

- **07:05:45Z — onset:** the recorded fault began. No flag-toggle event is present in the recording, so no activation order is asserted.
- **07:09:19Z — detection:** `ShopCheckoutErrors` fired (ledger H1's `sum(rate(traces_span_metrics_calls_total{service_name="checkout",span_kind="SPAN_KIND_SERVER",span_name="oteldemo.CheckoutService/PlaceOrder",status_code="STATUS_CODE_ERROR"}[5m])) > 0.005` measured 0.00823 errors/s at 07:11:00Z and no result at the healthy comparison instant).
- **07:09:37Z — ticket created; 07:10:07Z — acknowledged:** the recorded ticket confirms the P1 acknowledgement 48 seconds after detection.
- **07:11:00Z — evidence review:** the recorded investigator's H1 and H2 predictions were supported by checkout and catalog errors; H3's PaymentService error query returned no series; H4's checkout-error signal held, but its high-load/resource explanation did not meet the query thresholds. The full PromQL and results for H1–H4 are in `ai-rca-eval.json`; no model hypothesis was used to claim an unrecorded mitigation action.
- **07:12:19Z — recovery:** the detecting alert's firing run ended; this is the checker-recomputed recovery, not a ticket resolution timestamp.

## Supporting information

The four timestamps and durations above come from `./itsmlab.sh incident 4`. The ledger records the exact queries used to test all four recorded hypotheses, including the healthy comparison at onset minus 300 seconds. The snapshot's 60-second span-metric export makes `increase` values estimates; the sealed flag box is intentionally not readable locally.

## Problem record

Incident record: P1 ticket 1224ad8d-06a8-4ae3-865a-da2015a4ddb5 was acknowledged; the archived ticket does not record a later resolution transition.
Root cause: Product-catalog request failures and abnormal ad latency suggest productCatalogFailure and adManualGc, but the sealed flag state is not visible in this recording.
Known error: The recording lacks flag-toggle and operator-action events, so the exact cause and the order of the recovery steps cannot be independently confirmed.
Workaround: Disable the suspected product-catalog and ad fault flags, then verify checkout error rates and ad p99 have returned to their healthy baseline before closing the incident.
