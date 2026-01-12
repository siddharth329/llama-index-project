import logging
import os
from typing import List, Sequence, Any
from dataclasses import dataclass
from collections import defaultdict

from pinecone import Pinecone
from llama_index.core.schema import Document, TransformComponent, BaseNode
from llama_index.core import VectorStoreIndex, StorageContext, Settings
from llama_index.core.ingestion import IngestionPipeline
from llama_index.core.node_parser import SentenceSplitter
from llama_index.readers.web import SimpleWebPageReader
from llama_index.vector_stores.pinecone import PineconeVectorStore

from app.models.resource import Resource
from app.readers.s3_llamaindex_reader import ResourcePDFReaderS3
from app.configs.embedding_model import get_embedding_model


@dataclass
class GenerateEmbeddingInput:
    resource: Resource


chunk_size: int = 1024
chunk_overlap: int = 64
embedding_model_name = 'all-MiniLM-L6-v2'
pc_client = Pinecone(api_key=os.environ.get('PINECONE_API_KEY'))


def clean_documents(documents: List[Document]) -> Sequence[BaseNode]:
    logging.info('Cleaning documents')
    pipeline = IngestionPipeline(transformations=[
        SentenceSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap),
        IngestionPipelineTextCleaningStep()
    ])
    return pipeline.run(show_progress=True, documents=documents)


def get_storage_context(index_name) -> StorageContext:
    logging.info('Getting storage context')
    pinecone_index = pc_client.Index(name=index_name)
    vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
    return StorageContext.from_defaults(vector_store=vector_store)





def read_documents(resources: List[Resource],
                   common_metadata: dict[str, Any] = None) -> List[Document]:

    logging.info('Reading documents')
    grouped_input_docs = defaultdict(list)
    for resource in resources:
        grouped_input_docs[resource.resource_type].append(resource)

    documents: List[Document] = []

    # if 'URL' in grouped_input_docs.keys():
    #     logging.info('Reading documents from url')
    #     url_documents = []
    #     for resource in grouped_input_docs['URL']:
    #         url_documents.append({
    #             resource.id: SimpleWebPageReader(html_to_text=True).load_data(urls=['https://google.com'])
    #         })

    if 'PDF' in grouped_input_docs.keys():
        logging.info('Reading documents from pdf')
        pdf_docs = ResourcePDFReaderS3().load_data(resources=grouped_input_docs['PDF'], common_metadata=common_metadata)
        documents.extend(pdf_docs)

    return documents


def generate_embeddings(generate_embedding_input: List[GenerateEmbeddingInput],
                        index_name: str,
                        common_metadata: dict[str, Any] = None):
    logging.info('Generating embeddings: Starting the pipeline')

    try:
        embedding_model = get_embedding_model()
        Settings.embed_model = embedding_model

        resources = [i.resource for i in generate_embedding_input]
        documents = read_documents(resources, common_metadata)
        nodes = clean_documents(documents)
        storage_context = get_storage_context(index_name=index_name)

        index = VectorStoreIndex(nodes=nodes,
                                 embedding_model=embedding_model,
                                 storage_context=storage_context)

        return index

    except Exception as e:
        logging.error('Failed to generate embedding with error: {}', e)
        # raise AppException('Failed to generate embedding')


class IngestionPipelineTextCleaningStep(TransformComponent):
    def __call__(self, nodes, *args, **kwargs) -> Sequence[BaseNode]:
        for node in nodes:
            text = node.text
            node.text = text.strip()
        return nodes
