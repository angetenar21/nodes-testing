from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Any
from collections import defaultdict

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}


class PipelineData(BaseModel):
    nodes: List[Any]
    edges: List[Any]


def check_is_dag(nodes: list, edges: list) -> bool:
    if not nodes:
        return False
        
    graph = defaultdict(list)
    node_ids = {node["id"] for node in nodes}

    for edge in edges:
        src = edge.get("source")
        tgt = edge.get("target")
        if src and tgt:
            graph[src].append(tgt)

    visited = set()
    in_stack = set()

    def has_cycle(node_id: str) -> bool:
        visited.add(node_id)
        in_stack.add(node_id)

        for neighbor in graph[node_id]:
            if neighbor not in visited:
                if has_cycle(neighbor):
                    return True
            elif neighbor in in_stack:
                return True

        in_stack.remove(node_id)
        return False

    for node_id in node_ids:
        if node_id not in visited:
            if has_cycle(node_id):
                return False

    return True


@app.post('/pipelines/parse')
def parse_pipeline(pipeline: PipelineData):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)
    
    response = {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
    }

    if num_nodes > 0:
        response["is_dag"] = check_is_dag(pipeline.nodes, pipeline.edges)

    return response
