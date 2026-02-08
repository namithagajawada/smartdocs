"""
Document Ingestion Pipeline
Orchestrates the complete document processing workflow
"""

import logging
from typing import List, Dict
from utils.pdf_processor import PDFProcessor
from utils.text_cleaner import TextCleaner
from utils.text_chunker import TextChunker
from utils.embeddings import EmbeddingGenerator
from utils.vector_db import VectorDatabase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentIngestion:
    def __init__(self, vector_db: VectorDatabase, embedding_gen: EmbeddingGenerator):
        self.vector_db = vector_db
        self.embedding_gen = embedding_gen
        self.pdf_processor = PDFProcessor()
        self.text_cleaner = TextCleaner()
        self.text_chunker = TextChunker(chunk_size=1000, chunk_overlap=200)

        self.current_stage = None
        self.processed_files = []
        self.failed_files = []

    def process_single_document(self, file_path: str, filename: str) -> Dict:
        logger.info(f"Starting processing for: {filename}")

        result = {
            "filename": filename,
            "success": False
        }

        try:
            # 1️⃣ Validate PDF
            self.current_stage = "validation"
            is_valid, error = self.pdf_processor.validate_pdf(file_path)
            if not is_valid:
                raise Exception(error)

            # 2️⃣ Extract text
            self.current_stage = "extraction"
            extraction = self.pdf_processor.extract_text(file_path, filename)
            if not extraction["success"]:
                raise Exception(extraction["error"])

            text_by_page = extraction["text_by_page"]

            # 3️⃣ Clean text
            self.current_stage = "cleaning"
            cleaned_pages = {}

            for page, text in text_by_page.items():
                if text and text.strip():
                    cleaned_pages[page] = text
            logger.info(f"Pages after cleaning: {len(cleaned_pages)}")

            # 4️⃣ Chunk text
            self.current_stage = "chunking"
            chunks = self.text_chunker.create_chunks_from_pages(
                cleaned_pages,
                source_file=filename,
                method="tokens"
            )

            if not chunks:
                raise Exception("No chunks created")
            logger.info(f"Pages after cleaning: {len(cleaned_pages)}")

            # 5️⃣ Generate embeddings (🔥 FIX)
            self.current_stage = "embedding"
            texts = [c["text"] for c in chunks]
            embeddings = self.embedding_gen.generate_embeddings(texts)

            embeddings_data = []
            for i, chunk in enumerate(chunks):
                embeddings_data.append({
                    "id": f"{filename}_{i}",   # 🔥 UNIQUE ID
                    "text": chunk["text"],
                    "embedding": embeddings[i],
                    "metadata": {
                        "source_file": filename,
                        "page_number": chunk.get("page_number"),
                        "chunk_index": i
                    }
                })

            # 6️⃣ Store in vector DB
            self.current_stage = "storage"
            stored = self.vector_db.add_documents(embeddings_data)
            if not stored:
                raise Exception("Failed to store embeddings")

            result["success"] = True
            result["chunks"] = len(chunks)
            result["embeddings"] = len(embeddings_data)

            self.processed_files.append(filename)
            logger.info(f"Successfully processed {filename}")

        except Exception as e:
            logger.error(f"Failed processing {filename}: {str(e)}")
            result["error"] = str(e)
            result["failed_stage"] = self.current_stage
            self.failed_files.append(filename)

        return result

    def process_multiple_documents(self, files: List[tuple]) -> Dict:
        logger.info(f"Processing {len(files)} documents")

        results = {
            "total_files": len(files),
            "successful": 0,
            "failed": 0,
            "file_results": []
        }

        for file_path, filename in files:
            res = self.process_single_document(file_path, filename)
            results["file_results"].append(res)

            if res["success"]:
                results["successful"] += 1
            else:
                results["failed"] += 1

        return results
