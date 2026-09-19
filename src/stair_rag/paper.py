from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from stair_rag.paths import data_dir


@lru_cache(maxsize=1)
def paper_payload() -> dict[str, Any]:
    path = data_dir() / "paper" / "searchtome.json"
    return json.loads(path.read_text(encoding="utf-8"))
