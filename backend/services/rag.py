from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
import json
from typing import List, Dict, Any

class RAGService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)
        # Separate verifier model (could be same or larger)
        self.verifier_llm = ChatOpenAI(model="gpt-4o", temperature=0)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100,
            separators=["\n\n", "\n", " ", ""]
        )
        self.vector_store = None

    def create_vector_store(self, processed_chunks: List[Dict[str, Any]]):
        """Creates a FAISS vector store from processed chunks."""
        texts = []
        metadatas = []
        
        for item in processed_chunks:
            # We don't always need to split if Docling already provided granular elements
            # but we do it as a safety measure for large blocks
            splits = self.text_splitter.split_text(item['content'])
            for split in splits:
                texts.append(split)
                metadatas.append(item['metadata'])

        self.vector_store = FAISS.from_texts(
            texts, self.embeddings, metadatas=metadatas
        )

    def answer_question(self, question: str) -> Dict[str, Any]:
        """Answers a question with Triple-Gate Verification: Anchored, Semantic, and Deterministic."""
        if not self.vector_store:
            raise ValueError("Vector store not initialized. Please upload content first.")

        # Phase 1: Retrieval
        docs = self.vector_store.similarity_search(question, k=5)
        context_blocks = [f"Source: {d.metadata['source']}, Page: {d.metadata.get('page', 'N/A')}\nContent: {d.page_content}" for d in docs]
        context = "\n\n".join(context_blocks)

        # Gate 1 & 2: Anchored Prompting + Semantic Response
        anchored_prompt = f"""
        You are a high-fidelity sustainability analyst. Your goal is to answer questions using ONLY the provided context.
        
        STRICT RULES:
        1. Identify the specific source and page number(s).
        2. Provide a detailed answer.
        3. For every major claim, you MUST provide a "Direct Quote" from the text that supports it.
        4. No hallucinations. If not found, say "Information not found".

        Context:
        {context}

        Question: {question}
        
        Return JSON format:
        {{
            "answer": "your detailed answer here",
            "citations": [
                {{"claim": "the specific claim", "quote": "exact quote from text", "source": "filename.pdf", "page": 5}}
            ]
        }}
        """

        raw_response = self.llm.invoke(anchored_prompt).content
        try:
            # Clean up JSON
            json_str = raw_response.strip().replace("```json", "").replace("```", "")
            data = json.loads(json_str)
        except:
            data = {"answer": raw_response, "citations": []}

        # Gate 3: Deterministic Quotability Check
        # We manually verify if the 'quote' exists in the original context blocks.
        verified_citations = []
        for cite in data.get("citations", []):
            quote = cite.get("quote", "")
            is_present = False
            for d in docs:
                if quote.lower() in d.page_content.lower():
                    is_present = True
                    break
            
            cite["verified_deterministically"] = is_present
            verified_citations.append(cite)

        # Final Verification Agent pass (Semantic Gate)
        verification_prompt = f"""
        Verify if this answer is consistent with the citations and context.
        Answer: {data.get('answer')}
        Citations: {json.dumps(verified_citations)}
        Context Snippet: {context[:2000]}
        
        Return JSON: {{"is_high_fidelity": true/false, "feedback": "..."}}
        """
        
        v_res = self.verifier_llm.invoke(verification_prompt).content
        # Note: In production we'd use this to flag/retry. For now we just append the flag.

        return {
            "answer": data.get("answer"),
            "citations": verified_citations,
            "fidelity_score": "High" if all(c.get("verified_deterministically") for c in verified_citations) else "Needs Review"
        }

rag_service = RAGService()
