import logging
import json
import sys

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name
        }
        
        # Merge extra arguments if they exist
        if hasattr(record, "extra_info") and isinstance(record.extra_info, dict):
            log_record.update(record.extra_info)
            
        return json.dumps(log_record)

def setup_logger(name: str) -> logging.Logger:
    """Creates a structured JSON logger for enterprise telemetry."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Avoid duplicate handlers if setup_logger is called multiple times
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        
    return logger
