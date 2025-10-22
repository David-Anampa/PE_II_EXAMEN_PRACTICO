"""
Endpoints para el sistema de documentos y plantillas PETI
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.database import get_db
from app.api.v1.endpoints.auth import get_current_user
from app.models.plan_model import User
from app.services.document_service import DocumentService
from app.services.plan_service import PlanService

router = APIRouter()


@router.get("/templates", response_model=List[Dict[str, Any]])
async def get_available_templates(
    current_user: User = Depends(get_current_user)
):
    """
    Obtener plantillas disponibles para generar documentos
    """
    try:
        templates = DocumentService.get_available_templates()
        return templates
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener plantillas: {str(e)}")


@router.post("/generate/{plan_id}", response_model=Dict[str, Any])
async def generate_document(
    plan_id: int,
    template_id: str = Query(..., description="ID de la plantilla a usar"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar documento usando una plantilla específica
    """
    try:
        # Verificar que el plan existe y el usuario tiene acceso
        plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
        if not plan_access:
            raise HTTPException(status_code=403, detail="No tienes acceso a este plan")

        # Generar documento
        document = DocumentService.generate_custom_document(
            db, plan_id, current_user.id, template_id
        )
        
        return {
            "success": True,
            "message": "Documento generado exitosamente",
            "document": document
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar documento: {str(e)}")


@router.get("/complete/{plan_id}", response_model=Dict[str, Any])
async def generate_complete_peti_document(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar documento PETI completo
    """
    try:
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
        if not plan_access:
            raise HTTPException(status_code=403, detail="No tienes acceso a este plan")

        # Generar documento completo
        document = DocumentService.generate_complete_peti_document(
            db, plan_id, current_user.id
        )
        
        return {
            "success": True,
            "message": "Documento PETI completo generado exitosamente",
            "document": document
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar documento: {str(e)}")


@router.get("/summary/{plan_id}", response_model=Dict[str, Any])
async def generate_executive_summary(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar resumen ejecutivo del plan
    """
    try:
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
        if not plan_access:
            raise HTTPException(status_code=403, detail="No tienes acceso a este plan")

        # Generar resumen ejecutivo
        document = DocumentService.generate_executive_summary_document(
            db, plan_id, current_user.id
        )
        
        return {
            "success": True,
            "message": "Resumen ejecutivo generado exitosamente",
            "document": document
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar resumen: {str(e)}")


@router.get("/swot/{plan_id}", response_model=Dict[str, Any])
async def generate_swot_document(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar documento de análisis FODA
    """
    try:
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
        if not plan_access:
            raise HTTPException(status_code=403, detail="No tienes acceso a este plan")

        # Generar documento FODA
        document = DocumentService._generate_swot_document(
            db, plan_id, current_user.id
        )
        
        return {
            "success": True,
            "message": "Documento de análisis FODA generado exitosamente",
            "document": document
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar documento FODA: {str(e)}")


@router.get("/objectives/{plan_id}", response_model=Dict[str, Any])
async def generate_objectives_document(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar documento de objetivos estratégicos
    """
    try:
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
        if not plan_access:
            raise HTTPException(status_code=403, detail="No tienes acceso a este plan")

        # Generar documento de objetivos
        document = DocumentService._generate_objectives_document(
            db, plan_id, current_user.id
        )
        
        return {
            "success": True,
            "message": "Documento de objetivos estratégicos generado exitosamente",
            "document": document
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar documento de objetivos: {str(e)}")


@router.get("/preview/{plan_id}", response_model=Dict[str, Any])
async def preview_document_data(
    plan_id: int,
    template_id: str = Query(..., description="ID de la plantilla para previsualizar"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Previsualizar datos que se incluirán en el documento
    """
    try:
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
        if not plan_access:
            raise HTTPException(status_code=403, detail="No tienes acceso a este plan")

        # Obtener datos del plan para previsualización
        plan_data = PlanService.get_plan_by_id(db, plan_id, current_user.id)
        
        # Obtener plantilla seleccionada
        templates = DocumentService.get_available_templates()
        selected_template = next((t for t in templates if t["id"] == template_id), None)
        
        if not selected_template:
            raise HTTPException(status_code=404, detail="Plantilla no encontrada")

        return {
            "success": True,
            "plan_data": plan_data,
            "template": selected_template,
            "preview_date": datetime.now().isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar previsualización: {str(e)}")


@router.get("/export-options", response_model=Dict[str, Any])
async def get_export_options(
    current_user: User = Depends(get_current_user)
):
    """
    Obtener opciones de exportación disponibles
    """
    try:
        export_options = {
            "formats": [
                {
                    "id": "html",
                    "name": "HTML",
                    "description": "Documento web interactivo",
                    "extension": ".html",
                    "supported": True
                },
                {
                    "id": "pdf",
                    "name": "PDF",
                    "description": "Documento portable (próximamente)",
                    "extension": ".pdf",
                    "supported": False
                },
                {
                    "id": "docx",
                    "name": "Word",
                    "description": "Documento de Microsoft Word (próximamente)",
                    "extension": ".docx",
                    "supported": False
                }
            ],
            "templates": DocumentService.get_available_templates(),
            "customization_options": [
                "Incluir/excluir secciones específicas",
                "Personalizar estilos y colores",
                "Agregar logo corporativo",
                "Configurar encabezados y pies de página"
            ]
        }
        
        return {
            "success": True,
            "export_options": export_options
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener opciones de exportación: {str(e)}")


@router.get("/history/{plan_id}", response_model=Dict[str, Any])
async def get_document_generation_history(
    plan_id: int,
    limit: int = Query(10, ge=1, le=50, description="Número máximo de registros"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener historial de generación de documentos para un plan
    """
    try:
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, current_user.id)
        if not plan_access:
            raise HTTPException(status_code=403, detail="No tienes acceso a este plan")

        # Por ahora retornamos un historial simulado
        # En una implementación completa, esto vendría de una tabla de auditoría
        history = [
            {
                "id": f"doc_{i}",
                "template_id": "complete_peti" if i % 2 == 0 else "executive_summary",
                "template_name": "Plan Completo" if i % 2 == 0 else "Resumen Ejecutivo",
                "generated_at": datetime.now().isoformat(),
                "generated_by": current_user.email,
                "status": "completed"
            }
            for i in range(min(limit, 5))  # Simulamos hasta 5 documentos
        ]
        
        return {
            "success": True,
            "plan_id": plan_id,
            "history": history,
            "total_documents": len(history)
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener historial: {str(e)}")