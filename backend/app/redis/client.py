import json
import redis.asyncio as aioredis
from typing import Optional, Any
from app.core.config import settings

_redis_client: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def close_redis():
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


class RedisCache:
    """High-level Redis cache layer for live match state."""

    MATCH_STATE_PREFIX = "match:state:"
    MATCH_LIVE_PREFIX = "match:live:"
    PLAYER_STATS_PREFIX = "player:stats:"
    OVER_SUMMARY_PREFIX = "match:over:"

    def __init__(self, redis: aioredis.Redis):
        self.redis = redis

    async def set_match_state(self, match_id: str, state: dict, ttl: int = 86400):
        key = f"{self.MATCH_STATE_PREFIX}{match_id}"
        await self.redis.setex(key, ttl, json.dumps(state))

    async def get_match_state(self, match_id: str) -> Optional[dict]:
        key = f"{self.MATCH_STATE_PREFIX}{match_id}"
        data = await self.redis.get(key)
        return json.loads(data) if data else None

    async def update_match_field(self, match_id: str, field: str, value: Any):
        state = await self.get_match_state(match_id) or {}
        state[field] = value
        await self.set_match_state(match_id, state)

    async def set_live_players(self, match_id: str, players: dict, ttl: int = 86400):
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:players"
        await self.redis.setex(key, ttl, json.dumps(players))

    async def get_live_players(self, match_id: str) -> Optional[dict]:
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:players"
        data = await self.redis.get(key)
        return json.loads(data) if data else None

    async def push_to_over_summary(self, match_id: str, innings: int, over: int, ball_desc: str):
        key = f"{self.OVER_SUMMARY_PREFIX}{match_id}:{innings}:{over}"
        await self.redis.rpush(key, ball_desc)
        await self.redis.expire(key, 86400)

    async def get_over_summary(self, match_id: str, innings: int, over: int) -> list:
        key = f"{self.OVER_SUMMARY_PREFIX}{match_id}:{innings}:{over}"
        return await self.redis.lrange(key, 0, -1)

    async def set_win_probability(self, match_id: str, team1_prob: float, team2_prob: float):
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:winprob"
        data = {"team1": team1_prob, "team2": team2_prob}
        await self.redis.setex(key, 86400, json.dumps(data))

    async def get_win_probability(self, match_id: str) -> Optional[dict]:
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:winprob"
        data = await self.redis.get(key)
        return json.loads(data) if data else None

    async def publish(self, channel: str, message: dict):
        await self.redis.publish(channel, json.dumps(message))

    async def delete_match_state(self, match_id: str):
        keys = await self.redis.keys(f"match:*:{match_id}*")
        keys += await self.redis.keys(f"*{match_id}*")
        if keys:
            await self.redis.delete(*keys)


async def get_redis_cache() -> RedisCache:
    redis = await get_redis()
    return RedisCache(redis)

# add test suite coverage details for client.py (2026-05-13 18:04:39 +0530)
