from pydantic import BaseModel
from pydantic import Field
from typing import List, Dict
import uuid


class MinimalSource(BaseModel):
    chunk_id: int | None = None
    file_path: str
    first_character_index: int
    last_character_index: int



class UnansweredQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str



class AnsweredQuestion(UnansweredQuestion):
    sources: List[MinimalSource]
    answer: str



class RagDataset(BaseModel):
    rag_questions: List[AnsweredQuestion | UnansweredQuestion]



class MinimalSearchResults(BaseModel):
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]



class StudentSearchResults(BaseModel):
    search_results: List[MinimalSearchResults]
    k: int



class EvaluationResult(BaseModel):
    search_results: str
    ground_truth: str
    number_of_questions: int
    scores: Dict[str, float]




# ----------- MINE -------------

class DocumentModel(BaseModel):
    doc_id: int
    file_path: str
    minimal_sources: List[MinimalSource]




# class MinimalSource: ...
# class UnansweredQuestion: ...
# class AnsweredQuestion: ...
# class RagDataset: ...
# class MinimalSearchResults: ...
# class MinimalAnswer: ...
# class StudentSearchResults: ...
# class StudentSearchResultsAndAnswer: ...