from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.instrumentation.pika import PikaInstrumentor
from opentelemetry.instrumentation.pymongo import PymongoInstrumentor

from opentelemetry.propagate import set_global_textmap
from opentelemetry.propagators.b3 import B3MultiFormat
from opentelemetry.propagators.composite import CompositePropagator
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

from common.core.config import settings


def create_resource() -> Resource:
    return Resource(attributes={
        "service.name": settings.OTEL_SERVICE_NAME,
        "service.environment": settings.ENVIRONMENT,
        "service.version": settings.OTEL_SERVICE_VERSION,
    })

def setup_tracing(app):

    resource = create_resource()
    trace_provider = TracerProvider(resource=resource)
    
    otlp_exporter = OTLPSpanExporter(endpoint=settings.OTEL_EXPORTER_OTLP_ENDPOINT, insecure=True)

    span_processor = BatchSpanProcessor(otlp_exporter)
    trace_provider.add_span_processor(span_processor)
    
    trace.set_tracer_provider(trace_provider)
    
    # set Composite propagator (W3C + B3)
    set_global_textmap(CompositePropagator([
        TraceContextTextMapPropagator(),
        B3MultiFormat()
    ]))

    # instrumentations libraries
    # Note: PymongoInstrumentor is called in common/db/connection.py before client creation
    # PymongoInstrumentor().instrument()  # Already instrumented in connection.py
    PikaInstrumentor().instrument()
    RequestsInstrumentor().instrument()

    FastAPIInstrumentor.instrument_app(app)
    
    