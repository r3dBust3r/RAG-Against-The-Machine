from src.models import DocumentModel
from src.models import UnansweredQuestion
from src.models import StudentSearchResults
from src.models import StudentSearchResultsAndAnswer
from src.models import EvaluationResult
from src.models import RagDataset
from typing import Any, List, Dict
import json
import os


class StorageManager:
    @staticmethod
    def save_documents(
        documents: List[DocumentModel],
        file_path: str
    ) -> None:
        documents_json = [d.model_dump() for d in documents]
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        try:
            with open(file_path, 'w') as f:
                json.dump(documents_json, f, indent=4)

        except Exception as e:
            raise ValueError(f'coudn\'t save {file_path}: {e}')

    @staticmethod
    def load_documents(documents_path: str) -> List[DocumentModel]:
        with open(documents_path, 'r') as f:
            documents = json.load(f)
            return [DocumentModel(**doc) for doc in documents]

    @staticmethod
    def save_json(dict_content: Dict[Any, Any], file_path: str) -> None:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        try:
            with open(file_path, 'w') as f:
                json.dump(dict_content, f, indent=4)

        except Exception as e:
            raise ValueError(f'coudn\'t save {file_path}: {e}')

    @staticmethod
    def save_evaluation(eval_res: EvaluationResult, file_path: str) -> None:
        StorageManager.save_json(
            eval_res.model_dump(),
            file_path
        )

    @staticmethod
    def save_student_search_results(
        student_search_results: StudentSearchResults,
        file_path: str
    ) -> None:
        StorageManager.save_json(
            student_search_results.model_dump(),
            file_path
        )

    @staticmethod
    def save_student_search_answers(
        student_answers: StudentSearchResultsAndAnswer,
        file_path: str
    ) -> None:
        StorageManager.save_json(
            student_answers.model_dump(),
            file_path
        )

    @staticmethod
    def load_student_search_res(file_path: str) -> StudentSearchResults:
        try:
            with open(file_path, 'r') as f:
                student_search_res = json.load(f)
                return StudentSearchResults(**student_search_res)

        except Exception as e:
            raise ValueError(f'coudn\'t load {file_path}: {e}')

    @staticmethod
    def load_ground_truth(file_path: str) -> RagDataset:
        try:
            with open(file_path, 'r') as f:
                ground_truth = json.load(f)
                return RagDataset(**ground_truth)

        except Exception as e:
            raise ValueError(f'coudn\'t load {file_path}: {e}')

    @staticmethod
    def load_json(file_path: str) -> Any:
        try:
            with open(file_path, 'r') as f:
                return json.load(f)

        except Exception as e:
            raise ValueError(f'coudn\'t load {file_path}: {e}')

    @staticmethod
    def load_dataset(dataset_path: str) -> List[UnansweredQuestion]:
        validated_dataset = []
        try:
            with open(dataset_path, 'r') as f:
                dataset = json.load(f)['rag_questions']

            for question in dataset:
                validated_dataset.append(
                    UnansweredQuestion(**question)
                )
            return validated_dataset

        except Exception as e:
            raise ValueError(f'coudn\'t load {dataset_path}: {e}')
