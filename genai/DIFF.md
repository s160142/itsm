---
lab3_genai_diff:
  instrumentation: "opentelemetry-instrumentation-genai-openai==1.2b0; openai==3.19.2; opentelemetry-sdk==1.45.0; opentelemetry-exporter-otlp-json-file==0.66b0"
  spec_ref: semantic-conventions-genai@e57c543b4889619eb2a05702471937db5119165d
  attributes:
    - {name: gen_ai.operation.name, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.provider.name, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.request.model, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.request.max_tokens, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.response.finish_reasons, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.response.id, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.response.model, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.usage.input_tokens, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.usage.output_tokens, emitted: true, in_spec: true, stability: development}
    - {name: gen_ai.usage.cache_read.input_tokens, emitted: true, in_spec: true, stability: development}
---
<!-- ai-generated: 60% - comparison drafted by AI from the captured local span and pinned conventions snapshot -->

# What the library emits, against the spec

## Local call and instrumentation

I made one `openai` Python SDK chat-completion call to the local Ollama server using `qwen3:1.7b`. The OpenTelemetry GenAI OpenAI instrumentation created one client span, and `FileSpanExporter` wrote it to `spans.json`. No OpenAI or Gemini credential was used, and the prompt and completion were not recorded as span attributes. The trace records the OpenAI-compatible instrumentation flavor (`gen_ai.provider.name="openai"`); `server.address="host.docker.internal"`, port 11434, and model name identify the local endpoint used for this exercise.

## Comparison

All ten `gen_ai.*` attributes emitted in the span are defined in the pinned GenAI conventions snapshot, and each is marked `development`. The emitted set exactly matches the `emitted: true` entries in the front matter. The call used the chat operation and recorded the requested and returned model, token usage, response id and finish reason. The response reached the configured 128-token limit (`finish_reasons=["length"]`), so the span also shows how a token cap appears in telemetry; this is a local capture example, not a production output-quality assessment.

The library did not emit any GenAI attribute absent from the selected reference, and this span contains no `gen_ai.*` attribute that lacks a matching front-matter entry. Non-GenAI attributes such as `server.address` and `openai.response.system_fingerprint` are present in the raw span but are outside this GenAI attribute diff. Choosing a different supported spec snapshot could change what is in scope, so the reference is pinned to the course's published commit.
