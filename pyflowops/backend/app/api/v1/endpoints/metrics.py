"""
Endpoints para métricas y dashboard del Sistema PETI
"""

from typing import Dict, Any
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.metrics_service import MetricsService
from app.services.plan_service import PlanService
from app.api.v1.endpoints.auth import get_current_user
from app.models.plan_model import User, StrategicPlan

router = APIRouter()


@router.get("/dashboard", response_model=Dict[str, Any])
async def get_dashboard_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener métricas principales para el dashboard del usuario
    """
    try:
        metrics = MetricsService.get_dashboard_metrics(db, current_user.id)
        return {
            "success": True,
            "data": metrics
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener métricas del dashboard: {str(e)}"
        )


@router.get("/plan/{plan_id}/analytics", response_model=Dict[str, Any])
async def get_plan_analytics(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener análisis detallado de un plan específico
    """
    # Verificar acceso al plan
    plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
    if not plan_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes acceso a este plan"
        )
    
    try:
        analytics = MetricsService.get_plan_analytics(db, plan_id)
        if not analytics:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Plan no encontrado"
            )
        
        return {
            "success": True,
            "data": analytics
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener análisis del plan: {str(e)}"
        )


@router.get("/plan/{plan_id}/progress", response_model=Dict[str, Any])
async def get_plan_progress(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener progreso detallado de un plan específico
    """
    # Verificar acceso al plan
    plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
    if not plan_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes acceso a este plan"
        )
    
    try:
        progress = MetricsService.calculate_detailed_progress(db, plan_id)
        return {
            "success": True,
            "data": progress
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al calcular progreso del plan: {str(e)}"
        )


@router.get("/activity", response_model=Dict[str, Any])
async def get_recent_activity(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener actividad reciente del usuario
    """
    try:
        activity = MetricsService.get_recent_activity(db, current_user.id, limit)
        return {
            "success": True,
            "data": activity
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener actividad reciente: {str(e)}"
        )


@router.get("/trends", response_model=Dict[str, Any])
async def get_progress_trends(
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener tendencias de progreso en los últimos días
    """
    if days < 1 or days > 30:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El número de días debe estar entre 1 y 30"
        )
    
    try:
        # Obtener planes del usuario
        from app.models.plan_model import PlanUser
        user_plans = db.query(PlanUser).filter(PlanUser.user_id == current_user.id).all()
        plan_ids = [up.plan_id for up in user_plans]
        
        trends = MetricsService.get_progress_trend(db, plan_ids, days)
        return {
            "success": True,
            "data": trends
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener tendencias: {str(e)}"
        )


@router.get("/collaboration", response_model=Dict[str, Any])
async def get_collaboration_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener estadísticas de colaboración del usuario
    """
    try:
        # Obtener planes del usuario
        from app.models.plan_model import PlanUser
        user_plans = db.query(PlanUser).filter(PlanUser.user_id == current_user.id).all()
        plan_ids = [up.plan_id for up in user_plans]
        
        stats = MetricsService.get_collaboration_stats(db, plan_ids)
        return {
            "success": True,
            "data": stats
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener estadísticas de colaboración: {str(e)}"
        )


@router.get("/summary", response_model=Dict[str, Any])
async def get_metrics_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener resumen completo de métricas para el usuario
    """
    try:
        # Obtener todas las métricas en una sola respuesta
        dashboard_metrics = MetricsService.get_dashboard_metrics(db, current_user.id)
        recent_activity = MetricsService.get_recent_activity(db, current_user.id, 5)
        
        # Obtener planes del usuario
        from app.models.plan_model import PlanUser
        user_plans = db.query(PlanUser).filter(PlanUser.user_id == current_user.id).all()
        plan_ids = [up.plan_id for up in user_plans]
        
        collaboration_stats = MetricsService.get_collaboration_stats(db, plan_ids)
        progress_trend = MetricsService.get_progress_trend(db, plan_ids, 7)
        
        return {
            "success": True,
            "data": {
                "dashboard": dashboard_metrics,
                "recent_activity": recent_activity,
                "collaboration": collaboration_stats,
                "trends": progress_trend,
                "timestamp": datetime.now().isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener resumen de métricas: {str(e)}"
        )


# Endpoint para obtener métricas en tiempo real (polling)
@router.get("/realtime", response_model=Dict[str, Any])
async def get_realtime_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener métricas en tiempo real para actualización automática del dashboard
    """
    try:
        # Métricas básicas para actualización rápida
        from app.models.plan_model import PlanUser
        user_plans = db.query(PlanUser).filter(PlanUser.user_id == current_user.id).all()
        plan_ids = [up.plan_id for up in user_plans]
        
        if not plan_ids:
            return {
                "success": True,
                "data": {
                    "total_plans": 0,
                    "average_progress": 0,
                    "active_plans": 0,
                    "last_update": None
                }
            }
        
        # Calcular progreso promedio
        total_progress = 0
        active_plans = 0
        last_update = None
        
        for plan_id in plan_ids:
            progress = MetricsService.calculate_detailed_progress(db, plan_id)
            if progress["overall_percentage"] > 0:
                total_progress += progress["overall_percentage"]
                active_plans += 1
            
            # Obtener última actualización
            plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
            if plan and plan.updated_at:
                if not last_update or plan.updated_at > last_update:
                    last_update = plan.updated_at
        
        average_progress = (total_progress / active_plans) if active_plans > 0 else 0
        
        return {
            "success": True,
            "data": {
                "total_plans": len(plan_ids),
                "average_progress": round(average_progress, 2),
                "active_plans": active_plans,
                "last_update": last_update.isoformat() if last_update else None,
                "timestamp": datetime.now().isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener métricas en tiempo real: {str(e)}"
        )