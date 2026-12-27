from src.models import MinimalSource
from src.models import MinimalSearchResults
from src.models import StudentSearchResults
from src.storage_manager import StorageManager
from src.tokenizer import Tokenizer
from typing import Any, Dict, List, Set, Tuple
import tqdm
import os


class Retriever:
    def __init__(self, save_dir: str, tokenizer: Tokenizer) -> None:
        self.save_dir = save_dir
        self.tokenizer = tokenizer

        self.tokens: Dict[str, Any] = StorageManager.load_json(
            os.path.join(save_dir, 'tokens.json')
        )
        self.corpus_stats: Dict[str, Any] = StorageManager.load_json(
            os.path.join(save_dir, 'corpus_stats.json')
        )
        self.documents = StorageManager.load_documents(
            os.path.join(save_dir, 'documents.json')
        )

        self.query_tokens: Dict[str, Any] = {}

    def __filter_candidate_chunks(
            self,
            query_tokens: List[str]
    ) -> List[MinimalSource]:
        # Filter indexed query tokens
        self.query_tokens = {
            token: self.tokens[token]
            for token in query_tokens
            if token in self.tokens
        }

        # Collect candidate chunk IDs
        candidate_chunks_ids: Set[int] = set()

        for metadata in self.query_tokens.values():
            candidate_chunks_ids.update(
                int(chunk_id)
                for chunk_id in metadata['tf'].keys()
            )

        # Match candidate IDs to their actual sources
        candidate_minimal_sources = []

        for doc in self.documents:
            for minimal_source in doc.minimal_sources:

                if minimal_source.chunk_id in candidate_chunks_ids:
                    candidate_minimal_sources.append(minimal_source)

        return candidate_minimal_sources

    def __calc_scores(
            self,
            candidate_chunks: List[MinimalSource]
    ) -> List[Tuple[MinimalSource, float]]:

        all_scores = []

        k = 1.2
        b = 0.75
        avgdl = self.corpus_stats['avgdl']

        for ms in candidate_chunks:
            chunk_id = str(ms.chunk_id)
            dl = self.corpus_stats['dl'][chunk_id]

            chunk_score = 0

            for _, metadata in self.query_tokens.items():
                tf = metadata['tf'].get(chunk_id, 0)
                if tf == 0:
                    continue

                idf = metadata['idf']
                token_score = idf * (
                    (tf * (k + 1)) /
                    (tf + k * (1 - b + b * (dl / avgdl)))
                )
                chunk_score += token_score

            all_scores.append((ms, chunk_score))

        return sorted(all_scores, key=lambda item: item[1], reverse=True)

    def retrieve_one(
            self,
            query: str,
            top_k: int,
            display: bool = False
    ) -> List[Tuple[MinimalSource, float]]:
        # tokenize the query
        query_tokens = self.tokenizer.tokenize(query)

        # filter candidate chunks only
        candidate_chunks = self.__filter_candidate_chunks(query_tokens)

        # calc the scores of the query
        scores = self.__calc_scores(candidate_chunks)[:top_k]

        if display:
            for res in scores:
                ms, score = res
                ch = f'[{ms.first_character_index}:{ms.last_character_index}]'
                print(f'{score:<22}{ch:<15}{ms.file_path}')

        return scores

    def retrieve_dataset(
            self,
            dataset_path: str,
            output_dir_path: str,
            top_k: int
    ) -> None:
        dataset = StorageManager.load_dataset(dataset_path)

        student_search_results = StudentSearchResults(
            search_results=[],
            k=top_k
        )

        for question in tqdm.tqdm(dataset, desc='Searching the dataset'):
            retrieved_scores = self.retrieve_one(question.question, top_k)
            retrieved_sources = [ret_src[0] for ret_src in retrieved_scores]

            minimal_search_results = MinimalSearchResults(
                question_id=question.question_id,
                question=question.question,
                retrieved_sources=retrieved_sources
            )

            student_search_results.search_results.append(
                minimal_search_results
            )

        output_file_path = os.path.join(
            output_dir_path,
            os.path.basename(dataset_path)
        )

        StorageManager.save_student_search_results(
            student_search_results,
            output_file_path
        )
