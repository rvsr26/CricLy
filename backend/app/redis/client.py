import json
import logging
import redis.asyncio as aioredis
from typing import Optional, Any, Dict, List
from app.core.config import settings

logger = logging.getLogger(__name__)

_redis_client: Optional[aioredis.Redis] = None
_in_memory_store: Dict[str, Any] = {}
_in_memory_lists: Dict[str, List[str]] = {}


async def get_redis() -> Optional[aioredis.Redis]:
    global _redis_client
    if _redis_client is None:
        try:
            client = aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                socket_timeout=1.0,
                socket_connect_timeout=1.0,
            )
            await client.ping()
            _redis_client = client
            logger.info("Connected to Redis server.")
        except Exception as e:
            logger.warning(f"Redis server unavailable ({e}). Using in-memory fallback cache.")
            _redis_client = None
    return _redis_client


async def close_redis():
    global _redis_client
    if _redis_client:
        try:
            await _redis_client.close()
        except Exception:
            pass
        _redis_client = None


class RedisCache:
    """High-level Redis cache layer with graceful in-memory fallback for local dev."""

    MATCH_STATE_PREFIX = "match:state:"
    MATCH_LIVE_PREFIX = "match:live:"
    PLAYER_STATS_PREFIX = "player:stats:"
    OVER_SUMMARY_PREFIX = "match:over:"

    def __init__(self, redis: Optional[aioredis.Redis] = None):
        self.redis = redis

    async def _safe_exec(self, redis_coro, fallback_fn):
        if self.redis:
            try:
                return await redis_coro
            except Exception as e:
                logger.debug(f"Redis call failed, reverting to in-memory fallback: {e}")
                self.redis = None
        return fallback_fn()

    async def set_match_state(self, match_id: str, state: dict, ttl: int = 86400):
        key = f"{self.MATCH_STATE_PREFIX}{match_id}"
        json_str = json.dumps(state)
        
        def _fallback():
            _in_memory_store[key] = json_str

        if self.redis:
            try:
                await self.redis.setex(key, ttl, json_str)
                return
            except Exception:
                self.redis = None
        _fallback()

    async def get_match_state(self, match_id: str) -> Optional[dict]:
        key = f"{self.MATCH_STATE_PREFIX}{match_id}"

        def _fallback():
            data = _in_memory_store.get(key)
            return json.loads(data) if data else None

        if self.redis:
            try:
                data = await self.redis.get(key)
                return json.loads(data) if data else None
            except Exception:
                self.redis = None
        return _fallback()

    async def update_match_field(self, match_id: str, field: str, value: Any):
        state = await self.get_match_state(match_id) or {}
        state[field] = value
        await self.set_match_state(match_id, state)

    async def set_live_players(self, match_id: str, players: dict, ttl: int = 86400):
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:players"
        json_str = json.dumps(players)

        if self.redis:
            try:
                await self.redis.setex(key, ttl, json_str)
                return
            except Exception:
                self.redis = None
        _in_memory_store[key] = json_str

    async def get_live_players(self, match_id: str) -> Optional[dict]:
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:players"

        if self.redis:
            try:
                data = await self.redis.get(key)
                return json.loads(data) if data else None
            except Exception:
                self.redis = None
        data = _in_memory_store.get(key)
        return json.loads(data) if data else None

    async def push_to_over_summary(self, match_id: str, innings: int, over: int, ball_desc: str):
        key = f"{self.OVER_SUMMARY_PREFIX}{match_id}:{innings}:{over}"

        if self.redis:
            try:
                await self.redis.rpush(key, ball_desc)
                await self.redis.expire(key, 86400)
                return
            except Exception:
                self.redis = None
        if key not in _in_memory_lists:
            _in_memory_lists[key] = []
        _in_memory_lists[key].append(ball_desc)

    async def get_over_summary(self, match_id: str, innings: int, over: int) -> list:
        key = f"{self.OVER_SUMMARY_PREFIX}{match_id}:{innings}:{over}"

        if self.redis:
            try:
                return await self.redis.lrange(key, 0, -1)
            except Exception:
                self.redis = None
        return _in_memory_lists.get(key, [])

    async def set_win_probability(self, match_id: str, team1_prob: float, team2_prob: float):
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:winprob"
        data = {"team1": team1_prob, "team2": team2_prob}
        json_str = json.dumps(data)

        if self.redis:
            try:
                await self.redis.setex(key, 86400, json_str)
                return
            except Exception:
                self.redis = None
        _in_memory_store[key] = json_str

    async def get_win_probability(self, match_id: str) -> Optional[dict]:
        key = f"{self.MATCH_LIVE_PREFIX}{match_id}:winprob"

        if self.redis:
            try:
                data = await self.redis.get(key)
                return json.loads(data) if data else None
            except Exception:
                self.redis = None
        data = _in_memory_store.get(key)
        return json.loads(data) if data else None

    async def publish(self, channel: str, message: dict):
        if self.redis:
            try:
                await self.redis.publish(channel, json.dumps(message))
            except Exception:
                self.redis = None

    async def delete_match_state(self, match_id: str):
        if self.redis:
            try:
                keys = await self.redis.keys(f"match:*:{match_id}*")
                keys += await self.redis.keys(f"*{match_id}*")
                if keys:
                    await self.redis.delete(*keys)
            except Exception:
                self.redis = None
        # Clean in-memory keys
        for k in list(_in_memory_store.keys()):
            if match_id in k:
                del _in_memory_store[k]
        for k in list(_in_memory_lists.keys()):
            if match_id in k:
                del _in_memory_lists[k]


async def get_redis_cache() -> RedisCache:
    redis = await get_redis()
    return RedisCache(redis)
