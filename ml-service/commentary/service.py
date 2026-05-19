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
        Runs: {ball_data.get('runs')}
        Extra: {ball_data.get('extra_type')} {ball_data.get('extras')}
        Wicket: {ball_data.get('is_wicket')} ({ball_data.get('wicket_type')})
        Shot: {ball_data.get('shot_type')}
        Score: {ball_data.get('score_at_ball')}/{ball_data.get('wickets_at_ball')}
        """

        if not self.llm:
            return self._template_fallback(ball_data)

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an enthusiastic cricket commentator like Harsha Bhogle or Richie Benaud. Generate a short, punchy, and professional commentary for the following ball delivery. Max 2 sentences."),
            ("user", f"Ball data: {context}")
        ])

        chain = prompt | self.llm | StrOutputParser()
        try:
            return await chain.ainvoke({})
        except Exception as e:
            print(f"LLM Error: {e}")
            return self._template_fallback(ball_data)

    def _template_fallback(self, ball_data: dict) -> str:
