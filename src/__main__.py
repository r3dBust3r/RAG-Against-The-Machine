from typing import List
from pydantic import BaseModel
from math import log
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
    def __init__(self, chunk_size, save_dir):
        self.chunk_size = chunk_size
        self.save_dir = save_dir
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
        os.makedirs(self.save_dir, exist_ok=True)

        with open(os.path.join(self.save_dir, 'documents.json'), 'w') as f:
            json.dump(documents_json, f, indent=4)


    def chunk_all(self):
        for root, _, files in os.walk('mydata/raw/'):
            for f in files:
                f_path = os.path.join(root, f)
                e_ext = f_path.split('.')[-1]

                if e_ext == 'py':
                    self.__chunk_code(f_path)

                elif e_ext in ['txt', 'md']:
                    self.__chunk_text(f_path)

        self.__save_documents()



class Indexer:
    def __init__(self, save_dir):
        self.documents_file = os.path.join(save_dir, 'documents.json')
        self.tokens_file = os.path.join(save_dir, 'tokens.json')
        self.other_stats_file = os.path.join(save_dir, 'other_stats.json')

        self.token_id = 1
        self.tokens = {}
        self.dl = {}
        self.avgdl = 0
        self.nof_chks = 0
        self.nof_docs = 0


    @staticmethod
    def __save_json(file_path, content):
        try:
            with open(file_path, 'w') as f:
                json.dump(content, f, indent=4)

        except Exception as e:
            raise ValueError(f'coudn\'t save to {file_path}: {e}')


    def load_chunks(self):
        documents = []

        with open(self.documents_file, 'r') as f:
            documents = json.load(f)

        documents = [DocumentModel(**d) for d in documents]

        self.nof_docs = len(documents)
        self.nof_chks = sum([len(d.chunks) for d in documents])


        for d in documents:
            with open(d.file_path, 'r') as f:
                d_content = f.read().lower()

                for c in d.chunks:
                    c_content = d_content[c.first_character_index:c.last_character_index]
                    c_tokens = re.split(r'[\s~!@#$%^&*()_={}/\[\]?.,:-]', c_content)
                    c_tokens = [t for t in c_tokens if t]


                    # DL
                    self.dl[c.chunk_id] = len(c_tokens)


                    for token in c_tokens:
                        if token not in self.tokens:
                            self.tokens[token] = {
                                "id": self.token_id,
                                "df": 0,
                                "tf": {},
                                "idf": 0.0
                            }
                            self.token_id += 1


                    # DF
                    for token in self.tokens:
                        if token in c_tokens:
                            self.tokens[token]['df'] += 1


                    # TF
                    for token in self.tokens:
                        token_tf = c_tokens.count(token)
                        if token_tf:
                            self.tokens[token]['tf'][c.chunk_id] = token_tf


        # IDF
        N = self.nof_chks
        for token in self.tokens:
            df = self.tokens[token]["df"]
            idf = log(1 + (N - df + 0.5) / (df + 0.5))
            self.tokens[token]['idf'] = idf


        # AVGDL
        self.avgdl = sum([dl for dl in self.dl.values()]) / self.nof_chks



        stats = {
            'dl': self.dl,
            'avgdl': self.avgdl,
            'n_of_chks': self.nof_chks,
            'n_of_docs': self.nof_docs
        }

        self.__save_json(self.tokens_file, self.tokens)
        self.__save_json(self.other_stats_file, stats)


        # print(f'[*] processed {self.nof_docs} documents')
        # print(f'[*] generated {self.nof_chks} chunks')
        # print(f'[*] generated {len(self.tokens)} tokens')
        # print(f'[*] AVGDL: {self.avgdl}')


        # TODO: [+] DL: chunk length (length of tokens in the chunk)
        # TODO: [+] AVGDL: avg chunk length (sum of all devided by total of chuns)
        # TODO: [+] TF: term frequency (how many times the term appeared in the chunk)
        # TODO: [+] DF: document frequency (in how many chunks the term appreared)
        # TODO: [ ] IDF: inversed document frequency (calculated from the above)




def main():
    save_dir = 'mydata/processed'

    chunker = Chunker(500, save_dir)
    chunker.chunk_all()

    indexer = Indexer(save_dir)
    indexer.load_chunks()


if __name__ == '__main__':
    main()
