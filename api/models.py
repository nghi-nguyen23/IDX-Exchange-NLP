from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    top_k: int = 10


class QueryRequest(BaseModel):
    query: str


class TextRequest(BaseModel):
    text: str


class SummaryRequest(BaseModel):
    text: str
    beds: int | None = None
    baths: float | None = None
    price: float | None = None
    city: str | None = None


class ComplianceRequest(BaseModel):
    text: str