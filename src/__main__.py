from pydantic import BaseModel
import json
import os


class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int


class Chunker:
    def __init__(self, chunk_size):
        self.chunk_size = chunk_size
        self.chunks = []


    def __chunk_text(self, f_path):
        start = 0

        try:
            with open(f_path, 'r') as f:
                f_content = f.read()

                chunk = f_content[start: start + self.chunk_size]

                while chunk:
                    self.chunks.append(
                        MinimalSource(
                        file_path=f_path,
                        first_character_index=start,
                        last_character_index=start + len(chunk),
                        )
                    )

                    start += self.chunk_size

                    chunk = f_content[start: start + self.chunk_size]

        except Exception as e:
            raise ValueError(f'coudn\'t chunk {f_path}: {e}')


    def __chunk_code(self, f_path):
        ...


    def chunk_all(self):
        for root, _, files in os.walk('data/raw/'):
            for f in files:
                f_path = os.path.join(root, f)
                e_ext = f_path.split('.')[-1]

                if e_ext == 'py':
                    self.__chunk_code(f_path)

                elif e_ext in ['txt', 'md']:
                    self.__chunk_text(f_path)


        json_chunks = [c.model_dump() for c in self.chunks]

        os.makedirs('data/processed', exist_ok=True)

        with open('data/processed/chunks.json', 'w') as f:
            json.dump(json_chunks, f, indent=4)




def main():
    chunker = Chunker(2000)
    chunker.chunk_all()


if __name__ == '__main__':
    main()
