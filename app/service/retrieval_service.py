from llama_index.core import VectorStoreIndex, QueryBundle
from llama_index.core.vector_stores import MetadataFilters, MetadataFilter

from app.service.generate_embeddings import get_storage_context
from app.configs.embedding_model import get_embedding_model
from app.retrievers.hybrid_retriever import HybridRetriever


def retrieve_service(index_name: str, context_id: int, query: str):
    storage_context = get_storage_context(index_name='rag-project')
    index = VectorStoreIndex.from_vector_store(vector_store=storage_context.vector_store,
                                               embed_model=get_embedding_model())

    filters = MetadataFilters(
        filters=[
            MetadataFilter(key='context_id', value=context_id),
        ]
    )

    retriever = HybridRetriever(retrievers=[
        index.as_retriever(similarity_top_k=10, filters=filters),
    ])

    query_bundle = QueryBundle(query_str=query)
    nodes_with_scores = retriever.retrieve(query_bundle)

    return nodes_with_scores