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


class Tokenizer:
    def __init__(self):
        pass

    def tokenize(self, content: str):
        tokens = re.split(r'[\s~!@#$%^&*()_={}/\[\]?.,;:-]', content)
        tokens = [t for t in tokens if t]
        return tokens



class Indexer:
    def __init__(self, save_dir, tokenizer):
        self.documents_file = os.path.join(save_dir, 'documents.json')
        self.tokens_file = os.path.join(save_dir, 'tokens.json')
        self.other_stats_file = os.path.join(save_dir, 'other_stats.json')
        self.tokenizer = tokenizer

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
                    c_tokens = self.tokenizer.tokenize(c_content)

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
        # TODO: [+] IDF: inversed document frequency (calculated from the above)




class BM25:
    # TODO [+] 1. Tokenize the user's search query.
    # TODO [+] 2. Retrieve candidate chunks using the query tokens.
    # TODO [ ] 3. Calculate a BM25 score for each candidate chunk.
    # TODO [ ] 4. Rank chunks by score.
    # TODO [ ] 5. Return the most relevant chunks.

    def __init__(self, save_dir, tokenizer):
        self.save_dir = save_dir
        self.tokenizer = tokenizer
        self.tokens = {}
        self.query_tokens = {}
        self.documents = []
        self.other_stats = {}

        self.documents_file = os.path.join(self.save_dir, 'documents.json')
        self.tokens_file = os.path.join(self.save_dir, 'tokens.json')
        self.other_stats_file = os.path.join(self.save_dir, 'other_stats.json')

        self.__load_documents()
        self.__load_tokens()
        self.__load_other_stats()


    def __load_documents(self):
        with open(self.documents_file, 'r') as f:
            self.documents = json.load(f)
            self.documents = [DocumentModel(**d) for d in self.documents]


    def __load_tokens(self):
        with open(self.tokens_file) as f:
            self.tokens = json.load(f)


    def __load_other_stats(self):
        with open(self.other_stats_file) as f:
            self.other_stats = json.load(f)


    def tokenize(self, query):
        q_tokens = self.tokenizer.tokenize(query)
        return q_tokens


    def filter_condidate_chunks(self, query_tokens):
        # filter related tokens to the query from tokens.json
        self.query_tokens = {
            token: metadata for token, metadata in self.tokens.items()
            if token in query_tokens
        }

        # related chunks IDs
        related_chunks_ids = []

        # keep the tokens available only, ignore unindexed ones
        query_tokens = [token for token in query_tokens if token in self.tokens]

        for token in query_tokens:
            related_chunks_ids.extend(
                self.query_tokens[token]['tf'].keys()
            )

        related_chunks_ids = [int(n) for n in related_chunks_ids]
        related_chunks_ids = sorted(set(related_chunks_ids))



        # match related chunks IDs to the acual sources
        related_chunks_sources = {}

        for d in self.documents:
            for c in d.chunks:
                if c.chunk_id in related_chunks_ids:
                    if d.file_path not in related_chunks_sources:
                        related_chunks_sources[d.file_path] = [c]
                    else:
                        related_chunks_sources[d.file_path].append(c)


        return related_chunks_sources


    # BM25 score calculator
    def calc_scores(self, condidate_chunks, top_k):
        self.scores = []
        tokens = self.query_tokens.keys()
        for doc, chunks in condidate_chunks.items():
            doc_content = ''
            with open(doc, 'r') as f:
                doc_content = f.read()

            for c in chunks:
                chunk_score = 0
                chunk_id = c.chunk_id
                chunk_content = doc_content[c.first_character_index:c.last_character_index]
                chunk_tokens = self.tokenize(chunk_content)

                for query_token in tokens:
                    if query_token in chunk_tokens:
                        idf = self.query_tokens[query_token]['idf']
                        tf = self.query_tokens[query_token]['tf'][str(chunk_id)]
                        k = 1.2
                        b = 0.75
                        dl = self.other_stats['dl'][str(chunk_id)]
                        avgdl = self.other_stats['avgdl']

                        # print('token:', query_token)
                        formula1 = f'BM25(D,Q) = IDF(q) * ((TF(q,D) * (k + 1)) / ((TF(q,D) + k * (1 - b + b * (DL(D) / avgdl))))'
                        formula2 = f'BM25(D,Q) = {idf} * ({tf} * ({k} + 1)) / ({tf} + {k} * (1 - {b} + {b} * ({dl} / {avgdl}))))'
                        token_score = idf * ((tf * (k + 1)) / (tf + k * (1 - b + b * (dl / avgdl))))

                        chunk_score += token_score


                        # print(formula1)
                        # print(formula2)
                        # print(f'score of {query_token} in chunk {chunk_id}: {token_score}')

                    ... # for q_token in tokens

                self.scores.append((chunk_id, chunk_score))

        ... # for doc
        # sorting the scores
        self.scores = sorted(
            self.scores,
            key=lambda item: item[1],
            reverse=True
        )

        return self.scores[:top_k]


def main():
    save_dir = 'mydata/processed'

    chunker = Chunker(500, save_dir)
    chunker.chunk_all()

    tokenizer = Tokenizer()

    indexer = Indexer(save_dir, tokenizer)
    indexer.load_chunks()

    bm25 = BM25(save_dir, tokenizer)

    query = 'the best way to learn python'
    tokens = bm25.tokenize(query)

    condidate_chunks = bm25.filter_condidate_chunks(tokens)
    scores = bm25.calc_scores(condidate_chunks, 5)


    print('=' * 42)
    print(' RESULTS WHEN K=5')
    print('=' * 42)
    for cid, score in scores: print(f' # SCORE OF {cid} \t-> \t{score}')



if __name__ == '__main__':
    main()
