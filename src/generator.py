from transformers import AutoModelForCausalLM
from transformers import AutoTokenizer
from torch import float32
from torch import inference_mode

from src.retriever import Retriever
from src.tokenizer import Tokenizer
from src.storage_manager import StorageManager
from src.models import StudentSearchResultsAndAnswer
from src.models import MinimalAnswer
from src.models import MinimalSource

import tqdm
import os


class AnswerGenerator:
    def __init__(self) -> None:
        self.retriever = Retriever('data/processed/', Tokenizer())
        self.model_name = 'Qwen/Qwen3-0.6B'

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            dtype=float32
        )

        self.model.eval()

    def __generate(self, query: str, context_content: str) -> str:
        messages = [
            {
                'role': 'system',
                'content': (
                    'You are a helpful assistant.'
                    'Answer using only the provided context.'
                    "If the answer is not in the context, say you don't know."
                    'DO NOT INVENT INFORMATION.'
                )
            },
            {
                'role': 'user',
                'content': (
                    f'CONTEXT:\n{context_content}\n\n'
                    f'QUESTION:\n{query}'
                )
            }
        ]

        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False
        )

        model_inputs = self.tokenizer(
            prompt,
            return_tensors='pt'
        ).to(self.model.device)

        with inference_mode():
            generated_ids = self.model.generate(  # type: ignore[misc]
                **model_inputs,
                max_new_tokens=300,
                do_sample=False,
                use_cache=True,
                pad_token_id=self.tokenizer.eos_token_id
            )

        output_ids = generated_ids[0][
            model_inputs.input_ids.shape[1]:
        ]

        answer = str(
            self.tokenizer.decode(output_ids, skip_special_tokens=True)
        )
        return answer.strip()

    def answer(
        self,
        query: str,
        k: int,
        minimal_sources: list[MinimalSource] = [],
        display: bool = False
    ) -> str:
        if not minimal_sources:
            retrieved = self.retriever.retrieve_one(query, k)
            minimal_sources = [ms[0] for ms in retrieved]

        context_content = ''

        for ms in minimal_sources:
            with open(ms.file_path, 'r') as f:
                chunk_content = f.read()[
                    ms.first_character_index:ms.last_character_index
                ]
                context_content += f'{chunk_content}\n\n'

        answer = self.__generate(query, context_content)

        if display:
            print(f'Question: {query}')
            print(f'Answer: {answer}')

        return answer

    def answer_dataset(
            self,
            student_search_results_path: str,
            save_directory: str
    ) -> None:
        student_search_results = StorageManager.load_student_search_res(
            student_search_results_path
        )
        k = student_search_results.k

        student_answers = StudentSearchResultsAndAnswer(
            search_results=[],
            k=k
        )

        for search_result in tqdm.tqdm(
            student_search_results.search_results,
            desc='Generating answers'
        ):
            question = search_result.question
            minimal_sources = search_result.retrieved_sources
            answer = self.answer(question, k, minimal_sources)

            student_answers.search_results.append(
                MinimalAnswer(
                    question_id=search_result.question_id,
                    question=question,
                    retrieved_sources=minimal_sources,
                    answer=answer,
                )
            )

        output_file = os.path.join(
            save_directory,
            os.path.basename(student_search_results_path)
        )
        StorageManager.save_student_search_answers(
            student_answers,
            output_file
        )
