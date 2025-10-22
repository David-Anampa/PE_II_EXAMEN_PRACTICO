"""
Servicio de métricas y dashboard para el Sistema PETI
Proporciona análisis en tiempo real del progreso de los planes estratégicos
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
import json

from app.models.plan_model import (
    StrategicPlan, CompanyIdentity, StrategicAnalysis,
    AnalysisTools, Strategies, User, PlanUser, Notification
)


class MetricsService:
    """Servicio para generar métricas y análisis del Sistema PETI"""

    @staticmethod
    def get_dashboard_metrics(db: Session, user_id: int) -> Dict[str, Any]:
        """Obtener métricas principales para el dashboard"""
        
        # Obtener planes del usuario
        user_plans = db.query(PlanUser).filter(PlanUser.user_id == user_id).all()
        plan_ids = [up.plan_id for up in user_plans]
        
        if not plan_ids:
            return {
                "total_plans": 0,
                "completed_plans": 0,
                "in_progress_plans": 0,
                "completion_rate": 0,
                "recent_activity": [],
                "progress_trend": [],
                "collaboration_stats": {}
            }

        # Métricas básicas
        total_plans = len(plan_ids)
        
        # Calcular planes completados y en progreso
        completed_plans = 0
        in_progress_plans = 0
        
        for plan_id in plan_ids:
            progress = MetricsService.calculate_detailed_progress(db, plan_id)
            if progress["overall_percentage"] >= 100:
                completed_plans += 1
            elif progress["overall_percentage"] > 0:
                in_progress_plans += 1

        completion_rate = (completed_plans / total_plans * 100) if total_plans > 0 else 0

        # Actividad reciente
        recent_activity = MetricsService.get_recent_activity(db, user_id, limit=10)
        
        # Tendencia de progreso (últimos 7 días)
        progress_trend = MetricsService.get_progress_trend(db, plan_ids, days=7)
        
        # Estadísticas de colaboración
        collaboration_stats = MetricsService.get_collaboration_stats(db, plan_ids)

        return {
            "total_plans": total_plans,
            "completed_plans": completed_plans,
            "in_progress_plans": in_progress_plans,
            "completion_rate": round(completion_rate, 2),
            "recent_activity": recent_activity,
            "progress_trend": progress_trend,
            "collaboration_stats": collaboration_stats
        }

    @staticmethod
    def calculate_detailed_progress(db: Session, plan_id: int) -> Dict[str, Any]:
        """Calcular progreso detallado de un plan específico"""
        
        plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
        if not plan:
            return {"overall_percentage": 0, "sections": {}}

        # Verificar cada sección
        sections = {}
        
        # 1. Identidad Corporativa
        identity = db.query(CompanyIdentity).filter(CompanyIdentity.plan_id == plan_id).first()
        identity_progress = 0
        if identity:
            fields = ['mission', 'vision', 'values', 'organizational_culture']
            completed_fields = sum(1 for field in fields if getattr(identity, field))
            identity_progress = (completed_fields / len(fields)) * 100
        sections["company_identity"] = identity_progress

        # 2. Análisis Estratégico
        analysis = db.query(StrategicAnalysis).filter(StrategicAnalysis.plan_id == plan_id).first()
        analysis_progress = 0
        if analysis:
            fields = ['internal_analysis', 'external_analysis', 'competitive_analysis']
            completed_fields = sum(1 for field in fields if getattr(analysis, field))
            analysis_progress = (completed_fields / len(fields)) * 100
        sections["strategic_analysis"] = analysis_progress

        # 3. Herramientas de Análisis
        tools = db.query(AnalysisTools).filter(AnalysisTools.plan_id == plan_id).first()
        tools_progress = 0
        if tools:
            fields = ['swot_analysis', 'pestel_analysis', 'porter_analysis', 'bcg_matrix']
            completed_fields = sum(1 for field in fields if getattr(analysis, field))
            tools_progress = (completed_fields / len(fields)) * 100
        sections["analysis_tools"] = tools_progress

        # 4. Estrategias
        strategies = db.query(Strategies).filter(Strategies.plan_id == plan_id).first()
        strategies_progress = 0
        if strategies:
            fields = ['objectives', 'strategies', 'action_plans', 'kpis']
            completed_fields = sum(1 for field in fields if getattr(strategies, field))
            strategies_progress = (completed_fields / len(fields)) * 100
        sections["strategies"] = strategies_progress

        # Calcular progreso general
        overall_percentage = sum(sections.values()) / len(sections) if sections else 0

        return {
            "overall_percentage": round(overall_percentage, 2),
            "sections": {k: round(v, 2) for k, v in sections.items()},
            "last_updated": plan.updated_at.isoformat() if plan.updated_at else None
        }

    @staticmethod
    def get_recent_activity(db: Session, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Obtener actividad reciente del usuario"""
        
        # Obtener planes del usuario
        user_plans = db.query(PlanUser).filter(PlanUser.user_id == user_id).all()
        plan_ids = [up.plan_id for up in user_plans]
        
        if not plan_ids:
            return []

        activities = []
        
        # Actividad de planes
        recent_plans = db.query(StrategicPlan).filter(
            StrategicPlan.id.in_(plan_ids),
            StrategicPlan.updated_at >= datetime.now() - timedelta(days=30)
        ).order_by(StrategicPlan.updated_at.desc()).limit(limit).all()
        
        for plan in recent_plans:
            activities.append({
                "type": "plan_update",
                "title": f"Plan '{plan.title}' actualizado",
                "description": f"Última modificación en el plan estratégico",
                "timestamp": plan.updated_at.isoformat() if plan.updated_at else None,
                "plan_id": plan.id
            })

        # Actividad de notificaciones
        recent_notifications = db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.created_at >= datetime.now() - timedelta(days=7)
        ).order_by(Notification.created_at.desc()).limit(5).all()
        
        for notification in recent_notifications:
            activities.append({
                "type": "notification",
                "title": "Nueva notificación",
                "description": notification.message,
                "timestamp": notification.created_at.isoformat() if notification.created_at else None,
                "read": notification.read
            })

        # Ordenar por timestamp y limitar
        activities.sort(key=lambda x: x["timestamp"] or "", reverse=True)
        return activities[:limit]

    @staticmethod
    def get_progress_trend(db: Session, plan_ids: List[int], days: int = 7) -> List[Dict[str, Any]]:
        """Obtener tendencia de progreso en los últimos días"""
        
        if not plan_ids:
            return []

        trend_data = []
        
        for i in range(days):
            date = datetime.now() - timedelta(days=i)
            
            # Simular progreso histórico basado en actualizaciones
            total_progress = 0
            active_plans = 0
            
            for plan_id in plan_ids:
                plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
                if plan and plan.updated_at and plan.updated_at.date() <= date.date():
                    progress = MetricsService.calculate_detailed_progress(db, plan_id)
                    total_progress += progress["overall_percentage"]
                    active_plans += 1
            
            avg_progress = (total_progress / active_plans) if active_plans > 0 else 0
            
            trend_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "average_progress": round(avg_progress, 2),
                "active_plans": active_plans
            })
        
        return list(reversed(trend_data))

    @staticmethod
    def get_collaboration_stats(db: Session, plan_ids: List[int]) -> Dict[str, Any]:
        """Obtener estadísticas de colaboración"""
        
        if not plan_ids:
            return {"total_collaborators": 0, "active_invitations": 0, "collaboration_rate": 0}

        # Total de colaboradores únicos
        collaborators = db.query(PlanUser.user_id).filter(
            PlanUser.plan_id.in_(plan_ids),
            PlanUser.status == 'accepted'
        ).distinct().count()

        # Invitaciones activas
        active_invitations = db.query(PlanUser).filter(
            PlanUser.plan_id.in_(plan_ids),
            PlanUser.status == 'pending'
        ).count()

        # Tasa de colaboración (planes con más de 1 colaborador)
        collaborative_plans = 0
        for plan_id in plan_ids:
            plan_users = db.query(PlanUser).filter(
                PlanUser.plan_id == plan_id,
                PlanUser.status == 'accepted'
            ).count()
            if plan_users > 1:
                collaborative_plans += 1

        collaboration_rate = (collaborative_plans / len(plan_ids) * 100) if plan_ids else 0

        return {
            "total_collaborators": collaborators,
            "active_invitations": active_invitations,
            "collaboration_rate": round(collaboration_rate, 2),
            "collaborative_plans": collaborative_plans
        }

    @staticmethod
    def get_plan_analytics(db: Session, plan_id: int) -> Dict[str, Any]:
        """Obtener análisis detallado de un plan específico"""
        
        plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
        if not plan:
            return {}

        # Progreso detallado
        progress = MetricsService.calculate_detailed_progress(db, plan_id)
        
        # Colaboradores
        collaborators = db.query(PlanUser).filter(
            PlanUser.plan_id == plan_id,
            PlanUser.status == 'accepted'
        ).count()

        # Tiempo de desarrollo
        creation_date = plan.created_at
        days_in_development = (datetime.now() - creation_date).days if creation_date else 0

        # Actividad reciente del plan
        recent_updates = []
        
        # Verificar actualizaciones en cada sección
        sections = [
            (CompanyIdentity, "Identidad Corporativa"),
            (StrategicAnalysis, "Análisis Estratégico"),
            (AnalysisTools, "Herramientas de Análisis"),
            (Strategies, "Estrategias")
        ]
        
        for model, name in sections:
            section = db.query(model).filter(model.plan_id == plan_id).first()
            if section and section.updated_at:
                recent_updates.append({
                    "section": name,
                    "last_update": section.updated_at.isoformat(),
                    "days_ago": (datetime.now() - section.updated_at).days
                })

        recent_updates.sort(key=lambda x: x["last_update"], reverse=True)

        return {
            "plan_info": {
                "id": plan.id,
                "title": plan.title,
                "description": plan.description,
                "created_at": plan.created_at.isoformat() if plan.created_at else None,
                "days_in_development": days_in_development
            },
            "progress": progress,
            "collaboration": {
                "total_collaborators": collaborators,
                "plan_owner": plan.owner_id
            },
            "recent_updates": recent_updates[:5],
            "completion_forecast": MetricsService._estimate_completion_date(progress, recent_updates)
        }

    @staticmethod
    def _estimate_completion_date(progress: Dict[str, Any], recent_updates: List[Dict[str, Any]]) -> Optional[str]:
        """Estimar fecha de finalización basada en el progreso actual"""
        
        current_progress = progress.get("overall_percentage", 0)
        
        if current_progress >= 100:
            return "Completado"
        
        if current_progress == 0 or not recent_updates:
            return "No se puede estimar"
        
        # Calcular velocidad promedio basada en actualizaciones recientes
        if len(recent_updates) >= 2:
            # Estimar basado en actividad reciente
            days_between_updates = sum(update["days_ago"] for update in recent_updates[:3]) / min(3, len(recent_updates))
            remaining_progress = 100 - current_progress
            
            if days_between_updates > 0:
                estimated_days = (remaining_progress / current_progress) * days_between_updates
                estimated_date = datetime.now() + timedelta(days=estimated_days)
                return estimated_date.strftime("%Y-%m-%d")
        
        return "Estimación no disponible"