from src.tokenizer import Tokenizer
from src.command_manager import Retriever
from src.generator import AnswerGenerator

from fastapi import FastAPI
from typing import Dict

app = FastAPI(docs_url='/')
retriever = Retriever('data/processed', Tokenizer())
answer_generator = AnswerGenerator()


@app.get('/retrieve')
def retrieve(query: str, k: int = 5) -> Dict:
    if not query.strip():
        return {'error': 'query is empty!'}

    if k <= 0:
        return {'error': 'k must be a valid positive number!'}

    return {
        'query': query,
        'top_k': k,
        'retrieved_sources': retriever.retrieve_one(query, k)
    }


@app.get('/answer')
def answer(query: str, k: int = 5) -> Dict:
    if not query.strip():
        return {'error': 'query is empty!'}

    if k <= 0:
        return {'error': 'k must be a valid positive number!'}

    return {
        'question': query,
        'top_k': k,
        'generated_answer': answer_generator.answer(query, k)
    }
