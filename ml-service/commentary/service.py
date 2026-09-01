import random
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import Optional
import os


class AICommentaryService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key and self.api_key.startswith("sk-"):
            self.llm = ChatOpenAI(model="gpt-3.5-turbo", api_key=self.api_key)
        else:
            self.llm = None

    async def generate_commentary(self, ball_data: dict) -> str:
        """Generate contextual commentary using LLM or dynamic template as fallback."""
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
        except Exception:
            return self._template_fallback(ball_data)

    def _template_fallback(self, ball_data: dict) -> str:
        batter = ball_data.get('batter', 'The batter')
        bowler = ball_data.get('bowler', 'The bowler')
        runs = ball_data.get('runs', 0)
        shot = ball_data.get('shot_type') or 'shot'
        w_type = ball_data.get('wicket_type')

        if ball_data.get('is_wicket'):
            wicket_phrases = [
                f"OUT! {batter} is gone ({w_type or 'bowled'})! {bowler} breaks the partnership with a beauty!",
                f"WICKET! Big breakthrough for {bowler}! {batter} has to walk back to the pavilion.",
                f"GONE! {batter} misjudges it completely and {bowler} gets the vital breakthrough!"
            ]
            return random.choice(wicket_phrases)

        if runs == 6:
            six_phrases = [
                f"SIX! {batter} launches {bowler} high over deep mid-wicket for a maximum!",
                f"MASSIVE SIX! Pure timing from {batter}, sending it deep into the crowd!",
                f"THAT IS HUGE! {batter} steps out and connects cleanly with a sensational hit for six!"
            ]
            return random.choice(six_phrases)

        if runs == 4:
            four_phrases = [
                f"FOUR! Beautifully timed {shot} by {batter}, speeding away through the field!",
                f"BOUNDARY! {batter} finds the gap masterfully against {bowler}. Pure class!",
                f"FOUR MORE! {batter} capitalizes on the width and executes a flawless {shot}!"
            ]
            return random.choice(four_phrases)

        if ball_data.get('extra_type') == 'wide':
            return f"Wide ball! {bowler} strays outside the line, extra run added."

        if ball_data.get('extra_type') == 'no_ball':
            return f"NO BALL! {bowler} oversteps the line! Free hit coming up for {batter}."

        if runs == 0:
            dot_phrases = [
                f"No run. Good tight line by {bowler}, defended safely by {batter}.",
                f"Dot ball. {batter} attempts a {shot} but can't pierce the inner ring.",
                f"Well bowled! {bowler} keeps it tight, dot ball to finish the sequence."
            ]
            return random.choice(dot_phrases)

        if runs == 1:
            return f"Single taken. {batter} taps it into the gap off {bowler} and rotates the strike."

        return f"{runs} runs! {batter} works it away into the deep off {bowler}."


commentary_service = AICommentaryService()
