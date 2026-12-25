from src.indexer import Indexer
from src.chunker import Chunker
from src.tokenizer import Tokenizer
from src.retriever import Retriever
from src.evaluator import Evaluator


"""
    - TODO [+] index -max_chunk_size <int>
    Ingest data/raw/ and build the index under data/processed/.


    - TODO [+] search <query> -k <int>
    Return the top-k sources for a single query.


    - TODO [+] search_dataset -dataset_path <path> -k <int> -save_directory <dir>
    Run search over a whole dataset and write a StudentSearchResults JSON file.


    - TODO [ ] answer <query> -k <int>
    Answer a single query using the retrieved context.


    - TODO [ ] answer_dataset -student_search_results_path <path> -save_directory <dir>
    Generate answers for a dataset, producing a StudentSearchResultsAndAnswer


    JSON file.
    - TODO [+] evaluate -student_search_results_path <path> -dataset_path <path>
    Report your own recall@k against a ground-truth dataset, for your own testing.


    - TODO [ ] params validation
"""


class CommandManager:
    def __init__(self):
        self.raw_data_path   = 'data/raw/'
        self.save_dir_path   = 'data/processed/'
        self.tokenizer = Tokenizer()


    def index(self, max_chunk_size: int = 2000):
        chunker = Chunker(max_chunk_size, self.save_dir_path, self.raw_data_path)
        chunker.chunk_all()

        indexer = Indexer(self.save_dir_path, chunker, self.tokenizer)
        indexer.save()


    def search(self, query: str, k: int = 5):
        retriever = Retriever(self.save_dir_path, self.tokenizer)
        retriever.retrieve_one(query, k, display=True)


    def search_dataset(self, dataset_path: str, save_directory: str, k: int = 5):
        retriever = Retriever(self.save_dir_path, self.tokenizer)
        retriever.retrieve_dataset(dataset_path, save_directory, k)


    def answer(self):
        ...


    def answer_dataset(self):
        ...


    def evaluate(self, student_search_results_path: str, dataset_path: str):
        Evaluator(student_search_results_path, dataset_path)
