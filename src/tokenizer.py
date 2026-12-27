from typing import List
import re


class Tokenizer:
    def tokenize(self, content: str) -> List[str]:

        # Extract compound words
        compound_words = re.findall(
            r"\b[a-zA-Z0-9]+[_-][a-zA-Z0-9]+\b"
            r"|\b[a-z]+[A-Z][a-zA-Z0-9]*\b",
            content
        )

        # Split original content
        tokens = re.findall(r"[a-zA-Z0-9]+", content.lower())

        # Add compound words in lowercase
        tokens.extend(word.lower() for word in compound_words)

        return tokens
