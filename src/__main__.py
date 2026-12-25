from src.chunker import Chunker
from src.tokenizer import Tokenizer
from src.indexer import Indexer
from src.retriever import Retriever
from src.evaluator import Evaluator
from src.command_manager import CommandManager
from fire import Fire


def main():
    Fire(CommandManager())


if __name__ == '__main__':
    main()
