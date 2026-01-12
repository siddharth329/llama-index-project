import os
import logging

from pinecone import Pinecone, ServerlessSpec

from app.exception.exception import AppException


pc_client = Pinecone(api_key=os.environ['PINECONE_API_KEY'])

def get_all_indexes():
    return pc_client.list_indexes()

def does_index_exist(index_name):
    return index_name in get_all_indexes()

def create_index(index_name, dimension=1536, metric='cosine'):
    if does_index_exist(index_name):
        logging.info('Creating index with Name: {}, Dimension: {}, Metric: {}', index_name, dimension, metric)
        pc_client.create_index(
            name=index_name,
            dimension=dimension,
            metric=metric,
            spec=ServerlessSpec(
                cloud='aws',
                region='us-east-1',
            )
        )
    else:
        logging.warning('Index already exists with name: {}', index_name)
        raise AppException('Pinecone Index already exists with name {}'.format(index_name))

def delete_index(index_name):
    if index_name in get_all_indexes():
        logging.critical('Deleting index with Name: {}', index_name)
        pc_client.delete_index(name=index_name)
    else:
        logging.warning('Index does not exist with name: {}', index_name)
        raise AppException('Pinecone Index does not exist with name {}'.format(index_name))
