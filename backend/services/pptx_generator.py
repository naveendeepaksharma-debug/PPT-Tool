from pptx import Presentation
import os
from typing import List, Dict, Any

class PPTXGenerator:
    def __init__(self):
        pass

    def generate_presentation(self, template_path: str, output_path: str, qa_results: List[Dict[str, Any]]):
        """Fills a PPTX template with QA results based on placeholders."""
        prs = Presentation(template_path)
        
        for slide in prs.slides:
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        self._replace_placeholders(run, qa_results)
        
        prs.save(output_path)
        return output_path

    def _replace_placeholders(self, run, qa_results):
        """Helper to find and replace {{QUESTION_N}} and {{QUESTION_N_CITE}}."""
        text = run.text
        
        for i, qa in enumerate(qa_results):
            q_idx = i + 1
            placeholder_q = f"{{{{QUESTION_{q_idx}}}}}"
            placeholder_c = f"{{{{QUESTION_{q_idx}_CITE}}}}}"
            
            if placeholder_q in text:
                text = text.replace(placeholder_q, qa['answer'])
            if placeholder_c in text:
                # Format citations as a concise string
                citation_text = self._format_citations(qa['sources'])
                text = text.replace(placeholder_c, citation_text)
        
        run.text = text

    def _format_citations(self, sources: List[Dict[str, Any]]) -> str:
        """Formats source metadata into a readable citation string."""
        formatted = []
        seen = set()
        for src in sources:
            source_name = src.get('source', 'Unknown')
            page = src.get('page')
            timestamp = src.get('start_time')
            
            cite = source_name
            if page:
                cite += f" (p. {page})"
            elif timestamp:
                cite += f" ({int(timestamp)}s)"
            
            if cite not in seen:
                formatted.append(cite)
                seen.add(cite)
        
        return "Sources: " + ", ".join(formatted) if formatted else ""

pptx_generator = PPTXGenerator()
