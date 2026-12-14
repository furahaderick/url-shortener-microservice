from pydantic import BaseModel


class PreviewResponse(BaseModel):
    url: str
    title: str | None = None
    description: str | None = None
    favicon: str | None = None
