from src.models import DocumentModel
from src.models import UnansweredQuestion
from src.models import StudentSearchResults
from src.models import RagDataset
import json
import os


class StorageManager:
    def save_documents(documents, file_path):
        documents_json = [d.model_dump() for d in documents]
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        try:
            with open(file_path, 'w') as f:
                json.dump(documents_json, f, indent=4)

        except Exception as e:
            raise ValueError(f'coudn\'t save {file_path}: {e}')



    def load_documents(documents_path):
        with open(documents_path, 'r') as f:
            documents = json.load(f)
            return [DocumentModel(**doc) for doc in documents]



    def save_json(dict_content, file_path):
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        try:
            with open(file_path, 'w') as f:
                json.dump(dict_content, f, indent=4)

        except Exception as e:
            raise ValueError(f'coudn\'t save {file_path}: {e}')



    def save_evaluation(eval_res, file_path):
        StorageManager.save_json(
            eval_res.model_dump(),
            file_path
        )



    def save_student_search_results(student_search_results, file_path):
        StorageManager.save_json(
            student_search_results.model_dump(),
            file_path
        )



    def save_student_search_answers(student_answers, file_path):
        StorageManager.save_json(
            student_answers.model_dump(),
            file_path
        )



    def load_student_search_res(file_path):
        try:
            with open(file_path, 'r') as f:
                student_search_res = json.load(f)
                return StudentSearchResults(**student_search_res)

        except Exception as e:
            raise ValueError(f'coudn\'t load {file_path}: {e}')



    def load_ground_truth(file_path):
        try:
            with open(file_path, 'r') as f:
                ground_truth = json.load(f)
                return RagDataset(**ground_truth)

        except Exception as e:
            raise ValueError(f'coudn\'t load {file_path}: {e}')



    def load_json(file_path):
        try:
            with open(file_path, 'r') as f:
                return json.load(f)

        except Exception as e:
            raise ValueError(f'coudn\'t load {file_path}: {e}')



    def load_dataset(dataset_path):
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
