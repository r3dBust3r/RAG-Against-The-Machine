from typing import List
from pydantic import BaseModel
import json
import os
import re


# Subject Modesl
class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int
# Subject Modesl


# My Custom Models
class ChunkModel(BaseModel):
    chunk_id: int
    first_character_index: int
    last_character_index: int


class DocumentModel(BaseModel):
    doc_id: int
    file_path: str
    chunks: List[ChunkModel]
# My Custom Models


class Chunker:
    def __init__(self, chunk_size):
        self.chunk_size = chunk_size
        self.chunk_id = 1
        self.doc_id = 1
        self.documents = []


    def __chunk_text(self, f_path):
        start = 0
        chunks = []
        try:
            with open(f_path, 'r') as f:
                f_content = f.read()

                chunk = f_content[start: start + self.chunk_size]

                while chunk:
                    chunks.append(
                        ChunkModel(
                            chunk_id=self.chunk_id,
                            first_character_index=start,
                            last_character_index=start + len(chunk),
                        )
                    )

                    start += self.chunk_size

                    chunk = f_content[start: start + self.chunk_size]
                    self.chunk_id += 1


                self.documents.append(
                    DocumentModel(
                        doc_id=self.doc_id,
                        file_path=f_path,
                        chunks=chunks
                    )
                )

                self.doc_id += 1

        except Exception as e:
            raise ValueError(f'coudn\'t chunk {f_path}: {e}')



    def __chunk_code(self, f_path):
        ...


    def __save_documents(self):
        documents_json = [d.model_dump() for d in self.documents]
        save_dir = 'data/processed'
        os.makedirs(save_dir, exist_ok=True)

        with open(os.path.join(save_dir, 'documents.json'), 'w') as f:
            json.dump(documents_json, f, indent=4)


    def chunk_all(self):
        for root, _, files in os.walk('data/raw/'):
            for f in files:
                f_path = os.path.join(root, f)
                e_ext = f_path.split('.')[-1]

                if e_ext == 'py':
                    self.__chunk_code(f_path)

                elif e_ext in ['txt', 'md']:
                    self.__chunk_text(f_path)

        self.__save_documents()



def main():
    chunker = Chunker(2000)
    chunker.chunk_all()


if __name__ == '__main__':
    main()
