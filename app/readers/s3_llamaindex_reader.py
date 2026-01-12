import os
import logging
import tempfile
from typing import Any, List
from pathlib import Path

import fitz
from llama_index.core import Document
from llama_index.core.readers.base import BaseReader

from app.exception.exception import AppException
from app.models.resource import Resource
from app.service.s3_service import download_file_to_local_path

class ResourcePDFReaderS3(BaseReader):
    def __init__(self,
                 extract_images: bool = False,
                 clean_text: bool = False,
                 remove_headers_footers: bool = False,
                 min_text_length: int = 50):
        self.extract_images = extract_images
        self.clean_text = clean_text
        self.remove_headers_footers = remove_headers_footers
        self.min_text_length = min_text_length

    def load_data(self,
                  resources: List[Resource],
                  common_metadata: dict[str, Any] = None,
                  *args: Any,
                  **load_kwargs: Any) -> List[Document]:

        with tempfile.TemporaryDirectory() as tmpdir:
            file_path_objs = self._download_files_from_s3(resources, tmpdir)

            documents = []

            for file_path_obj in file_path_objs:
                resource = file_path_obj['resource']
                pages = self._read_data_from_pdf(file_path_obj['path'])

                for page_obj in pages:
                    resource_metadata = {
                        'resource_id': resource.id,
                        'resource_type': resource.resource_type,
                        'name': resource.name,
                        'created_at': resource.created_at,
                        'updated_at': resource.updated_at
                    }
                    metadata = {
                        **page_obj['metadata'],
                        **resource_metadata,
                        **common_metadata
                    }

                    documents.append(
                        Document(
                            text=page_obj['text'],
                            metadata=metadata,
                        )
                    )

            return documents

    def _read_data_from_pdf(self, file_path: Path):
        if not file_path.exists(): raise AppException('File does not exist: %s', file_path.name)

        pdf_document = fitz.open(file_path)

        pages = []
        for page_num in range(len(pdf_document)):
            page = pdf_document.load_page(page_num)
            text = page.get_text()
            pages.append({
                'text': text,
                'metadata': {}
            })

        return pages

    def _download_files_from_s3(self, resources: List[Resource], tmpdir):
        file_path_objs = []
        for resource in resources:
            local_path = Path(os.path.join(tmpdir, resource.s3_object.key))
            download_file_to_local_path(resource.s3_object, local_path)
            logging.debug("Downloaded file: %s", local_path)
            file_path_objs.append({
                'resource_id': resource.id,
                'path': local_path,
                'resource': resource
            })
        return file_path_objs

    def _clean_text(self, text: str) -> str:
        return text