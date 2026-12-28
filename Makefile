run:
	@uv run -m src


install:
	@uv sync


debug:
	@uv run -m pdb -m src


lint:
	@uv run -m flake8 src
	@uv run -m mypy src \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs


api:
	@uv run -m uvicorn src.api:app --reload 


index:
	@uv run -m src index


search_dataset:
	@uv run -m src search_dataset \
		--dataset_path "datasets_public/public/UnansweredQuestions/dataset_docs_public.json" \
		--save_directory "data/output/" \
		--k 5


answer_dataset:
	@uv run -m src answer_dataset \
		--student_search_results_path "data/output/dataset_docs_public.json" \
		--save_directory "data/output/answers/"


evaluate:
	@uv run -m src evaluate \
		--student_search_results_path "data/output/dataset_docs_public.json" \
		--dataset_path "datasets_public/public/AnsweredQuestions/dataset_docs_public.json"


pipeline: index search_dataset evaluate answer_dataset


docs_public:
	@echo "\nDOCS_PUBLIC"
	@echo "------------"
	@uv run -m src search_dataset \
		--dataset_path "datasets_public/public/UnansweredQuestions/dataset_docs_public.json" \
		--save_directory "data/output/" \
		--k 5

	@uv run -m src evaluate \
		--student_search_results_path "data/output/dataset_docs_public.json" \
		--dataset_path "datasets_public/public/AnsweredQuestions/dataset_docs_public.json"


code_public:
	@echo "\nCODE_PUBLIC"
	@echo "------------"
	@uv run -m src search_dataset \
		--dataset_path "datasets_public/public/UnansweredQuestions/dataset_code_public.json" \
		--save_directory "data/output/" \
		--k 5

	@uv run -m src evaluate \
		--student_search_results_path "data/output/dataset_code_public.json" \
		--dataset_path "datasets_public/public/AnsweredQuestions/dataset_code_public.json"


docs_private:
	@echo "\nDOCS_PRIVATE"
	@echo "------------"
	@uv run -m src search_dataset \
		--dataset_path "datasets_private/private/UnansweredQuestions/dataset_docs_private.json" \
		--save_directory "data/output/" \
		--k 5

	@uv run -m src evaluate \
		--student_search_results_path "data/output/dataset_docs_private.json" \
		--dataset_path "datasets_private/private/AnsweredQuestions/dataset_docs_private.json"


code_private:
	@echo "\nCODE_PRIVATE"
	@echo "------------"
	@uv run -m src search_dataset \
		--dataset_path "datasets_private/private/UnansweredQuestions/dataset_code_private.json" \
		--save_directory "data/output/" \
		--k 5

	@uv run -m src evaluate \
		--student_search_results_path "data/output/dataset_code_private.json" \
		--dataset_path "datasets_private/private/AnsweredQuestions/dataset_code_private.json"


benchmark_all_dataset: index docs_public docs_private code_public code_private


clean:
	@find src -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type d -name ".mypy_cache" -exec rm -rf {} +


fclean: clean
	@rm -rf data/output/ data/processed/
