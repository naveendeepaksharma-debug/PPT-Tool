import fitz  # PyMuPDF
import trafilatura
import whisper
import os
from typing import List, Dict, Any
from docling.document_converter import DocumentConverter

class IngestionService:
    def __init__(self):
        self.whisper_model = None
        self.doc_converter = DocumentConverter()

    def process_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """Extracts text from PDF with structural awareness using Docling."""
        result = self.doc_converter.convert(file_path)
        doc = result.document
        
        chunks = []
        # Docling allows us to iterate through layout elements
        for element in doc.elements:
            # We filter for text-based elements or tables
            content = ""
            metadata = {
                "source": os.path.basename(file_path),
                "type": "pdf",
                "page": element.page_no if hasattr(element, 'page_no') else 1
            }

            if hasattr(element, 'text'):
                content = element.text
                metadata["element_type"] = "text"
            elif hasattr(element, 'to_markdown'):
                # Convert tables to markdown to preserve structure
                content = element.to_markdown()
                metadata["element_type"] = "table"

                # If it's a table, we might want to include the nearest header in content
                # for better RAG retrieval context
            
            if content.strip():
                chunks.append({
                    "content": content,
                    "metadata": metadata
                })
        
        return chunks

    def process_url(self, url: str) -> List[Dict[str, Any]]:
        """Scrapes text from a URL."""
        downloaded = trafilatura.fetch_url(url)
        text = trafilatura.extract(downloaded)
        if text:
            return [{
                "content": text,
                "metadata": {
                    "source": url,
                    "type": "web"
                }
            }]
        return []

    def process_video(self, file_path: str) -> List[Dict[str, Any]]:
        """Transcribes video using Whisper."""
        if not self.whisper_model:
            self.whisper_model = whisper.load_model("base")
        
        result = self.whisper_model.transcribe(file_path)
        chunks = []
        for segment in result['segments']:
            chunks.append({
                "content": segment['text'],
                "metadata": {
                    "source": os.path.basename(file_path),
                    "start_time": segment['start'],
                    "end_time": segment['end'],
                    "type": "video"
                }
            })
        return chunks

ingestion_service = IngestionService()
