from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import List, Dict
import os

class MatchInsightsEngine:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.llm = ChatOpenAI(model="gpt-4", api_key=self.api_key)
        else:
            self.llm = None

    async def generate_over_insight(self, match_state: dict, last_over_events: List[dict]) -> str:
        """Analyze the impact of the last over on the match win probability."""
        if not self.llm: return "AI Insights unavailable."

        context = f"""
        Match: {match_state.get('match_id')}
        Current Score: {match_state.get('score')}/{match_state.get('wickets')}
        Overs: {match_state.get('overs')}
