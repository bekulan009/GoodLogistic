from fastapi import APIRouter
from pydantic import BaseModel

from mysite.chain.search_chain import search_products


ai_router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)


class AIChatRequest(BaseModel):
    question: str


@ai_router.post("/chat")
async def ai_chat(request: AIChatRequest):
    result = search_products(request.question)
    return result