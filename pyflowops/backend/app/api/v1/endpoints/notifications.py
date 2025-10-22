"""
Endpoints HTTP para notificaciones en tiempo real usando Redis.
Reemplaza las funciones de WebSocket con polling HTTP.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import redis.asyncio as redis
import json
import structlog

from app.core.config import settings
from app.db.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.services.plan_service import PlanService
from app.models.plan_model import User

logger = structlog.get_logger(__name__)

router = APIRouter()

# Cliente Redis para notificaciones
redis_client: Optional[redis.Redis] = None

async def get_redis_client():
    """Obtener cliente Redis."""
    global redis_client
    if redis_client is None:
        redis_client = redis.from_url(
            settings.REDIS_URL if hasattr(settings, 'REDIS_URL') else "redis://redis:6379/0",
            decode_responses=True
        )
    return redis_client

@router.get("/notifications/poll")
async def poll_notifications(
    plan_id: Optional[int] = Query(None, description="ID del plan para filtrar notificaciones"),
    last_timestamp: Optional[float] = Query(None, description="Timestamp de la última notificación recibida"),
    timeout: int = Query(30, description="Timeout en segundos para long polling"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint de polling para obtener notificaciones en tiempo real.
    Usa long polling para simular comportamiento de WebSocket.
    """
    try:
        redis_conn = await get_redis_client()
        
        # Canales a los que suscribirse
        channels = []
        if plan_id:
            channels.append(f"plan_updates_{plan_id}")
            channels.append(f"progress_{plan_id}")
        else:
            # Obtener todos los planes del usuario
            user_plans = PlanService.get_user_plans(db, current_user.id)
            for plan in user_plans:
                channels.append(f"plan_updates_{plan.id}")
                channels.append(f"progress_{plan.id}")
        
        channels.append("invitations")
        
        # Implementar long polling
        notifications = []
        
        # Primero, obtener notificaciones pendientes de la base de datos
        db_notifications = PlanService.get_user_notifications(db, current_user.id)
        for notif in db_notifications:
            if last_timestamp is None or notif.created_at.timestamp() > last_timestamp:
                notifications.append({
                    "id": str(notif.id),
                    "type": notif.type,
                    "message": notif.message,
                    "plan_id": str(notif.related_plan_id) if notif.related_plan_id else None,
                    "timestamp": notif.created_at.timestamp(),
                    "source": "database"
                })
        
        # Si hay notificaciones pendientes, devolverlas inmediatamente
        if notifications:
            return {
                "notifications": notifications,
                "timestamp": max(n["timestamp"] for n in notifications)
            }
        
        # Si no hay notificaciones pendientes, hacer polling de Redis
        try:
            pubsub = redis_conn.pubsub()
            await pubsub.subscribe(*channels)
            
            # Esperar por nuevos mensajes con timeout
            import asyncio
            try:
                async with asyncio.timeout(timeout):
                    async for message in pubsub.listen():
                        if message["type"] == "message":
                            try:
                                data = json.loads(message["data"])
                                notifications.append({
                                    "id": data.get("id", "redis_" + str(data.get("timestamp", 0))),
                                    "type": data.get("type", "update"),
                                    "message": data.get("message", "Actualización disponible"),
                                    "plan_id": data.get("plan_id"),
                                    "timestamp": data.get("timestamp", 0),
                                    "source": "redis",
                                    "data": data.get("data", {})
                                })
                                # Devolver la primera notificación recibida
                                break
                            except json.JSONDecodeError:
                                continue
            except asyncio.TimeoutError:
                # Timeout alcanzado, devolver respuesta vacía
                pass
            finally:
                await pubsub.close()
                
        except Exception as e:
            logger.error(f"Error en polling de Redis: {e}")
        
        return {
            "notifications": notifications,
            "timestamp": notifications[0]["timestamp"] if notifications else None
        }
        
    except Exception as e:
        logger.error(f"Error en poll_notifications: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")

@router.post("/notifications/publish")
async def publish_notification(
    channel: str,
    message: dict,
    current_user: User = Depends(get_current_user)
):
    """
    Endpoint para publicar notificaciones en Redis.
    Solo para uso interno del sistema.
    """
    try:
        redis_conn = await get_redis_client()
        
        # Agregar información del usuario que publica
        message["published_by"] = current_user.id
        message["timestamp"] = message.get("timestamp", __import__("time").time())
        
        message_json = json.dumps(message)
        await redis_conn.publish(channel, message_json)
        
        logger.info(f"Notificación publicada en canal {channel}", user_id=current_user.id)
        
        return {"success": True, "message": "Notificación publicada correctamente"}
        
    except Exception as e:
        logger.error(f"Error publicando notificación: {e}")
        raise HTTPException(status_code=500, detail="Error publicando notificación")

@router.get("/notifications/history")
async def get_notification_history(
    plan_id: Optional[int] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener historial de notificaciones del usuario.
    """
    try:
        notifications = PlanService.get_user_notifications(
            db, 
            current_user.id, 
            plan_id=plan_id,
            limit=limit,
            offset=offset
        )
        
        result = []
        for notif in notifications:
            result.append({
                "id": str(notif.id),
                "type": notif.type,
                "message": notif.message,
                "plan_id": str(notif.related_plan_id) if notif.related_plan_id else None,
                "timestamp": notif.created_at.timestamp(),
                "status": getattr(notif, 'status', 'unread'),
                "created_at": notif.created_at.isoformat()
            })
        
        return {
            "notifications": result,
            "total": len(result),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"Error obteniendo historial de notificaciones: {e}")
        raise HTTPException(status_code=500, detail="Error obteniendo historial")

@router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Marcar una notificación como leída.
    """
    try:
        success = PlanService.mark_notification_read(db, notification_id, current_user.id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Notificación no encontrada")
        
        return {"success": True, "message": "Notificación marcada como leída"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marcando notificación como leída: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")