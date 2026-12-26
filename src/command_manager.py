from src.indexer import Indexer
from src.chunker import Chunker
from src.tokenizer import Tokenizer
from src.retriever import Retriever
from src.evaluator import Evaluator
from src.generator import AnswerGenerator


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


    def answer(self, query: str, k: int = 5):
        generator = AnswerGenerator()
        generator.answer(query, k, display=True)


    def answer_dataset(self, student_search_results_path: str, save_directory: str):
        generator = AnswerGenerator()
        generator.answer_dataset(student_search_results_path, save_directory)


    def evaluate(self, student_search_results_path: str, dataset_path: str):
        Evaluator(student_search_results_path, dataset_path)
