from collections.abc import Awaitable, Callable

from app.agents.nodes import make_nodes
from app.agents.state import ResearchState
from app.db.client import DatabaseClient
from app.llm.client import LLMClient
from app.rag.retriever import DocumentRetriever


class ManualResearchGraph:
    def __init__(self, nodes: dict[str, Callable[[ResearchState], Awaitable[ResearchState]]]) -> None:
        self.nodes = nodes

    async def ainvoke(self, state: ResearchState) -> ResearchState:
        for node_name in ["planner", "retrieve", "text_to_sql", "analyze", "synthesize", "evaluate"]:
            state = await self.nodes[node_name](state)
        return state


def build_research_graph(llm: LLMClient, db: DatabaseClient, retriever: DocumentRetriever):
    nodes = make_nodes(llm=llm, db=db, retriever=retriever)

    try:
        from langgraph.graph import END, StateGraph
    except ImportError:
        return ManualResearchGraph(nodes)

    graph = StateGraph(ResearchState)
    for name, node in nodes.items():
        graph.add_node(name, node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "retrieve")
    graph.add_edge("retrieve", "text_to_sql")
    graph.add_edge("text_to_sql", "analyze")
    graph.add_edge("analyze", "synthesize")
    graph.add_edge("synthesize", "evaluate")
    graph.add_edge("evaluate", END)

    return graph.compile()
