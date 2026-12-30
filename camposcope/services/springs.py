"""Springs mapped by FBDS (1:25,000, images of 2013 to 2023), for the "Recuperar" page.

One file holds every municipality gathered so far (``covers``): each spring is 4 bytes, its place inside a square of 0.1 degree.
It is read once, from the bucket, and stays in memory. How it was made: doc/15-recuperar-pra-cra.md.
"""

from __future__ import annotations

import io
import logging
import threading
from pathlib import Path
from typing import Dict, Optional

import numpy as np
import requests

from ..config.settings import SPRINGS_FILE

logger = logging.getLogger(__name__)

_lock = threading.Lock()
_data: Optional[Dict[str, np.ndarray]] = None


def _load() -> Dict[str, np.ndarray]:
    global _data
    with _lock:
        if _data is None:
            if SPRINGS_FILE.startswith("https://"):
                r = requests.get(SPRINGS_FILE, timeout=(5, 40))
                r.raise_for_status()
                raw = r.content
            else:
                raw = Path(SPRINGS_FILE).read_bytes()
            with np.load(io.BytesIO(raw), allow_pickle=False) as f:
                _data = {k: f[k] for k in ("cells", "starts", "xy", "municipalities")}
            logger.info("Springs: %d loaded", len(_data["xy"]))
        return _data


def inside(west: float, south: float, east: float, north: float) -> np.ndarray:
    """Longitude and latitude of each spring in the frame, as an (n, 2) array."""
    d = _load()
    found = [np.empty((0, 2))]
    for row in range(int((south + 90) * 10), int((north + 90) * 10) + 1):
        for col in range(int((west + 180) * 10), int((east + 180) * 10) + 1):
            i = int(np.searchsorted(d["cells"], row * 3600 + col))
            if i < len(d["cells"]) and d["cells"][i] == row * 3600 + col:
                xy = d["xy"][d["starts"][i]:d["starts"][i + 1]] / 65535.0
                found.append(np.c_[(col + xy[:, 0]) / 10 - 180, (row + xy[:, 1]) / 10 - 90])
    p = np.concatenate(found)
    return p[(p[:, 0] >= west) & (p[:, 0] <= east) & (p[:, 1] >= south) & (p[:, 1] <= north)]


def covers(municipality: str, points: np.ndarray) -> bool:
    """Is this municipality (IBGE code) in the file? Without a code, only the points can tell."""
    code = str(municipality or "")
    if code.isdigit():
        return bool(np.isin(int(code), _load()["municipalities"]))
    return len(points) > 0


__all__ = ["covers", "inside"]
