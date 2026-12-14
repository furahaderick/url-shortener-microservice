from fastapi import APIRouter, HTTPException, Query
from pydantic import AnyHttpUrl

from app.schemas.preview import PreviewResponse
from app.services.fetcher import CircuitOpenError, FetchError, fetch_html
from app.services.parser import parse_metadata

router = APIRouter(tags=["URL Preview"])


@router.get("/preview", response_model=PreviewResponse)
async def fetch_url_metadata(
    url: AnyHttpUrl = Query(..., description="Destination URL to preview")
):
    url_str = str(url)

    try:
        html, final_url = await fetch_html(url_str)
    except CircuitOpenError as e:
        raise HTTPException(
            status_code=503, detail={"error": str(e), "code": "circuit_open"}
        )
    except FetchError as e:
        raise HTTPException(
            status_code=502, detail={"error": str(e), "code": "fetch_failed"}
        )

    data = parse_metadata(html, final_url)
    return PreviewResponse(url=url_str, **data)
