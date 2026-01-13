# SourceTrace Intelligence Platform

High-fidelity, traceable knowledge extraction and presentation generation.

## 🚀 Deployment Guide

### Prerequisites
- Python 3.10+
- Node.js 18+
- OpenAI API Key

### 🐳 Docker Deployment (Recommended)
The fastest way to run the entire stack locally:
1. `docker-compose up --build`
2. Access the frontend at `http://localhost:3000`

### ☁️ Render Deployment
This project includes a `render.yaml` blueprint. 
1. Connect your GitHub repository to Render.
2. Render will automatically detect the blueprint and provision the services.
3. Ensure you add your `OPENAI_API_KEY` to the Backend service environment variables.

### Backend Setup (Manual)
1. `cd backend`
2. `python -m venv venv`
3. `./venv/Scripts/activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
4. `pip install -r requirements.txt`
5. `cp .env.example .env` (Add your `OPENAI_API_KEY`)
6. `python main.py`

### Frontend Setup
1. `cd frontend`
2. `npm install`
3. `npm run dev`

### Project Structure
- **/backend**: FastAPI server, Docling parsing, RAG engine, and Multi-format generators.
- **/frontend**: Next.js 15 premium UI with Framer Motion and real-time feedback.

## 🛠 Features
- **Triple-Gate Verification**: Anchored, Semantic, and Deterministic Quote-Check.
- **Multi-Modal Ingestion**: PDF (Layout-aware), URLs, Video, and Raw Text.
- **Multi-Format Output**: PPTX (Template-based), PDF Reports, Social Briefings, and Newsletters.
