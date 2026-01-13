import shutil
import os
import uuid
import json
import logging
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("SourceTrace")

from services.ingestion import ingestion_service
from services.rag import rag_service
from services.pptx_generator import pptx_generator
from services.pdf_generator import pdf_generator
from services.formatter import format_service

app = FastAPI(title="SourceTrace PPT Generator API")

# Temporary storage for uploaded files and vector store session
UPLOAD_DIR = "temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "SourceTrace PPT Generator API is running"}

@app.post("/upload")
async def upload_content(
    files: Optional[List[UploadFile]] = File(None),
    urls: Optional[List[str]] = Form(None),
    raw_text: Optional[str] = Form(None)
):
    """Ingests multi-modal content and initializes the RAG vector store."""
    all_chunks = []
    logger.info(f"Received upload request: {len(files) if files else 0} files, {len(urls) if urls else 0} URLs")
    
    try:
        if files:
            for file in files:
                logger.info(f"Processing local file: {file.filename}")
                file_path = os.path.join(UPLOAD_DIR, file.filename)
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                
                if file.filename.endswith(".pdf"):
                    all_chunks.extend(ingestion_service.process_pdf(file_path))
                elif file.filename.endswith((".mp4", ".wav", ".mp3", ".mov", ".avi")):
                    all_chunks.extend(ingestion_service.process_video(file_path))

        if urls:
            for url in urls:
                if url.strip():
                    logger.info(f"Processing URL: {url}")
                    all_chunks.extend(ingestion_service.process_url(url))

        if raw_text and raw_text.strip():
            logger.info("Processing raw text input")
            all_chunks.append({
                "content": raw_text,
                "metadata": {"source": "User Paste", "type": "text", "page": 1}
            })

        if not all_chunks:
            logger.warning("Upload failed: No valid content chunks extracted")
            raise HTTPException(status_code=400, detail="No valid content provided or extraction failed.")

        # Initialize RAG session with these chunks
        logger.info(f"Initializing Vector Store with {len(all_chunks)} chunks")
        rag_service.create_vector_store(all_chunks)
        
        return {"status": "success", "chunk_count": len(all_chunks)}
    except Exception as e:
        logger.exception("Error during content ingestion")
        raise HTTPException(status_code=500, detail=f"Ingestion Error: {str(e)}")

@app.post("/draft-answers")
async def draft_answers(
    questions: List[str] = Form(...)
):
    """Gate 1 & 2: Generate draft answers with citations for user review."""
    logger.info(f"Received draft request for {len(questions)} questions")
    try:
        results = []
        for q in questions:
            logger.info(f"Drafting answer for question: {q}")
            res = rag_service.answer_question(q)
            results.append({
                "question": q,
                "answer": res["answer"],
                "citations": res["citations"],
                "fidelity": res["fidelity_score"]
            })
        return {"status": "success", "results": results}
    except Exception as e:
        logger.exception("Error during draft generation")
        raise HTTPException(status_code=500, detail=f"Drafting Error: {str(e)}")

@app.post("/finalize-output")
async def finalize_output(
    answers: str = Form(...),  # JSON string of List[Dict]
    template: Optional[UploadFile] = File(None),
    output_format: str = Form("pptx")
):
    """Gate 3: Generate the final output in the requested format."""
    logger.info(f"Received finalize request for format: {output_format}")
    try:
        qa_results = json.loads(answers)
        template_id = str(uuid.uuid4())
        
        if output_format == "pptx":
            if not template:
                logger.warning("Finalization failed: Missing PPTX template")
                raise HTTPException(status_code=400, detail="PPTX format requires a template.")
            
            logger.info("Generating PPTX output")
            template_path = os.path.join(UPLOAD_DIR, f"template_{template_id}.pptx")
            with open(template_path, "wb") as buffer:
                shutil.copyfileobj(template.file, buffer)

            formatted_results = []
            for res in qa_results:
                formatted_results.append({
                    "answer": res["answer"],
                    "sources": [{"source": c["source"], "page": c.get("page")} for c in res.get("citations", [])]
                })

            output_path = os.path.join(UPLOAD_DIR, f"output_{template_id}.pptx")
            pptx_generator.generate_presentation(template_path, output_path, formatted_results)
            return FileResponse(output_path, media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation", filename="Verified_Presentation.pptx")

        elif output_format == "pdf":
            logger.info("Generating PDF report")
            output_path = os.path.join(UPLOAD_DIR, f"output_{template_id}.pdf")
            pdf_generator.generate_report(output_path, qa_results)
            return FileResponse(output_path, media_type="application/pdf", filename="Verified_Report.pdf")

        elif output_format == "social":
            logger.info("Generating Social Media briefing")
            content = format_service.reformat_for_social(qa_results)
            output_path = os.path.join(UPLOAD_DIR, f"output_{template_id}.txt")
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            return FileResponse(output_path, media_type="text/plain", filename="Verified_Social_Post.txt")

        elif output_format == "newsletter":
            logger.info("Generating Newsletter draft")
            content = format_service.reformat_for_newsletter(qa_results)
            output_path = os.path.join(UPLOAD_DIR, f"output_{template_id}.md")
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            return FileResponse(output_path, media_type="text/markdown", filename="Verified_Newsletter.md")

        else:
            logger.error(f"Unsupported output format requested: {output_format}")
            raise HTTPException(status_code=400, detail=f"Unsupported format: {output_format}")

    except Exception as e:
        logger.exception(f"Error during finalization for format {output_format}")
        raise HTTPException(status_code=500, detail=f"Finalization Error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
