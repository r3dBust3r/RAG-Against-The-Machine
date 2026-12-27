from src.models import DocumentModel
from src.models import MinimalSource
from src.storage_manager import StorageManager
import os


class Chunker:
    def __init__(
            self,
            chunk_size: int,
            save_dir: str,
            raw_data_path: str
    ) -> None:
        self.chunk_size = chunk_size
        self.save_dir = save_dir
        self.raw_data_path = raw_data_path
        self.chunk_id = 1
        self.doc_id = 1
        self.documents: list[DocumentModel] = []
        self.processing_files: dict[str, list[str]] = {
            'txt': [],
            'md': [],
            'py': [],
        }

    def __chunk_text(self, f_path: str) -> None:
        start = 0
        minimal_sources = []
        try:
            with open(f_path, 'r') as f:
                f_content = f.read()

                chunk = f_content[start: start + self.chunk_size]

                while chunk:
                    minimal_source = MinimalSource(
                        chunk_id=self.chunk_id,
                        file_path=f_path,
                        first_character_index=start,
                        last_character_index=start + len(chunk),
                    )

                    minimal_sources.append(minimal_source)

                    start += self.chunk_size

                    chunk = f_content[start: start + self.chunk_size]
                    self.chunk_id += 1

                self.documents.append(
                    DocumentModel(
                        doc_id=self.doc_id,
                        file_path=f_path,
                        minimal_sources=minimal_sources
                    )
                )

                self.doc_id += 1

        except Exception as e:
            raise ValueError(f'coudn\'t chunk {f_path}: {e}')

    def __chunk_code(self, f_path: str) -> None:
        start = 0
        minimal_sources = []

        try:
            with open(f_path, 'r') as f:
                code_lines = f.readlines()

            chunk = ''

            for line in code_lines:
                if len(chunk) + len(line) <= self.chunk_size:
                    chunk += line

                else:
                    minimal_sources.append(
                        MinimalSource(
                            chunk_id=self.chunk_id,
                            file_path=f_path,
                            first_character_index=start,
                            last_character_index=start + len(chunk),
                        )
                    )

                    start += len(chunk)

                    chunk = line
                    self.chunk_id += 1

            minimal_sources.append(
                MinimalSource(
                    chunk_id=self.chunk_id,
                    file_path=f_path,
                    first_character_index=start,
                    last_character_index=start + len(chunk),
                )
            )
            self.chunk_id += 1

            self.documents.append(
                DocumentModel(
                    doc_id=self.doc_id,
                    file_path=f_path,
                    minimal_sources=minimal_sources
                )
            )

            self.doc_id += 1

        except Exception as e:
            raise ValueError(f'coudn\'t chunk {f_path}: {e}')

    def chunk_all(self) -> None:
        for root, _, files in os.walk(self.raw_data_path):
            for f in files:
                f_path = os.path.join(root, f)
                f_ext = f_path.split('.')[-1]

                if f_ext in self.processing_files:
                    self.processing_files[f_ext].append(f_path)

        for f_type, files in self.processing_files.items():
            for f_path in files:
                if f_type == 'py':
                    self.__chunk_code(f_path)

                elif f_type in ['txt', 'md']:
                    self.__chunk_text(f_path)

        StorageManager.save_documents(
            self.documents,
            os.path.join(self.save_dir, 'documents.json')
        )
