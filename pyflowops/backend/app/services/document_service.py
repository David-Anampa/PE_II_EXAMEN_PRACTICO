"""
Servicio de generación de documentos y plantillas para el Sistema PETI
Genera documentos profesionales en formato HTML y PDF
"""

from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from datetime import datetime
import json
import html

from app.models.plan_model import (
    StrategicPlan, CompanyIdentity, StrategicAnalysis,
    AnalysisTools, Strategies, User
)
from app.services.plan_service import PlanService


class DocumentService:
    """Servicio para generar documentos del Sistema PETI"""

    @staticmethod
    def generate_complete_peti_document(db: Session, plan_id: int, user_id: int) -> Dict[str, Any]:
        """Generar documento PETI completo"""
        
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, user_id)
        if not plan_access:
            raise ValueError("No tienes acceso a este plan")

        # Obtener datos del plan
        plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
        if not plan:
            raise ValueError("Plan no encontrado")

        # Obtener todas las secciones
        identity = db.query(CompanyIdentity).filter(CompanyIdentity.plan_id == plan_id).first()
        analysis = db.query(StrategicAnalysis).filter(StrategicAnalysis.plan_id == plan_id).first()
        tools = db.query(AnalysisTools).filter(AnalysisTools.plan_id == plan_id).first()
        strategies = db.query(Strategies).filter(Strategies.plan_id == plan_id).first()
        
        # Obtener información del usuario
        user = db.query(User).filter(User.id == user_id).first()

        # Generar documento HTML
        html_content = DocumentService._generate_html_document(
            plan, identity, analysis, tools, strategies, user
        )

        return {
            "plan_id": plan_id,
            "title": f"Plan Estratégico de TI - {plan.title}",
            "html_content": html_content,
            "generated_at": datetime.now().isoformat(),
            "generated_by": user.email if user else "Usuario desconocido"
        }

    @staticmethod
    def generate_executive_summary_document(db: Session, plan_id: int, user_id: int) -> Dict[str, Any]:
        """Generar documento de resumen ejecutivo"""
        
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, user_id)
        if not plan_access:
            raise ValueError("No tienes acceso a este plan")

        # Generar resumen ejecutivo
        summary = PlanService.generate_executive_summary(db, plan_id, user_id)
        
        # Obtener datos del plan
        plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
        user = db.query(User).filter(User.id == user_id).first()

        # Generar documento HTML del resumen
        html_content = DocumentService._generate_summary_html(plan, summary, user)

        return {
            "plan_id": plan_id,
            "title": f"Resumen Ejecutivo - {plan.title}",
            "html_content": html_content,
            "summary_data": summary,
            "generated_at": datetime.now().isoformat(),
            "generated_by": user.email if user else "Usuario desconocido"
        }

    @staticmethod
    def get_available_templates() -> List[Dict[str, Any]]:
        """Obtener plantillas disponibles"""
        
        return [
            {
                "id": "complete_peti",
                "name": "Plan Estratégico de TI Completo",
                "description": "Documento completo con todas las secciones del PETI",
                "sections": [
                    "Identidad Corporativa",
                    "Análisis Estratégico", 
                    "Herramientas de Análisis",
                    "Estrategias y Objetivos"
                ]
            },
            {
                "id": "executive_summary",
                "name": "Resumen Ejecutivo",
                "description": "Resumen ejecutivo con insights clave y recomendaciones",
                "sections": [
                    "Resumen General",
                    "Insights Clave",
                    "Recomendaciones Estratégicas"
                ]
            },
            {
                "id": "swot_analysis",
                "name": "Análisis FODA",
                "description": "Documento enfocado en el análisis FODA",
                "sections": [
                    "Fortalezas",
                    "Oportunidades", 
                    "Debilidades",
                    "Amenazas"
                ]
            },
            {
                "id": "strategic_objectives",
                "name": "Objetivos Estratégicos",
                "description": "Documento de objetivos y estrategias",
                "sections": [
                    "Objetivos Estratégicos",
                    "Planes de Acción",
                    "KPIs y Métricas"
                ]
            }
        ]

    @staticmethod
    def generate_custom_document(db: Session, plan_id: int, user_id: int, template_id: str) -> Dict[str, Any]:
        """Generar documento personalizado según plantilla"""
        
        # Verificar acceso al plan
        plan_access = PlanService.check_plan_access(db, plan_id, user_id)
        if not plan_access:
            raise ValueError("No tienes acceso a este plan")

        if template_id == "complete_peti":
            return DocumentService.generate_complete_peti_document(db, plan_id, user_id)
        elif template_id == "executive_summary":
            return DocumentService.generate_executive_summary_document(db, plan_id, user_id)
        elif template_id == "swot_analysis":
            return DocumentService._generate_swot_document(db, plan_id, user_id)
        elif template_id == "strategic_objectives":
            return DocumentService._generate_objectives_document(db, plan_id, user_id)
        else:
            raise ValueError("Plantilla no encontrada")

    @staticmethod
    def _generate_html_document(plan, identity, analysis, tools, strategies, user) -> str:
        """Generar documento HTML completo"""
        
        current_date = datetime.now().strftime("%d de %B de %Y")
        
        html = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Plan Estratégico de TI - {html.escape(plan.title)}</title>
            <style>
                body {{
                    font-family: 'Arial', sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    text-align: center;
                    border-bottom: 3px solid #2563eb;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .title {{
                    color: #1e40af;
                    font-size: 2.5em;
                    margin-bottom: 10px;
                }}
                .subtitle {{
                    color: #64748b;
                    font-size: 1.2em;
                }}
                .section {{
                    margin-bottom: 40px;
                    padding: 20px;
                    border-left: 4px solid #3b82f6;
                    background-color: #f8fafc;
                }}
                .section-title {{
                    color: #1e40af;
                    font-size: 1.8em;
                    margin-bottom: 15px;
                    border-bottom: 2px solid #e2e8f0;
                    padding-bottom: 10px;
                }}
                .subsection {{
                    margin-bottom: 20px;
                }}
                .subsection-title {{
                    color: #475569;
                    font-size: 1.3em;
                    margin-bottom: 10px;
                    font-weight: bold;
                }}
                .content {{
                    margin-bottom: 15px;
                    text-align: justify;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 50px;
                    padding-top: 20px;
                    border-top: 2px solid #e2e8f0;
                    color: #64748b;
                }}
                .highlight {{
                    background-color: #dbeafe;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 15px 0;
                }}
                ul {{
                    padding-left: 20px;
                }}
                li {{
                    margin-bottom: 5px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1 class="title">Plan Estratégico de Tecnologías de Información</h1>
                <h2 class="subtitle">{html.escape(plan.title)}</h2>
                <p>Generado el {current_date}</p>
            </div>
        """

        # Sección 1: Identidad Corporativa
        if identity:
            html += f"""
            <div class="section">
                <h2 class="section-title">1. Identidad Corporativa</h2>
                
                {f'<div class="subsection"><h3 class="subsection-title">Misión</h3><div class="content">{html.escape(identity.mission or "No definida")}</div></div>' if identity.mission else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">Visión</h3><div class="content">{html.escape(identity.vision or "No definida")}</div></div>' if identity.vision else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">Valores</h3><div class="content">{html.escape(identity.values or "No definidos")}</div></div>' if identity.values else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">Cultura Organizacional</h3><div class="content">{html.escape(identity.organizational_culture or "No definida")}</div></div>' if identity.organizational_culture else ''}
            </div>
            """

        # Sección 2: Análisis Estratégico
        if analysis:
            html += f"""
            <div class="section">
                <h2 class="section-title">2. Análisis Estratégico</h2>
                
                {f'<div class="subsection"><h3 class="subsection-title">Análisis Interno</h3><div class="content">{html.escape(analysis.internal_analysis or "No definido")}</div></div>' if analysis.internal_analysis else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">Análisis Externo</h3><div class="content">{html.escape(analysis.external_analysis or "No definido")}</div></div>' if analysis.external_analysis else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">Análisis Competitivo</h3><div class="content">{html.escape(analysis.competitive_analysis or "No definido")}</div></div>' if analysis.competitive_analysis else ''}
            </div>
            """

        # Sección 3: Herramientas de Análisis
        if tools:
            html += f"""
            <div class="section">
                <h2 class="section-title">3. Herramientas de Análisis</h2>
                
                {DocumentService._format_analysis_tool(tools.swot_analysis, "Análisis FODA") if tools.swot_analysis else ''}
                
                {DocumentService._format_analysis_tool(tools.pestel_analysis, "Análisis PESTEL") if tools.pestel_analysis else ''}
                
                {DocumentService._format_analysis_tool(tools.porter_analysis, "Análisis de Porter") if tools.porter_analysis else ''}
                
                {DocumentService._format_analysis_tool(tools.bcg_matrix, "Matriz BCG") if tools.bcg_matrix else ''}
            </div>
            """

        # Sección 4: Estrategias
        if strategies:
            html += f"""
            <div class="section">
                <h2 class="section-title">4. Estrategias y Objetivos</h2>
                
                {f'<div class="subsection"><h3 class="subsection-title">Objetivos Estratégicos</h3><div class="content">{html.escape(strategies.objectives or "No definidos")}</div></div>' if strategies.objectives else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">Estrategias</h3><div class="content">{html.escape(strategies.strategies or "No definidas")}</div></div>' if strategies.strategies else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">Planes de Acción</h3><div class="content">{html.escape(strategies.action_plans or "No definidos")}</div></div>' if strategies.action_plans else ''}
                
                {f'<div class="subsection"><h3 class="subsection-title">KPIs y Métricas</h3><div class="content">{html.escape(strategies.kpis or "No definidos")}</div></div>' if strategies.kpis else ''}
            </div>
            """

        # Footer
        html += f"""
            <div class="footer">
                <p>Documento generado por FlowOps - Sistema PETI</p>
                <p>Generado por: {html.escape(user.email if user else 'Usuario desconocido')}</p>
                <p>Fecha de generación: {current_date}</p>
            </div>
        </body>
        </html>
        """

        return html

    @staticmethod
    def _format_analysis_tool(tool_data: str, tool_name: str) -> str:
        """Formatear herramienta de análisis"""
        try:
            data = json.loads(tool_data)
            content = f'<div class="subsection"><h3 class="subsection-title">{tool_name}</h3>'
            
            if isinstance(data, dict):
                for key, value in data.items():
                    if isinstance(value, list):
                        content += f'<div class="highlight"><strong>{key.title()}:</strong><ul>'
                        for item in value:
                            content += f'<li>{html.escape(str(item))}</li>'
                        content += '</ul></div>'
                    else:
                        content += f'<div class="content"><strong>{key.title()}:</strong> {html.escape(str(value))}</div>'
            else:
                content += f'<div class="content">{html.escape(str(data))}</div>'
            
            content += '</div>'
            return content
        except:
            return f'<div class="subsection"><h3 class="subsection-title">{tool_name}</h3><div class="content">{html.escape(tool_data)}</div></div>'

    @staticmethod
    def _generate_summary_html(plan, summary, user) -> str:
        """Generar HTML del resumen ejecutivo"""
        
        current_date = datetime.now().strftime("%d de %B de %Y")
        
        html = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Resumen Ejecutivo - {html.escape(plan.title)}</title>
            <style>
                body {{
                    font-family: 'Arial', sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    text-align: center;
                    border-bottom: 3px solid #059669;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .title {{
                    color: #047857;
                    font-size: 2.5em;
                    margin-bottom: 10px;
                }}
                .section {{
                    margin-bottom: 30px;
                    padding: 20px;
                    border-left: 4px solid #10b981;
                    background-color: #f0fdf4;
                }}
                .section-title {{
                    color: #047857;
                    font-size: 1.5em;
                    margin-bottom: 15px;
                }}
                .insight-box {{
                    background-color: #dcfce7;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 10px 0;
                    border-left: 4px solid #22c55e;
                }}
                ul {{
                    padding-left: 20px;
                }}
                li {{
                    margin-bottom: 8px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1 class="title">Resumen Ejecutivo</h1>
                <h2>{html.escape(plan.title)}</h2>
                <p>Generado el {current_date}</p>
            </div>

            <div class="section">
                <h2 class="section-title">Resumen General</h2>
                <p>Este documento presenta un resumen ejecutivo del Plan Estratégico de Tecnologías de Información para <strong>{html.escape(plan.title)}</strong>.</p>
            </div>

            <div class="section">
                <h2 class="section-title">Insights Clave</h2>
                <ul>
        """

        # Agregar insights
        for insight in summary.get("key_insights", []):
            html += f'<li class="insight-box">{html.escape(insight)}</li>'

        html += """
                </ul>
            </div>

            <div class="section">
                <h2 class="section-title">Recomendaciones Estratégicas</h2>
                <ul>
        """

        # Agregar recomendaciones
        for recommendation in summary.get("recommendations", []):
            html += f'<li class="insight-box">{html.escape(recommendation)}</li>'

        html += f"""
                </ul>
            </div>

            <div class="footer">
                <p>Documento generado por FlowOps - Sistema PETI</p>
                <p>Generado por: {html.escape(user.email if user else 'Usuario desconocido')}</p>
                <p>Fecha de generación: {current_date}</p>
            </div>
        </body>
        </html>
        """

        return html

    @staticmethod
    def _generate_swot_document(db: Session, plan_id: int, user_id: int) -> Dict[str, Any]:
        """Generar documento específico de análisis FODA"""
        
        plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
        tools = db.query(AnalysisTools).filter(AnalysisTools.plan_id == plan_id).first()
        user = db.query(User).filter(User.id == user_id).first()

        if not tools or not tools.swot_analysis:
            raise ValueError("No hay análisis FODA disponible para este plan")

        # Generar HTML específico para FODA
        html_content = DocumentService._generate_swot_html(plan, tools.swot_analysis, user)

        return {
            "plan_id": plan_id,
            "title": f"Análisis FODA - {plan.title}",
            "html_content": html_content,
            "generated_at": datetime.now().isoformat(),
            "generated_by": user.email if user else "Usuario desconocido"
        }

    @staticmethod
    def _generate_swot_html(plan, swot_data: str, user) -> str:
        """Generar HTML específico para análisis FODA"""
        
        current_date = datetime.now().strftime("%d de %B de %Y")
        
        try:
            swot = json.loads(swot_data)
        except:
            swot = {"fortalezas": [], "oportunidades": [], "debilidades": [], "amenazas": []}

        html = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Análisis FODA - {html.escape(plan.title)}</title>
            <style>
                body {{
                    font-family: 'Arial', sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 1000px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 40px;
                }}
                .swot-grid {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 20px;
                    margin: 30px 0;
                }}
                .swot-box {{
                    padding: 20px;
                    border-radius: 10px;
                    min-height: 200px;
                }}
                .fortalezas {{
                    background-color: #dcfce7;
                    border-left: 5px solid #22c55e;
                }}
                .oportunidades {{
                    background-color: #dbeafe;
                    border-left: 5px solid #3b82f6;
                }}
                .debilidades {{
                    background-color: #fef3c7;
                    border-left: 5px solid #f59e0b;
                }}
                .amenazas {{
                    background-color: #fee2e2;
                    border-left: 5px solid #ef4444;
                }}
                .swot-title {{
                    font-size: 1.5em;
                    font-weight: bold;
                    margin-bottom: 15px;
                    text-align: center;
                }}
                ul {{
                    list-style-type: none;
                    padding: 0;
                }}
                li {{
                    background-color: rgba(255, 255, 255, 0.7);
                    margin: 8px 0;
                    padding: 10px;
                    border-radius: 5px;
                    border-left: 3px solid currentColor;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Análisis FODA</h1>
                <h2>{html.escape(plan.title)}</h2>
                <p>Generado el {current_date}</p>
            </div>

            <div class="swot-grid">
                <div class="swot-box fortalezas">
                    <h3 class="swot-title">FORTALEZAS</h3>
                    <ul>
        """

        for item in swot.get("fortalezas", []):
            html += f'<li>{html.escape(str(item))}</li>'

        html += f"""
                    </ul>
                </div>

                <div class="swot-box oportunidades">
                    <h3 class="swot-title">OPORTUNIDADES</h3>
                    <ul>
        """

        for item in swot.get("oportunidades", []):
            html += f'<li>{html.escape(str(item))}</li>'

        html += f"""
                    </ul>
                </div>

                <div class="swot-box debilidades">
                    <h3 class="swot-title">DEBILIDADES</h3>
                    <ul>
        """

        for item in swot.get("debilidades", []):
            html += f'<li>{html.escape(str(item))}</li>'

        html += f"""
                    </ul>
                </div>

                <div class="swot-box amenazas">
                    <h3 class="swot-title">AMENAZAS</h3>
                    <ul>
        """

        for item in swot.get("amenazas", []):
            html += f'<li>{html.escape(str(item))}</li>'

        html += f"""
                    </ul>
                </div>
            </div>

            <div class="footer">
                <p>Documento generado por FlowOps - Sistema PETI</p>
                <p>Generado por: {html.escape(user.email if user else 'Usuario desconocido')}</p>
            </div>
        </body>
        </html>
        """

        return html

    @staticmethod
    def _generate_objectives_document(db: Session, plan_id: int, user_id: int) -> Dict[str, Any]:
        """Generar documento de objetivos estratégicos"""
        
        plan = db.query(StrategicPlan).filter(StrategicPlan.id == plan_id).first()
        strategies = db.query(Strategies).filter(Strategies.plan_id == plan_id).first()
        user = db.query(User).filter(User.id == user_id).first()

        if not strategies:
            raise ValueError("No hay estrategias definidas para este plan")

        # Generar HTML específico para objetivos
        html_content = DocumentService._generate_objectives_html(plan, strategies, user)

        return {
            "plan_id": plan_id,
            "title": f"Objetivos Estratégicos - {plan.title}",
            "html_content": html_content,
            "generated_at": datetime.now().isoformat(),
            "generated_by": user.email if user else "Usuario desconocido"
        }

    @staticmethod
    def _generate_objectives_html(plan, strategies, user) -> str:
        """Generar HTML específico para objetivos estratégicos"""
        
        current_date = datetime.now().strftime("%d de %B de %Y")
        
        html = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Objetivos Estratégicos - {html.escape(plan.title)}</title>
            <style>
                body {{
                    font-family: 'Arial', sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    text-align: center;
                    border-bottom: 3px solid #7c3aed;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .title {{
                    color: #6d28d9;
                    font-size: 2.5em;
                    margin-bottom: 10px;
                }}
                .section {{
                    margin-bottom: 30px;
                    padding: 20px;
                    border-left: 4px solid #8b5cf6;
                    background-color: #faf5ff;
                }}
                .section-title {{
                    color: #6d28d9;
                    font-size: 1.8em;
                    margin-bottom: 15px;
                    border-bottom: 2px solid #e9d5ff;
                    padding-bottom: 10px;
                }}
                .objective-box {{
                    background-color: #f3e8ff;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 15px 0;
                    border-left: 4px solid #a855f7;
                }}
                .content {{
                    margin-bottom: 15px;
                    text-align: justify;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 50px;
                    padding-top: 20px;
                    border-top: 2px solid #e9d5ff;
                    color: #64748b;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1 class="title">Objetivos Estratégicos</h1>
                <h2>{html.escape(plan.title)}</h2>
                <p>Generado el {current_date}</p>
            </div>

            <div class="section">
                <h2 class="section-title">Objetivos Estratégicos</h2>
                <div class="objective-box">
                    {html.escape(strategies.objectives or "No se han definido objetivos estratégicos")}
                </div>
            </div>

            <div class="section">
                <h2 class="section-title">Estrategias</h2>
                <div class="content">
                    {html.escape(strategies.strategies or "No se han definido estrategias")}
                </div>
            </div>

            <div class="section">
                <h2 class="section-title">Planes de Acción</h2>
                <div class="content">
                    {html.escape(strategies.action_plans or "No se han definido planes de acción")}
                </div>
            </div>

            <div class="section">
                <h2 class="section-title">KPIs y Métricas</h2>
                <div class="content">
                    {html.escape(strategies.kpis or "No se han definido KPIs")}
                </div>
            </div>

            <div class="footer">
                <p>Documento generado por FlowOps - Sistema PETI</p>
                <p>Generado por: {html.escape(user.email if user else 'Usuario desconocido')}</p>
                <p>Fecha de generación: {current_date}</p>
            </div>
        </body>
        </html>
        """

        return html