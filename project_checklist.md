## RAG PipeLine
- [+] chunking              `class Chunker:          def __init__`
- [+] tokenizing            `class Tokenizer:        def __init__`
- [+] indexing              `class Indexer:          def __init__`
- [+] retrieving            `class Retriever:        def __init__`
- [+] answer generation     `class AnswerGenerator:  def __init__`
- [+] evaluation            `class Evaluator:        def __init__`



## Helper classes
- [+] managing storage      `class StorageManager:   def __init__`
- [+] managing cli          `class CommandManager    def __init__`



## Separated File
- [+] `src/chunker.py`
- [+] `src/tokenizer.py`
- [+] `src/indexer.py`
- [+] `src/retriever.py`
- [+] `src/models.py`
- [+] `src/generator.py`
- [+] `src/evaluator.py`
- [+] `src/storage_manager.py`
- [+] `src/command_manager.py`


## Project checklist
- [ ] Error Handeling
- [ ] Flake
- [ ] Mypy
- [ ] Readme
- [ ] Theory
- [ ] CLI Params Validation


## Bonus
- [ ] Local HTTP API
- [ ] Caching
- [ ] Incremental Indexing


## Things I must do
- [ ] Testing the Private Dataset
- [ ] Take a Look into the Correction Sheet
- [ ] Read the Subject
- [ ] Check if all Data Models have been Implemented and Used
- [ ] Correct the Evaluator
