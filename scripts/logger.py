#!/usr/bin/env python3
"""
logger.py - Logging utility module with colored output for Bookstrap

Provides consistent logging interface with:
- Colored terminal output
- Log levels (DEBUG, INFO, WARNING, ERROR)
- Structured logging support
- File and console output
- Context managers for timed operations

Usage:
    from logger import Logger, log_info, log_error, log_warning, log_success

    # Quick logging
    log_info("Processing document...")
    log_success("Document processed successfully")
    log_warning("Rate limit approaching")
    log_error("Failed to connect to database")

    # Logger instance
    logger = Logger(name="ingest", level="INFO")
    logger.info("Starting ingestion")
    logger.debug("Debug details here")

    # Timed operations
    with logger.timer("embedding generation"):
        generate_embeddings(text)
"""

import sys
import time
from datetime import datetime
from typing import Optional, Any, Dict
from contextlib import contextmanager


# ANSI color codes
class Colors:
    """Terminal color codes."""
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    MAGENTA = '\033[0;35m'
    CYAN = '\033[0;36m'
    WHITE = '\033[1;37m'
    GRAY = '\033[0;90m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


class LogLevel:
    """Log level constants."""
    DEBUG = 10
    INFO = 20
    SUCCESS = 25
    WARNING = 30
    ERROR = 40
    CRITICAL = 50

    @staticmethod
    def from_string(level: str) -> int:
        """Convert string to log level."""
        mapping = {
            'DEBUG': LogLevel.DEBUG,
            'INFO': LogLevel.INFO,
            'SUCCESS': LogLevel.SUCCESS,
            'WARNING': LogLevel.WARNING,
            'ERROR': LogLevel.ERROR,
            'CRITICAL': LogLevel.CRITICAL
        }
        return mapping.get(level.upper(), LogLevel.INFO)


class Logger:
    """
    Logger with colored output and structured logging support.
    """

    def __init__(self, name: str = "bookstrap",
                 level: str = "INFO",
                 use_colors: bool = True,
                 log_file: Optional[str] = None):
        """
        Initialize logger.

        Args:
            name: Logger name (shown in output)
            level: Log level (DEBUG, INFO, WARNING, ERROR)
            use_colors: Whether to use colored output
            log_file: Optional file to write logs to
        """
        self.name = name
        self.level = LogLevel.from_string(level)
        self.use_colors = use_colors and sys.stderr.isatty()
        self.log_file = log_file

    def _format_message(self, level: str, message: str, color: str = '') -> str:
        """Format log message with timestamp and level."""
        timestamp = datetime.utcnow().strftime('%H:%M:%S')

        if self.use_colors:
            return f"{Colors.GRAY}[{timestamp}]{Colors.RESET} {color}{level:8s}{Colors.RESET} {Colors.BOLD}{self.name}{Colors.RESET} | {message}"
        else:
            return f"[{timestamp}] {level:8s} {self.name} | {message}"

    def _log(self, level_num: int, level_name: str, message: str, color: str = ''):
        """Internal logging method."""
        if level_num < self.level:
            return

        formatted = self._format_message(level_name, message, color)

        # Write to stderr
        print(formatted, file=sys.stderr)

        # Write to file if configured
        if self.log_file:
            # Strip color codes for file output
            plain = self._format_message(level_name, message, '')
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(plain + '\n')

    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self._log(LogLevel.DEBUG, 'DEBUG', message, Colors.GRAY)

    def info(self, message: str, **kwargs):
        """Log info message."""
        self._log(LogLevel.INFO, 'INFO', message, Colors.BLUE)

    def success(self, message: str, **kwargs):
        """Log success message."""
        self._log(LogLevel.SUCCESS, 'SUCCESS', message, Colors.GREEN)

    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self._log(LogLevel.WARNING, 'WARNING', message, Colors.YELLOW)

    def error(self, message: str, **kwargs):
        """Log error message."""
        self._log(LogLevel.ERROR, 'ERROR', message, Colors.RED)

    def critical(self, message: str, **kwargs):
        """Log critical error message."""
        self._log(LogLevel.CRITICAL, 'CRITICAL', message, Colors.RED + Colors.BOLD)

    @contextmanager
    def timer(self, operation: str):
        """
        Context manager for timing operations.

        Example:
            with logger.timer("embedding generation"):
                generate_embeddings(text)
        """
        self.info(f"Starting {operation}...")
        start_time = time.time()

        try:
            yield
        finally:
            elapsed = time.time() - start_time
            self.success(f"Completed {operation} in {elapsed:.2f}s")

    def structured(self, message: str, data: Dict[str, Any]):
        """
        Log structured data with message.

        Example:
            logger.structured("Processing complete", {
                'chunks': 10,
                'tokens': 5000,
                'duration': 2.5
            })
        """
        import json
        data_str = json.dumps(data, indent=2)
        full_message = f"{message}\n{data_str}"
        self.info(full_message)


# Global logger instance
_default_logger = Logger()


# Convenience functions using default logger
def log_debug(message: str, **kwargs):
    """Log debug message using default logger."""
    _default_logger.debug(message, **kwargs)


def log_info(message: str, **kwargs):
    """Log info message using default logger."""
    _default_logger.info(message, **kwargs)


def log_success(message: str, **kwargs):
    """Log success message using default logger."""
    _default_logger.success(message, **kwargs)


def log_warning(message: str, **kwargs):
    """Log warning message using default logger."""
    _default_logger.warning(message, **kwargs)


def log_error(message: str, **kwargs):
    """Log error message using default logger."""
    _default_logger.error(message, **kwargs)


def log_critical(message: str, **kwargs):
    """Log critical error message using default logger."""
    _default_logger.critical(message, **kwargs)


def configure_default_logger(name: str = "bookstrap", level: str = "INFO",
                             use_colors: bool = True, log_file: Optional[str] = None):
    """
    Configure the default logger.

    Example:
        configure_default_logger(name="ingest", level="DEBUG", log_file="ingest.log")
    """
    global _default_logger
    _default_logger = Logger(name=name, level=level, use_colors=use_colors, log_file=log_file)


def main():
    """Demo and testing of logger."""
    print("Logger Demo\n", file=sys.stderr)

    # Create logger
    logger = Logger(name="demo", level="DEBUG")

    # Test all log levels
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.success("This is a success message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")

    # Test timer
    print("\nTimer Demo:\n", file=sys.stderr)
    with logger.timer("sleep operation"):
        time.sleep(1)

    # Test structured logging
    print("\nStructured Logging Demo:\n", file=sys.stderr)
    logger.structured("Processing complete", {
        'chunks': 10,
        'tokens': 5000,
        'duration_seconds': 2.5,
        'success': True
    })

    # Test convenience functions
    print("\nConvenience Functions Demo:\n", file=sys.stderr)
    log_info("Using convenience function")
    log_success("Operation succeeded")
    log_warning("This is a warning")
    log_error("This is an error")

    return 0


if __name__ == '__main__':
    sys.exit(main())
