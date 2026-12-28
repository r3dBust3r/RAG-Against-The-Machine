from src.storage_manager import StorageManager
from src.models import AnsweredQuestion
from src.models import EvaluationResult
from src.models import MinimalSearchResults
from typing import cast
import os


class Evaluator:
    def __init__(
            self,
            student_search_res_path: str,
            ground_truth_path: str
    ) -> None:
        self.student_search_res = StorageManager.load_student_search_res(
            student_search_res_path
        )
        self.ground_truth = StorageManager.load_ground_truth(
            ground_truth_path
        )

        student_search_res = self.student_search_res.search_results
        ground_truth = self.ground_truth.rag_questions

        print('-' * 10, 'Evaluation Results', '-' * 10)
        print()
        print(f'Questions evaluated: {len(student_search_res)}\n')

        scores = {}

        for k in [1, 3, 5, 10]:
            success = 0
            for i, minimal_search_res in enumerate(student_search_res):
                res = self.__evaluate_one(
                    cast(AnsweredQuestion, ground_truth[i]),
                    minimal_search_res,
                    k
                )

                if res:
                    success += 1

            score = success / len(student_search_res)
            print(f'* Recall@{k:<2} : {score:.3f} ..... ({score * 100:.2f}%)')

            scores[f'recall@{k}'] = score

        print(f'\n{scores}')

        StorageManager.save_evaluation(
            EvaluationResult(
                search_results=student_search_res_path,
                ground_truth=ground_truth_path,
                number_of_questions=len(student_search_res),
                scores=scores
            ),
            os.path.join(
                os.path.dirname(student_search_res_path),
                'recall_scores.json'
            )
        )

    def __evaluate_one(
        self,
        answered_question: AnsweredQuestion,
        minimal_search_res: MinimalSearchResults,
        recall_at_k: int
    ) -> bool:
        expected_src = answered_question.sources[0]

        student_res_srcs = minimal_search_res.retrieved_sources[:recall_at_k]
        for src in student_res_srcs:
            if src.file_path != expected_src.file_path:
                continue

            s1 = src.first_character_index
            e1 = src.last_character_index
            s2 = expected_src.first_character_index
            e2 = expected_src.last_character_index

            if self.__calc_iou(s1, e1, s2, e2) >= 0.05:
                return True

        return False

    def __calc_iou(self, s1: int, e1: int, s2: int, e2: int) -> float:
        intsec = min(e1, e2) - max(s1, s2)
        union = (e1 - s1) + (e2 - s2) - intsec

        if intsec <= 0 or union <= 0:
            return 0.0

        return intsec / union
