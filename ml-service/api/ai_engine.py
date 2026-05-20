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
        Win Prob Team 1: {match_state.get('team1_win_prob')}
        Win Prob Team 2: {match_state.get('team2_win_prob')}
        Events in Last Over: {last_over_events}
        """

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a senior cricket data scientist. Analyze the provided over data and match state. Generate a one-sentence high-impact insight regarding the shift in momentum or win probability. Be specific and data-driven."),
            ("user", f"Match State: {context}")
        ])

        chain = prompt | self.llm | StrOutputParser()
        try:
            return await chain.ainvoke({})
        except Exception:
            return "Momentum shift detected in the last over."

class FantasyCricketAI:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.llm = ChatOpenAI(model="gpt-4", api_key=self.api_key)
        else:
            self.llm = None

    async def suggest_picks(self, players_performance: List[dict]) -> Dict:
        """Recommend captain, safe picks, and differential picks for fantasy."""
        if not self.llm: return {"error": "AI unavailable"}

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a Fantasy Cricket expert. Based on the live performance data of players, suggest: 1. Best Captain, 2. Safest Picks, 3. Differential (Risky) Picks. Return a structured JSON response."),
            ("user", f"Player Stats: {players_performance}")
        ])
        
        # Simplified for brevity - in production would use PydanticOutputParser
        try:
            res = await self.llm.ainvoke(prompt.format())
            return {"insight": res.content}
        except Exception:
            return {"insight": "Focus on top-order batsmen and death bowlers."}

insights_engine = MatchInsightsEngine()
fantasy_ai = FantasyCricketAI()
