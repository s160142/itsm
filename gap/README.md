<!-- ai-generated: 50% - explanation drafted by AI from the published latency-gap measurement -->
# Client/server latency gap

I measured the client through a downstream Toxiproxy latency toxic set to 100 ms with 10 ms of jitter. In the 60-second open-loop run, the client's p99 was 264.0 ms and the svcdesk histogram's p99 was 160.2 ms, leaving a 103.8 ms gap. This is close to the configured downstream delay; the remaining difference comes from jitter and measurement variation.

The service histogram measures the time spent handling the HTTP request inside svcdesk, including its wait for kb-index and response construction. Toxiproxy delays the response after svcdesk has completed that work, so the external client's latency includes time that the server-side histogram cannot observe. The client also measures scheduling and network effects. This boundary difference is why a healthy server p99 does not by itself prove that users receive equally fast responses. The comparison used the same endpoint, login profile, and latency-corrected open-loop load so the extra proxy delay is visible rather than hidden by a slower request schedule.
