from fpdf import FPDF
from typing import List, Dict, Any
import os

class PDFGenerator:
    def __init__(self):
        pass

    def generate_report(self, output_path: str, qa_results: List[Dict[str, Any]]):
        """Generates a structured PDF report from verified QA results."""
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", 'B', 24)
        pdf.set_text_color(30, 30, 47)
        pdf.cell(200, 20, txt="SourceTrace Intelligence Report", ln=True, align='C')
        pdf.ln(10)
        
        for i, res in enumerate(qa_results):
            # Question Header
            pdf.set_font("Arial", 'B', 14)
            pdf.set_text_color(100, 100, 255)
            pdf.multi_cell(0, 10, txt=f"{i+1}. {res['question']}")
            
            # Answer
            pdf.set_font("Arial", '', 11)
            pdf.set_text_color(50, 50, 50)
            pdf.multi_cell(0, 8, txt=res['answer'])
            
            # Citations
            if res.get('citations'):
                pdf.ln(2)
                pdf.set_font("Arial", 'I', 9)
                pdf.set_text_color(150, 150, 150)
                pdf.cell(0, 5, txt="Sources & Evidence:", ln=True)
                for cite in res['citations']:
                    status = "✓" if cite.get('verified_deterministically') else "⚠"
                    pdf.multi_cell(0, 5, txt=f"  [{status}] {cite['source']} (p. {cite.get('page', 'N/A')}): \"{cite['quote']}\"")
            
            pdf.ln(10)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(5)

        pdf.output(output_path)
        return output_path

pdf_generator = PDFGenerator()
