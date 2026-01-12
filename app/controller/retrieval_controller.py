from typing import List

from fastapi import APIRouter
from llama_index.core.schema import NodeWithScore
from pydantic import BaseModel

from app.dto.api_response import ApiResponse
from app.service.retrieval_service import retrieve_service


router = APIRouter(
    prefix="/retrieval",
    tags=["retrieval"],
    responses={
        404: ApiResponse(status="Error", message="Resource not found", data=None).__str__(),
    }
)


class RetrievalRequest(BaseModel):
    query: str

@router.post("/retrieveByContextId/{context_id}")
def retrieve(context_id: int, retrieval_request: RetrievalRequest):
    nodes_with_score: List[NodeWithScore] = retrieve_service(index_name='rag-project',
                                        context_id=context_id,
                                        query=retrieval_request.query,)

    nodes = []
    for node in nodes_with_score:
        nodes.append({
            'id_': node.id_,
            'metadata': node.metadata,
            'score': node.score,
            'text': node.text,
        })

    return ApiResponse(status="Success", data=nodes)
