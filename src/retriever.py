from src.models import UnansweredQuestion
from src.models import MinimalSearchResults
from src.models import StudentSearchResults
from src.storage_manager import StorageManager
import tqdm
import json
import os




class Retriever:
    def __init__(self, save_dir, tokenizer):
        self.save_dir = save_dir
        self.tokenizer = tokenizer

        self.tokens = StorageManager.load_json(os.path.join(save_dir, 'tokens.json'))
        self.corpus_stats = StorageManager.load_json(os.path.join(save_dir, 'corpus_stats.json'))
        self.documents = StorageManager.load_documents(os.path.join(save_dir, 'documents.json'))

        self.query_tokens = {}


    def __filter_condidate_chunks(self, query_tokens):
            # filter related tokens to the query from tokens.json
            self.query_tokens = {
                token: metadata for token, metadata in self.tokens.items()
                if token in query_tokens
            }
    
            # condidate chunks IDs
            condidate_chunks_ids = []
    
            # keep the tokens available only, ignore unindexed ones
            query_tokens = [token for token in query_tokens if token in self.tokens]
    
            for token in query_tokens:
                condidate_chunks_ids.extend(
                    self.query_tokens[token]['tf'].keys()
                )
    
            condidate_chunks_ids = [int(n) for n in condidate_chunks_ids]
            condidate_chunks_ids = sorted(set(condidate_chunks_ids))


            # match condidate chunks IDs to their acual sources
            condidate_minimal_sources = []

            for doc in self.documents:
                for minimal_source in doc.minimal_sources:
                    if minimal_source.chunk_id in condidate_chunks_ids:
                        condidate_minimal_sources.append(
                            minimal_source
                        )

            return condidate_minimal_sources



    def __calc_scores(self, condidate_chunks):
        all_scores = []
        query_tokens = self.query_tokens.keys()

        k = 1.2
        b = 0.75
        avgdl = self.corpus_stats['avgdl']

        for ms in condidate_chunks:
            chunk_content = ''

            with open(ms.file_path, 'r') as f:
                chunk_content = f.read()[ms.first_character_index:ms.last_character_index]

            chunk_score = 0
            chunk_id = ms.chunk_id
            chunk_tokens = self.tokenizer.tokenize(chunk_content)

            dl = self.corpus_stats['dl'][str(chunk_id)]

            for q_token in query_tokens:
                if q_token in chunk_tokens:
                    idf = self.query_tokens[q_token]['idf']
                    tf = self.query_tokens[q_token]['tf'][str(chunk_id)]

                    token_score = idf * ((tf * (k + 1)) / (tf + k * (1 - b + b * (dl / avgdl))))

                    chunk_score += token_score


            all_scores.append((ms, chunk_score))


        all_scores = sorted(all_scores, key=lambda item: item[1], reverse=True)
        return all_scores




    def retrieve_one(self, query, top_k, display=False):
        # tokenize the query
        query_tokens = self.tokenizer.tokenize(query)

        # filter condidate chunks only
        condidate_chunks = self.__filter_condidate_chunks(query_tokens)

        # calc the scores of the query
        scores = self.__calc_scores(condidate_chunks)[:top_k]

        if display:
            for res in scores:
                ms, score = res
                chunk_range = f'[{ms.first_character_index}:{ms.last_character_index}]'
                print(f'{score:<22}{chunk_range:<15}{ms.file_path}')

        return scores



    def retrieve_dataset(self, dataset_path, output_dir_path, top_k):
        dataset = StorageManager.load_dataset(dataset_path)

        student_search_results = StudentSearchResults(
            search_results=[],
            k=top_k
        )

        for question in tqdm.tqdm(dataset, desc=f'Searching the dataset'):
            retrieved_sources = self.retrieve_one(question.question, top_k) 
            retrieved_sources = [ret_src[0] for ret_src in retrieved_sources]

            minimal_search_results = MinimalSearchResults(
                question_id=question.question_id,
                question=question.question,
                retrieved_sources=retrieved_sources
            )

            student_search_results.search_results.append(minimal_search_results)


        output_file_path = os.path.join(output_dir_path, os.path.basename(dataset_path))
        StorageManager.save_student_search_results(student_search_results, output_file_path)
