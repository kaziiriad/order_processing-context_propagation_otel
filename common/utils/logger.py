import logging
import sys

from common.core.config import settings
from common.core.tracing import create_resource
from opentelemetry._logs import set_logger_provider
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter

_logger_initialized = False  

def setup_logger():

    global _logger_initialized
    if _logger_initialized:
        return
    _logger_initialized = True
    resource = create_resource()
    logger_provider = LoggerProvider(resource=resource)
    
    # setup otlp exporter
    otlp_exporter = OTLPLogExporter(endpoint=settings.OTEL_EXPORTER_OTLP_ENDPOINT, insecure=True)
    
    # setup log record processor
    log_record_processor = BatchLogRecordProcessor(otlp_exporter)
    
    # add log record processor to logger provider
    logger_provider.add_log_record_processor(log_record_processor)
    
    
    # NOTE: Using experimental OTel logs API as stable is not yet available in this version
    set_logger_provider(logger_provider)
    
    logger = logging.getLogger()
    logger.setLevel(logging.INFO if settings.ENVIRONMENT == "production" else logging.DEBUG)
    
    # Check if we already have a stream handler to avoid duplicates
    has_stream_handler = any(isinstance(h, logging.StreamHandler) and h.stream == sys.stdout for h in logger.handlers)
    if not has_stream_handler:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        logger.addHandler(handler)


    otel_handler = LoggingHandler(
        level=logging.INFO,
        logger_provider=logger_provider,
    )

    # Check if we already have an OTel handler
    has_otel_handler = any(isinstance(h, LoggingHandler) for h in logger.handlers)
    if not has_otel_handler:
        logger.addHandler(otel_handler)
    
    return logger