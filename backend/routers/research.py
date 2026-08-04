from fastapi import APIRouter

from agent.graph import graph

router = APIRouter(
    prefix="/research",
    tags=["Research"]
)


@router.get("/{company}")
def research(company: str):

    result = graph.invoke({

        "company": company

    })

    return result