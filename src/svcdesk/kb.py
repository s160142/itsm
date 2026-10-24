# ai-generated: 60% - Lab 3 proxy endpoint drafted by AI
from __future__ import annotations

import json
import os
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

router = APIRouter()


def _upstream_error() -> JSONResponse:
    return JSONResponse(
        status_code=502,
        content={
            "error": {
                "code": "upstream_unavailable",
                "message": "The knowledge-base index is unavailable.",
            }
        },
    )


@router.get("/kb/search")
def search_knowledge_base(q: str = Query(..., min_length=1, max_length=200)):
    index_url = os.getenv("KB_INDEX_URL", "http://kb-index:8080").rstrip("/")
    url = f"{index_url}/search?q={quote(q, safe='')}"

    try:
        with urlopen(url, timeout=3) as response:
            if response.status != 200:
                return _upstream_error()
            payload = json.loads(response.read())
        if not isinstance(payload, dict) or "hits" not in payload:
            return _upstream_error()
    except (URLError, TimeoutError, OSError, ValueError, TypeError):
        return _upstream_error()

    return {"query": q, "hits": payload["hits"]}
