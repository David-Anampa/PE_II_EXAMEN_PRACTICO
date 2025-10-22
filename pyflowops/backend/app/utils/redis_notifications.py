"""
Utilidades para manejar notificaciones usando Redis directamente.
Reemplaza las funciones de PubSub con implementación HTTP.
"""
import json
import time
from typing import Dict, Any, Optional
import redis.asyncio as redis
import structlog

from app.core.config import settings

logger = structlog.get_logger(__name__)

# Cliente Redis global
_redis_client: Optional[redis.Redis] = None

async def get_redis_client() -> redis.Redis:
    """Obtener cliente Redis singleton."""
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )
    return _redis_client

async def publish_plan_update(plan_id: str, data: Dict[str, Any]):
    """Publicar actualización de plan usando Redis."""
    try:
        redis_conn = await get_redis_client()
        
        message = {
            "type": "plan_update",
            "plan_id": plan_id,
            "data": data,
            "timestamp": time.time()
        }
        
        channel = f"plan_updates_{plan_id}"
        message_json = json.dumps(message)
        
        await redis_conn.publish(channel, message_json)
        logger.debug(f"Plan update published to {channel}", plan_id=plan_id)
        
    except Exception as e:
        logger.error(f"Error publishing plan update: {e}", plan_id=plan_id)

async def publish_invitation(user_id: str, data: Dict[str, Any]):
    """Publicar invitación usando Redis."""
    try:
        redis_conn = await get_redis_client()
        
        message = {
            "type": "invitation",
            "user_id": user_id,
            "data": data,
            "timestamp": time.time()
        }
        
        channel = "invitations"
        message_json = json.dumps(message)
        
        await redis_conn.publish(channel, message_json)
        logger.debug(f"Invitation published to {channel}", user_id=user_id)
        
    except Exception as e:
        logger.error(f"Error publishing invitation: {e}", user_id=user_id)

async def publish_progress(plan_id: str, data: Dict[str, Any]):
    """Publicar progreso usando Redis."""
    try:
        redis_conn = await get_redis_client()
        
        message = {
            "type": "progress_update",
            "plan_id": plan_id,
            "data": data,
            "timestamp": time.time()
        }
        
        channel = f"progress_{plan_id}"
        message_json = json.dumps(message)
        
        await redis_conn.publish(channel, message_json)
        logger.debug(f"Progress update published to {channel}", plan_id=plan_id)
        
    except Exception as e:
        logger.error(f"Error publishing progress: {e}", plan_id=plan_id)

# Funciones síncronas para compatibilidad con el código existente
def sync_publish_plan_update(plan_id: str, data: Dict[str, Any]):
    """Versión síncrona de publish_plan_update."""
    import asyncio
    try:
        # Crear una nueva tarea asíncrona
        asyncio.create_task(publish_plan_update(plan_id, data))
    except Exception as e:
        logger.error(f"Error creating async task for plan update: {e}", plan_id=plan_id)

def sync_publish_invitation(user_id: str, data: Dict[str, Any]):
    """Versión síncrona de publish_invitation."""
    import asyncio
    try:
        # Crear una nueva tarea asíncrona
        asyncio.create_task(publish_invitation(user_id, data))
    except Exception as e:
        logger.error(f"Error creating async task for invitation: {e}", user_id=user_id)

def sync_publish_progress(plan_id: str, data: Dict[str, Any]):
    """Versión síncrona de publish_progress."""
    import asyncio
    try:
        # Crear una nueva tarea asíncrona
        asyncio.create_task(publish_progress(plan_id, data))
    except Exception as e:
        logger.error(f"Error creating async task for progress: {e}", plan_id=plan_id)