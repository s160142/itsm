---
lab4_comms:
  awareness: 2026-10-12T07:09:37Z
  detection: 2026-10-12T07:09:19Z
  classification: 2026-10-12T07:11:00Z
  nis2:
    early_warning_due: 2026-10-13T07:09:37Z
    notification_due: 2026-10-15T07:09:37Z
    notification_sent: 2026-10-12T08:00:00Z
    final_report_due: 2026-11-12T08:00:00Z
  ksc:
    early_warning_due: 2026-10-13T07:09:19Z
    notification_due: 2026-10-15T07:09:19Z
    notification_sent: 2026-10-12T08:00:00Z
    final_report_due: 2026-11-12T08:00:00Z
  dora:
    initial_due: 2026-10-12T11:11:00Z
    initial_sent: 2026-10-12T08:00:00Z
    intermediate_due: 2026-10-15T08:00:00Z
    intermediate_sent: 2026-10-13T09:00:00Z
    final_due: 2026-11-13T09:00:00Z
  log:
    - {at: 2026-10-12T08:00:00Z, to: national CSIRT and Polish competent authority, what: NIS2 early warning and incident notification plus KSC early warning and notification}
    - {at: 2026-10-12T08:00:00Z, to: financial supervisor, what: DORA initial notification}
    - {at: 2026-10-13T09:00:00Z, to: financial supervisor, what: DORA intermediate report}
---
<!-- ai-generated: 70% - drafted with AI from recorded timestamps and the course's regulator-clock rules -->

# Communications log: the regulators' clocks

This is a hypothetical reporting plan for the course scenario, not a claim that reports were actually sent. The handout asks us to assume the shop is in scope for NIS2, the Polish KSC act, and DORA, and that this incident meets the significance and major-incident thresholds.

## The three instants you defend

Detection is 07:09:19Z, the first firing of `ShopCheckoutErrors` in the recorded snapshot. Awareness is 07:09:37Z, when the P1 ticket titled “Shop checkout failing” was created; this is the earliest preserved evidence that the on-call understood the customer impact as significant. Classification is 07:11:00Z, after reviewing the checkout and product-catalog errors and the ad-latency increase and treating the event as a major ICT-related incident for this exercise. These are judgment points drawn from the saved evidence; the recording does not preserve a separate verbal decision log.

## The log

At 08:00Z on 12 October, the hypothetical reporting plan sends the NIS2 early warning and incident notification to the national CSIRT and the KSC early warning and notification to the Polish competent authority. Both are well ahead of their respective 24-hour and 72-hour limits. At the same time, the DORA initial notification goes to the financial supervisor, before the 11:11Z deadline (four elapsed hours after classification, earlier than awareness plus 24 hours).

At 09:00Z on 13 October, the plan sends the DORA intermediate report, before its 15 October 08:00Z deadline. The NIS2 and KSC final reports are due one UTC calendar month after their 12 October 08:00Z notifications, on 12 November at 08:00Z. The DORA final report is due one UTC calendar month after the 13 October 09:00Z intermediate report, on 13 November at 09:00Z. All calculations use UTC elapsed hours and calendar-month dates, not Warsaw wall-clock time.
