from src.chunker import Chunker
from src.tokenizer import Tokenizer
from src.indexer import Indexer
from src.retriever import Retriever


def main():
    # CONFIG
    save_dir_path   = 'data/processed/'
    raw_data_path   = 'data/raw/'

    dataset_path    = 'datasets_public/public/UnansweredQuestions/dataset_docs_public.json'
    output_dir_path = 'data/output/search_results/'


    # 1. chunking
    chunker = Chunker(2000, save_dir_path, raw_data_path)
    chunker.chunk_all()


    # 2. tokenizing
    tokenizer = Tokenizer()


    # 3. indexing
    indexer = Indexer(save_dir_path, chunker, tokenizer)
    indexer.save()


    # 4. retrieving
    retriever = Retriever(save_dir_path, tokenizer)
    # retriever.retrieve_one("What's the best way to hack a phone", 5, display=True)
    retriever.retrieve_dataset(dataset_path, output_dir_path, 5)


    # 5. answer generation
    ...



if __name__ == '__main__':
    main()
