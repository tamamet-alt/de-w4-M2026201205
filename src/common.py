import logging
import sys
from pathlib import Path

API_URL = "http://localhost:8000/v1/readings"
BRONZE_DIR = Path("bronze")
LOG_FILE = Path(__file__).resolve().parent.parent / "logs" / "pipeline.log"


def setup_logging():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    LOG_FILE.parent.mkdir(exist_ok=True)
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    has_file = any(
        isinstance(h, logging.FileHandler) and h.baseFilename == str(LOG_FILE)
        for h in root.handlers
    )
    if not has_file:
        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        fh.setFormatter(fmt)
        root.addHandler(fh)
    if not any(isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler) for h in root.handlers):
        sh = logging.StreamHandler(sys.stdout)
        sh.setFormatter(fmt)
        root.addHandler(sh)
