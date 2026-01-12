import logging

from llama_index.embeddings.huggingface import HuggingFaceEmbedding

embedding_model_name = 'all-MiniLM-L6-v2'
embedding_model = HuggingFaceEmbedding(embedding_model_name)

def get_embedding_model():
    logging.info('Getting embedding model')
    return embedding_model