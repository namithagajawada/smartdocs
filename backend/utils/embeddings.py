"""
Embedding Generator Module
Handles OpenAI embedding generation
"""

import logging
from typing import List
import os
from openai import OpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "text-embedding-3-small"

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts
        """
        embeddings = []

        for text in texts:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            embeddings.append(response.data[0].embedding)

        logger.info(f"Generated {len(embeddings)} embeddings")
        return embeddings

    def verify_embeddings(self, embeddings_data: List[dict]) -> bool:
        """
        Verify embeddings are present and valid
        """
        if not embeddings_data:
            return False

        for item in embeddings_data:
            if "embedding" not in item or not item["embedding"]:
                return False

        return True
