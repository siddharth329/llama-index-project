import uuid

from dotenv import load_dotenv
load_dotenv()

import logging
from datetime import datetime

from app.service.generate_embeddings import generate_embeddings, GenerateEmbeddingInput
from app.models.s3_object import S3Object
from app.models.resource import Resource


logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.DEBUG)
logging.getLogger('boto3').setLevel(logging.WARNING)
logging.getLogger('botocore').setLevel(logging.WARNING)
logging.getLogger('s3transfer').setLevel(logging.WARNING)
logging.getLogger('urllib3').setLevel(logging.WARNING)

# input_params = [
#     GenerateEmbeddingInput(
#         resource=Resource(
#             id=52,
#             name='How to Become a Quant',
#             resource_type='PDF',
#             created_at=datetime.fromisoformat("2026-01-09T01:20:14.134"),
#             updated_at=datetime.fromisoformat("2026-01-09T01:20:14.134"),
#             s3_object=S3Object(
#                 id=102,
#                 key='uploads/2026/JANUARY/9/file_4e83d389-31ed-4f81-b66c-a575d024bfec.pdf',
#                 file_name='us_constitution.pdf',
#                 bucket_name='resource'
#             )
#         )
#     )
# ]
#
# common_metadata = {'context_id': 69}
#
# index = generate_embeddings(generate_embedding_input=input_params,
#                             index_name='rag-project',
#                             common_metadata=common_metadata)
#
# print(index)

from fastapi import FastAPI
from app.controller import retrieval_controller

app = FastAPI()

app.include_router(prefix='/api', router=retrieval_controller.router)