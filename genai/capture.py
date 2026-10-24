# ai-generated: 50% - local OpenTelemetry capture script
from __future__ import annotations

from pathlib import Path

from openai import OpenAI
from opentelemetry import trace
from opentelemetry.exporter.otlp.json.file.trace_exporter import FileSpanExporter
from opentelemetry.instrumentation.genai.openai import OpenAIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor


Path("spans.json").unlink(missing_ok=True)

provider = TracerProvider(
    resource=Resource.create({"service.name": "svcdesk-lab3-genai"})
)
provider.add_span_processor(SimpleSpanProcessor(FileSpanExporter(path="spans.json")))
trace.set_tracer_provider(provider)
OpenAIInstrumentor().instrument(tracer_provider=provider)

client = OpenAI(
    base_url="http://host.docker.internal:11434/v1",
    api_key="ollama",
)
response = client.chat.completions.create(
    model="qwen3:1.7b",
    messages=[
        {
            "role": "user",
            "content": "In one short sentence, explain why an IT support team should monitor knowledge-base search latency.",
        }
    ],
    max_tokens=128,
    extra_body={"think": False},
)
print(response.choices[0].message.content)
provider.force_flush()
provider.shutdown()
