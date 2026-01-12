from typing import List

from llama_index.core import QueryBundle
from llama_index.core.base.base_retriever import BaseRetriever
from llama_index.core.schema import BaseNode, NodeWithScore


class HybridRetriever(BaseRetriever):
    def __init__(self, retrievers: List[BaseRetriever]):
        super().__init__()
        self.retrievers = retrievers

    def _retrieve(self, query_bundle: QueryBundle) -> List[NodeWithScore]:
        nodes: List[NodeWithScore] = []
        node_ids = set()

        for retriever in self.retrievers:
            retrieved_nodes = retriever.retrieve(query_bundle)

            for node in retrieved_nodes:
                if node.node_id not in node_ids:
                    nodes.append(node)
                    node_ids.add(node.node_id)

        return nodes
