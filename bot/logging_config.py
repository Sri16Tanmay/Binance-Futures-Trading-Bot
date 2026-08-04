import logging
import sys
from pathlib import Path

LOG_FILE = Path("trading_bot.log")

def setup_logging(log_level: int = logging.INFO) -> logging.Logger:
    """
    Configures and returns the application logger.
    Logs formatted requests, responses, and errors to 'trading_bot.log'
    and concise summaries to stdout.
    """
    logger = logging.getLogger("trading_bot")
    logger.setLevel(log_level)

    # Avoid duplicate handlers if setup_logging is called multiple times
    if logger.hasHandlers():
        return logger

    # File Handler - detailed log for auditing & submission requirements
    file_handler = logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s:%(filename)s:%(lineno)d]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_formatter)

    # Console Handler - cleaner output for user CLI experience
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter("[%(levelname)s] %(message)s")
    console_handler.setFormatter(console_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

# Default logger instance
logger = setup_logging()
