from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import Optional
import os

class AICommentaryService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.llm = ChatOpenAI(model="gpt-3.5-turbo", api_key=self.api_key)
        else:
            self.llm = None

    async def generate_commentary(self, ball_data: dict) -> str:
        """Generate contextual commentary using LLM or templates as fallback."""
        
        # Context building
        context = f"""
        Match: {ball_data.get('match_title')}
        Over: {ball_data.get('over')}
        Batter: {ball_data.get('batter')}
        Bowler: {ball_data.get('bowler')}
