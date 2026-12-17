import logging
import sys
from pathlib import Path

API_URL = "http://localhost:8000/v1/readings"
BRONZE_DIR = Path("bronze")
LOG_FILE = Path("logs/pipeline.log")


def setup_logging():
    sys.stdout.reconfigure(encoding="utf-8")
    LOG_FILE.parent.mkdir(exist_ok=True)
    root = logging.getLogger()
    if root.handlers:
        return
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    root.setLevel(logging.INFO)
    root.addHandler(fh)
    root.addHandler(sh)
