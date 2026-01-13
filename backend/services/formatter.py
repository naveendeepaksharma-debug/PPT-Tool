from langchain_openai import ChatOpenAI
from typing import List, Dict, Any
import json

class FormatService:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.7)

    def reformat_for_social(self, qa_results: List[Dict[str, Any]], platform: str = "LinkedIn") -> str:
        """Reformats verified QA results into a compelling social media post."""
        content = "\n\n".join([f"Q: {res['question']}\nA: {res['answer']}" for res in qa_results])
        
        prompt = f"""
        You are a world-class social media strategist. 
        Transform the following verified intelligence into a high-engagement {platform} post.
        
        RULES:
        1. Use a "Hook, Value, CTA" structure.
        2. Keep it professional but punchy.
        3. Use emojis strategically.
        4. Include relevant hashtags.
        5. DO NOT hallucinate. Use only the provided information.
        
        Verified Data:
        {content}
        
        Return the post text:
        """
        
        response = self.llm.invoke(prompt).content
        return response

    def reformat_for_newsletter(self, qa_results: List[Dict[str, Any]]) -> str:
        """Reformats verified QA results into a structured newsletter."""
        content = "\n\n".join([f"## {res['question']}\n{res['answer']}" for res in qa_results])
        
        prompt = f"""
        You are a lead editor for a top-tier industry newsletter.
        Synthesize the following verified intelligence into a "Weekly Briefing" format.
        
        STRUCTURE:
        1. Catchy Subject Line.
        2. Executive Summary.
        3. Deep Dive (using the QA data).
        4. Key Takeaways.
        
        Verified Data:
        {content}
        
        Return the Markdown formatted newsletter:
        """
        
        response = self.llm.invoke(prompt).content
        return response

format_service = FormatService()
