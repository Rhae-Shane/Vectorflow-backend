from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PipelineParseRequest(BaseModel):
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]


class PipelineParseResponse(BaseModel):
    num_nodes: int
    num_edges: int
    is_dag: bool


def is_directed_acyclic_graph(edges: list[dict[str, Any]]) -> bool:
    """Return True if the edge list forms a DAG (no directed cycles)."""
    if not edges:
        return True

    adjacency: dict[str, list[str]] = {}
    in_degree: dict[str, int] = {}

    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")
        if not source or not target:
            continue

        adjacency.setdefault(source, []).append(target)
        in_degree.setdefault(source, in_degree.get(source, 0))
        in_degree[target] = in_degree.get(target, 0) + 1

    queue = [node for node, degree in in_degree.items() if degree == 0]
    visited = 0

    while queue:
        node = queue.pop(0)
        visited += 1
        for neighbor in adjacency.get(node, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    return visited == len(in_degree)


@app.get("/")
def read_root():
    return {"Ping": "Pong"}


@app.post("/pipelines/parse", response_model=PipelineParseResponse)
def parse_pipeline(request: PipelineParseRequest) -> PipelineParseResponse:
    num_nodes = len(request.nodes)
    num_edges = len(request.edges)
    is_dag = is_directed_acyclic_graph(request.edges)

    return PipelineParseResponse(
        num_nodes=num_nodes,
        num_edges=num_edges,
        is_dag=is_dag,
    )
