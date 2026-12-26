run:
	@uv run -m src


index:
	@uv run -m src index


search_dataset:
	@uv run -m src search_dataset \
		--dataset_path "datasets_public/public/UnansweredQuestions/dataset_docs_public.json" \
		--k 5 \
		--save_directory "data/output/"


answer_dataset:
	@uv run -m src answer_dataset \
		--student_search_results_path "data/output/dataset_docs_public.json" \
		--save_directory "data/output/answers/"


evaluate:
	@uv run -m src evaluate \
		--student_search_results_path "data/output/dataset_docs_public.json" \
		--dataset_path "datasets_public/public/AnsweredQuestions/dataset_docs_public.json"


pipeline: index search_dataset evaluate answer_dataset


clean:
	@find src -type d -name "__pycache__" -exec rm -rf {} +
	@find src -type d -name ".mypy_cache" -exec rm -rf {} +
