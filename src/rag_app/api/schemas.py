from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    thread_id: str = Field(default="default", max_length=100)


class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
    tools_used: list[str]
    thread_id: str