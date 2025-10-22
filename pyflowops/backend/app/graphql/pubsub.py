"""
Sistema de PubSub para GraphQL Subscriptions usando Redis.
"""
import json
import asyncio
from typing import Any, Dict, Optional, AsyncGenerator
import redis.asyncio as redis
from app.core.config import settings
import structlog

logger = structlog.get_logger(__name__)

class PubSub:
    """
    Sistema de publicación/suscripción usando Redis para GraphQL subscriptions.
    """
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.pubsub: Optional[redis.client.PubSub] = None
    
    async def connect(self):
        """Conectar a Redis."""
        try:
            self.redis_client = redis.from_url(
                settings.REDIS_URL if hasattr(settings, 'REDIS_URL') else "redis://redis:6379/0",
                decode_responses=True
            )
            await self.redis_client.ping()
            logger.info("Conectado a Redis para PubSub")
        except Exception as e:
            logger.error(f"Error conectando a Redis: {e}")
            raise
    
    async def disconnect(self):
        """Desconectar de Redis."""
        if self.pubsub:
            await self.pubsub.close()
        if self.redis_client:
            await self.redis_client.close()
        logger.info("Desconectado de Redis PubSub")
    
    async def publish(self, channel: str, message: Dict[str, Any]):
        """Publicar un mensaje en un canal."""
        if not self.redis_client:
            await self.connect()
        
        try:
            message_json = json.dumps(message)
            await self.redis_client.publish(channel, message_json)
            logger.debug(f"Mensaje publicado en canal {channel}: {message}")
        except Exception as e:
            logger.error(f"Error publicando mensaje: {e}")
            raise
    
    async def subscribe(self, channel: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Suscribirse a un canal y generar mensajes."""
        if not self.redis_client:
            await self.connect()
        
        try:
            self.pubsub = self.redis_client.pubsub()
            await self.pubsub.subscribe(channel)
            logger.info(f"Suscrito al canal: {channel}")
            
            async for message in self.pubsub.listen():
                if message["type"] == "message":
                    try:
                        data = json.loads(message["data"])
                        yield data
                    except json.JSONDecodeError as e:
                        logger.error(f"Error decodificando mensaje JSON: {e}")
                        continue
        except Exception as e:
            logger.error(f"Error en suscripción: {e}")
            raise

# Instancia global de PubSub
pubsub_instance = PubSub()

# Funciones de conveniencia para publicar eventos específicos
async def publish_plan_update(plan_id: str, action: str, data: Dict[str, Any]):
    """Publicar actualización de plan."""
    message = {
        "type": "plan_update",
        "plan_id": plan_id,
        "action": action,
        "data": data,
        "timestamp": asyncio.get_event_loop().time()
    }
    await pubsub_instance.publish(f"plan_updates_{plan_id}", message)

async def publish_invitation(invitation_data: Dict[str, Any]):
    """Publicar invitación."""
    message = {
        "type": "invitation",
        "data": invitation_data,
        "timestamp": asyncio.get_event_loop().time()
    }
    await pubsub_instance.publish("invitations", message)

async def publish_progress(task_id: str, progress_data: Dict[str, Any]):
    """Publicar progreso de tarea."""
    message = {
        "type": "progress_update",
        "task_id": task_id,
        "data": progress_data,
        "timestamp": asyncio.get_event_loop().time()
    }
    await pubsub_instance.publish(f"progress_{task_id}", message)

# Función para suscribirse a actualizaciones de plan
async def subscribe_to_plan_updates(plan_id: str) -> AsyncGenerator[Dict[str, Any], None]:
    """Suscribirse a actualizaciones de un plan específico."""
    async for message in pubsub_instance.subscribe(f"plan_updates_{plan_id}"):
        yield message

# Función para suscribirse a invitaciones
async def subscribe_to_invitations() -> AsyncGenerator[Dict[str, Any], None]:
    """Suscribirse a invitaciones."""
    async for message in pubsub_instance.subscribe("invitations"):
        yield message

# Función para suscribirse a progreso
async def subscribe_to_progress(task_id: str) -> AsyncGenerator[Dict[str, Any], None]:
    """Suscribirse a progreso de una tarea específica."""
    async for message in pubsub_instance.subscribe(f"progress_{task_id}"):
        yield message