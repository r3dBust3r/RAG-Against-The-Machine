import re


class Tokenizer:
    def __init__(self) -> None:
        pass

    def tokenize(self, content: str) -> list[str]:
        tokens = re.split(
            r"[\s~!@#$%^&*()\\=+\[\]{}:;\",.<>?/`_-]",
            content.lower()
        )
        tokens = [t for t in tokens if t]
        return tokens
