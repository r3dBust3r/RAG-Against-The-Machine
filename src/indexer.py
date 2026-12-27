from src.storage_manager import StorageManager
from src.chunker import Chunker
from src.tokenizer import Tokenizer
from collections import Counter
from typing import Any, Dict
import tqdm
import math
import os


class Indexer:
    def __init__(
            self,
            save_dir: str,
            chunker: Chunker,
            tokenizer: Tokenizer
    ) -> None:
        self.tokens_file_path = os.path.join(save_dir, 'tokens.json')
        self.corpus_stats_file_path = os.path.join(
            save_dir,
            'corpus_stats.json'
        )
        self.tokenizer = tokenizer
        self.chunker = chunker

        self.token_id: int = 1
        self.tokens: Dict[str, Dict[str, Any]] = {}
        self.dl: Dict[int | None, int] = {}
        self.avgdl: float = 0
        self.nof_chks: int = 0
        self.nof_docs: int = 0

    def save(self) -> None:
        documents = self.chunker.documents

        self.nof_docs = len(documents)
        self.nof_chks = sum([len(doc.minimal_sources) for doc in documents])

        for doc in tqdm.tqdm(documents, desc='Indexing'):
            with open(doc.file_path, 'r') as f:
                doc_content = f.read()

                for chunk in doc.minimal_sources:
                    chunk_content = doc_content[
                        chunk.first_character_index:chunk.last_character_index
                    ]
                    chunk_tokens = self.tokenizer.tokenize(chunk_content)

                    # DL
                    self.dl[chunk.chunk_id] = len(chunk_tokens)

                    # TOKEN (DF & TF)
                    for token, token_tf in Counter(chunk_tokens).items():
                        if token not in self.tokens:
                            self.tokens[token] = {
                                "id": self.token_id,
                                "df": 0,
                                "tf": {},
                                "idf": 0.0
                            }
                            self.token_id += 1

                        self.tokens[token]['df'] += 1
                        self.tokens[token]['tf'][chunk.chunk_id] = token_tf

        # IDF
        N = self.nof_chks
        for token in self.tokens:
            df = self.tokens[token]["df"]
            idf = math.log(1 + (N - df + 0.5) / (df + 0.5))
            self.tokens[token]['idf'] = idf

        # AVGDL
        self.avgdl = sum([dl for dl in self.dl.values()]) / self.nof_chks

        # Corpus Stats
        corpus_stats = {
            'dl': self.dl,
            'avgdl': self.avgdl,
            'n_of_chks': self.nof_chks,
            'n_of_docs': self.nof_docs
        }

        # Data Persistence
        StorageManager.save_json(self.tokens, self.tokens_file_path)
        StorageManager.save_json(corpus_stats, self.corpus_stats_file_path)
