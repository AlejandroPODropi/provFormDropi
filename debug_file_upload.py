#!/usr/bin/env python3
"""
Script de diagnóstico para verificar el problema con el guardado de archivos
en la sección de requisitos legales.
"""

import os
import sys
from datetime import datetime

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Submission, FieldResponse
from app.forms_structure import DOCUMENTOS_POR_PAIS

def debug_submission(submission_id):
    """Diagnosticar una submission específica"""
    app = create_app()
    
    with app.app_context():
        # Buscar la submission
        submission = Submission.query.get(submission_id)
        if not submission:
            print(f"❌ No se encontró la submission con ID {submission_id}")
            return
        
        print(f"🔍 Diagnóstico de Submission ID: {submission_id}")
        print(f"📋 Proveedor: {submission.proveedor_nombre}")
        print(f"🌍 País: {submission.proveedor_pais}")
        print(f"📅 Fecha: {submission.timestamp}")
        print(f"📊 Estado: {submission.status.value}")
        print()
        
        # Verificar documentos esperados según el país
        if submission.proveedor_pais in DOCUMENTOS_POR_PAIS:
            docs_esperados = DOCUMENTOS_POR_PAIS[submission.proveedor_pais]
            print(f"📋 Documentos esperados para {submission.proveedor_pais}:")
            for doc in docs_esperados:
                country_safe = submission.proveedor_pais.replace(' ', '_').replace('(', '').replace(')', '').replace('.', '').lower()
                field_name = f"doc_{country_safe}_{doc['key']}"
                print(f"  - {doc['label']} (campo: {field_name})")
            print()
        
        # Obtener todas las respuestas
        responses = FieldResponse.query.filter_by(submission_id=submission_id).all()
        print(f"📄 Total de respuestas guardadas: {len(responses)}")
        
        # Filtrar respuestas de documentos dinámicos
        docs_dinamicos = []
        otros_campos = []
        
        for response in responses:
            if response.field_key.startswith('doc_'):
                docs_dinamicos.append(response)
            else:
                otros_campos.append(response)
        
        print(f"📁 Documentos dinámicos guardados: {len(docs_dinamicos)}")
        print(f"📝 Otros campos guardados: {len(otros_campos)}")
        print()
        
        # Mostrar documentos dinámicos encontrados
        if docs_dinamicos:
            print("📁 Documentos dinámicos encontrados:")
            for doc in docs_dinamicos:
                print(f"  ✅ {doc.field_label}: {doc.file_name} (ID: {doc.file_drive_id})")
        else:
            print("❌ No se encontraron documentos dinámicos guardados")
        
        print()
        
        # Mostrar otros campos
        if otros_campos:
            print("📝 Otros campos guardados:")
            for campo in otros_campos:
                if campo.file_name:
                    print(f"  📄 {campo.field_label}: {campo.file_name}")
                else:
                    print(f"  📝 {campo.field_label}: {campo.value_text}")

def list_recent_submissions(limit=5):
    """Listar las submissions más recientes"""
    app = create_app()
    
    with app.app_context():
        submissions = Submission.query.order_by(Submission.timestamp.desc()).limit(limit).all()
        
        print(f"📋 Últimas {len(submissions)} submissions:")
        print()
        
        for submission in submissions:
            responses_count = FieldResponse.query.filter_by(submission_id=submission.id).count()
            docs_dinamicos_count = FieldResponse.query.filter_by(
                submission_id=submission.id
            ).filter(FieldResponse.field_key.startswith('doc_')).count()
            
            print(f"ID: {submission.id}")
            print(f"  📋 Proveedor: {submission.proveedor_nombre}")
            print(f"  🌍 País: {submission.proveedor_pais}")
            print(f"  📅 Fecha: {submission.timestamp}")
            print(f"  📊 Estado: {submission.status.value}")
            print(f"  📄 Total respuestas: {responses_count}")
            print(f"  📁 Documentos dinámicos: {docs_dinamicos_count}")
            print()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "list":
            list_recent_submissions()
        else:
            try:
                submission_id = int(sys.argv[1])
                debug_submission(submission_id)
            except ValueError:
                print("❌ Error: El ID de submission debe ser un número")
                print("Uso: python debug_file_upload.py <submission_id>")
                print("O: python debug_file_upload.py list")
    else:
        print("🔍 Script de diagnóstico para archivos de requisitos legales")
        print()
        print("Uso:")
        print("  python debug_file_upload.py list                    # Listar submissions recientes")
        print("  python debug_file_upload.py <submission_id>         # Diagnosticar submission específica")
        print()
        print("Ejemplo:")
        print("  python debug_file_upload.py 15") 