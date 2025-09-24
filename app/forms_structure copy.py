# app/forms_structure.py

# Configuración de documentos por país
DOCUMENTOS_POR_PAIS = {
    "Colombia": [
        {
            "key": "certificado_existencia",
            "label": "Certificado de Existencia y Representación Legal",
            "type": "file",
            "required": True,
            "description": "Expedido por la Cámara de Comercio"
        },
        {
            "key": "rut",
            "label": "RUT - Registro Único Tributario", 
            "type": "file",
            "required": True,
            "description": "Documento vigente de la DIAN"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file", 
            "required": True,
            "description": "Documento de identidad vigente"
        }
    ],
    "México": [
        {
            "key": "acta_constitutiva",
            "label": "Acta Constitutiva",
            "type": "file",
            "required": True,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "rfc",
            "label": "RFC - Registro Federal de Contribuyentes",
            "type": "file",
            "required": True,
            "description": "Documento del SAT vigente"
        },
        {
            "key": "identificacion_representante",
            "label": "INE/IFE del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Identificación oficial vigente"
        }
    ],
    "Perú": [
        {
            "key": "escritura_publica",
            "label": "Escritura Pública de Constitución",
            "type": "file",
            "required": True,
            "description": "Documento notarial de constitución"
        },
        {
            "key": "ruc",
            "label": "RUC - Registro Único de Contribuyentes",
            "type": "file",
            "required": True,
            "description": "Documento de SUNAT vigente"
        },
        {
            "key": "dni_representante",
            "label": "DNI del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Documento nacional de identidad"
        }
    ],
    "Chile": [
        {
            "key": "escritura_constitucion",
            "label": "Escritura de Constitución",
            "type": "file",
            "required": True,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "rut_empresa",
            "label": "RUT de la Empresa",
            "type": "file",
            "required": True,
            "description": "Documento del SII vigente"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula de Identidad del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Cédula de identidad vigente"
        }
    ],
    "Ecuador": [
        {
            "key": "escritura_constitucion",
            "label": "Escritura de Constitución",
            "type": "file",
            "required": True,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "ruc",
            "label": "RUC Ecuador",
            "type": "file",
            "required": True,
            "description": "Registro Único de Contribuyentes del SRI"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Cédula de identidad ecuatoriana"
        }
    ],
    "Argentina": [
        {
            "key": "estatuto_social",
            "label": "Estatuto Social",
            "type": "file",
            "required": True,
            "description": "Estatuto social inscrito"
        },
        {
            "key": "cuit",
            "label": "CUIT",
            "type": "file",
            "required": True,
            "description": "Clave Única de Identificación Tributaria"
        },
        {
            "key": "dni_representante",
            "label": "DNI del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Documento nacional de identidad"
        }
    ],
    "Costa Rica": [
        {
            "key": "escritura_constitucion",
            "label": "Escritura de Constitución",
            "type": "file",
            "required": True,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "cedula_juridica",
            "label": "Cédula Jurídica",
            "type": "file",
            "required": True,
            "description": "Cédula jurídica vigente"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Cédula de identidad costarricense"
        }
    ],
    "Panamá": [
        {
            "key": "pacto_social",
            "label": "Pacto Social",
            "type": "file",
            "required": True,
            "description": "Escritura de constitución de la sociedad"
        },
        {
            "key": "ruc",
            "label": "RUC Panamá",
            "type": "file",
            "required": True,
            "description": "Registro Único de Contribuyentes de la DGI"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Cédula de identidad panameña"
        }
    ],
    "República Dominicana": [
        {
            "key": "estatutos_sociales",
            "label": "Estatutos Sociales",
            "type": "file",
            "required": True,
            "description": "Estatutos constitutivos de la empresa"
        },
        {
            "key": "rnc",
            "label": "RNC - Registro Nacional del Contribuyente",
            "type": "file",
            "required": True,
            "description": "Documento de la DGII vigente"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Cédula de identidad dominicana"
        }
    ],
    "Otro": [
        {
            "key": "documento_constitucion",
            "label": "Documento de Constitución/Registro",
            "type": "file",
            "required": True,
            "description": "Documento oficial de constitución de la empresa"
        },
        {
            "key": "registro_tributario",
            "label": "Registro Tributario Nacional",
            "type": "file",
            "required": True,
            "description": "Documento de registro ante autoridad tributaria"
        },
        {
            "key": "identificacion_representante",
            "label": "Identificación del Representante Legal",
            "type": "file",
            "required": True,
            "description": "Documento oficial de identidad"
        }
    ]
}

FORM_STRUCTURE = [
    {
        "section": "pais_proveedor",
        "title": "País del Proveedor",
        "fields": [
            {
                "key": "pais",
                "label": "País de Operación",
                "type": "enum",
                "options": ["Colombia", "México", "Perú", "Chile", "Ecuador", "Argentina", "Costa Rica", "Panamá", "República Dominicana", "Otro"],
                "required": True
            },
            {
                "key": "info_pais_efecto",
                "label": "La selección del país condicionará los documentos requeridos y las etiquetas de los campos de identificación en las siguientes secciones.",
                "type": "info",
                "required": False
            }
        ]
    },
    {
        "section": "datos_generales",
        "title": "Información del Proveedor",
        "fields": [
            {
                "key": "nombre",
                "label": "Razón Social / Nombre Comercial",
                "type": "string",
                "required": True,
                "placeholder": "Nombre del proveedor"
            },
            {
                "key": "tipo",
                "label": "Tipo de Proveedor",
                "type": "enum",
                "options": ["Natural", "Jurídico"],
                "required": True
            },
            {
                "key": "identificacion",
                "label": "Documento de Identificación",
                "type": "string",
                "required": True,
                "placeholder": "Documento de identificación",
                "dynamic_label": {
                    "Colombia": "Cédula o NIT",
                    "México": "RFC",
                    "Perú": "RUC",
                    "Chile": "RUT",
                    "Ecuador": "RUC",
                    "Argentina": "CUIT/CUIL",
                    "Costa Rica": "Cédula Jurídica",
                    "Panamá": "RUC",  
                    "República Dominicana": "RNC",
                    "Otro": "Documento de Identificación"
                }
            },
            {
                "key": "email",
                "label": "Correo Electrónico",
                "type": "email",
                "required": True,
                "placeholder": "email@proveedor.com"
            },
            {
                "key": "telefono",
                "label": "Teléfono de Contacto",
                "type": "string",
                "required": True
            },
            {
                "key": "direccion",
                "label": "Dirección Comercial",
                "type": "string",
                "required": True
            }
        ]
    },
    {
        "section": "clasificacion_actividad",
        "title": "Clasificación (Actividad del Proveedor)",
        "fields": [
            {
                "key": "importador",
                "label": "Importador",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "fabricante",
                "label": "Fabricante (Maquilante, laboratorio...)",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "distribuidor",
                "label": "Distribuidor/Comercializador",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "emprendedor",
                "label": "Emprendedor",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "otro_actividad",
                "label": "Otro",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "otro_actividad_desc",
                "label": "Especifique otro tipo de actividad",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "otro_actividad",
                    "value": True
                }
            },
            {
                "key": "validacion_clasificacion",
                "label": "Debe seleccionar al menos una clasificación",
                "type": "validation",
                "required": True,
                "validation_rule": "at_least_one_checkbox",
                "validation_fields": ["importador", "fabricante", "distribuidor", "emprendedor", "otro_actividad"]
            }
        ]
    },
    {
        "section": "requisitos_legales",
        "title": "Requisitos Legales",
        "fields": [
            {
                "key": "registrado_tributaria",
                "label": "¿Está registrado y vigente ante la autoridad tributaria?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "numero_tributario",
                "label": "Número de Registro Tributario",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "registrado_tributaria",
                    "value": "Sí"
                },
                "dynamic_label": {
                    "Colombia": "Número de RUT",
                    "México": "RFC",
                    "Perú": "Número de RUC",
                    "Chile": "Número de RUT",
                    "Ecuador": "Número de RUC",
                    "Argentina": "CUIT/CUIL",
                    "Costa Rica": "Cédula Jurídica",
                    "Panamá": "Número de RUC",
                    "República Dominicana": "RNC",
                    "Otro": "Número de Registro Tributario"
                }
            },
            {
                "key": "info_documentos_pais",
                "label": "Los siguientes documentos son requeridos según el país seleccionado:",
                "type": "info",
                "required": False
            },
            {
                "key": "documentos_dinamicos",
                "label": "Documentos Requeridos",
                "type": "dynamic_documents",
                "required": True,
                "documentos_por_pais": "DOCUMENTOS_POR_PAIS"
            }
        ]
    },
    {
        "section": "estados_financieros",
        "title": "Estados Financieros",
        "fields": [
            {
                "key": "tiene_estados_financieros",
                "label": "¿Cuenta con estados financieros del último año?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "balance_general",
                "label": "Balance General (PDF/XLSX)",
                "type": "file",
                "required": False,
                "depends_on": {
                    "field": "tiene_estados_financieros",
                    "value": "Sí"
                }
            },
            {
                "key": "estado_resultados",
                "label": "Estado de Resultados (PDF/XLSX)",
                "type": "file",
                "required": False,
                "depends_on": {
                    "field": "tiene_estados_financieros",
                    "value": "Sí"
                }
            },
            {
                "key": "flujo_efectivo",
                "label": "Flujo de Efectivo (PDF/XLSX)",
                "type": "file",
                "required": False,
                "depends_on": {
                    "field": "tiene_estados_financieros",
                    "value": "Sí"
                }
            }
        ]
    },
    {
        "section": "aspectos_administrativos_financieros",
        "title": "Aspectos Administrativos y Financieros",
        "fields": [
            {
                "key": "area_compras_cartera",
                "label": "¿Cuenta con área o responsable de compras y cartera?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "observaciones_compras",
                "label": "Observaciones sobre compras y cartera",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "area_compras_cartera",
                    "value": "Sí"
                }
            },
            {
                "key": "registros_contables",
                "label": "¿Maneja registros contables (internos o tercerizados)?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "observaciones_contables",
                "label": "Observaciones sobre registros contables",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "registros_contables",
                    "value": "Sí"
                }
            },
            {
                "key": "metodo_facturacion",
                "label": "Método de facturación actual",
                "type": "enum",
                "options": ["DIAN", "FEV", "CFDI", "e-Factura", "Otro"],
                "required": True
            },
            {
                "key": "otro_metodo_facturacion",
                "label": "Especifique otro método de facturación",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "metodo_facturacion",
                    "value": "Otro"
                }
            }
        ]
    },
    {
        "section": "experiencia_comercial",
        "title": "Experiencia Comercial",
        "fields": [
            {
                "key": "anos_experiencia",
                "label": "Años de experiencia en el sector",
                "type": "string",
                "required": True
            },
            {
                "key": "principales_clientes",
                "label": "Describa sus principales clientes",
                "type": "text",
                "required": True
            },
            {
                "key": "referencias_comerciales",
                "label": "Referencias Comerciales (PDF/JPG)",
                "type": "file",
                "required": False
            },
            {
                "key": "certificaciones_calidad",
                "label": "¿Cuenta con certificaciones de calidad?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "documentos_certificaciones",
                "label": "Documentos de Certificaciones (PDF/JPG)",
                "type": "file",
                "required": False,
                "depends_on": {
                    "field": "certificaciones_calidad",
                    "value": "Sí"
                }
            }
        ]
    },
    {
        "section": "capacidad_productiva",
        "title": "Capacidad Productiva",
        "fields": [
            {
                "key": "productos_servicios",
                "label": "Describa los productos/servicios que ofrece",
                "type": "text",
                "required": True
            },
            {
                "key": "capacidad_mensual",
                "label": "Capacidad de producción mensual",
                "type": "string",
                "required": True
            },
            {
                "key": "instalaciones_propias",
                "label": "¿Las instalaciones son propias?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "fotos_instalaciones",
                "label": "Fotos de las Instalaciones (JPG/PNG)",
                "type": "file",
                "required": True
            },
            {
                "key": "equipos_maquinaria",
                "label": "Listado de Equipos y Maquinaria (PDF/XLSX)",
                "type": "file",
                "required": False
            }
        ]
    },
    {
        "section": "procesos_empaque_embalaje",
        "title": "Procesos de Empaque y Embalaje",
        "fields": [
            {
                "key": "embalaje_adecuado",
                "label": "¿Realiza embalaje adecuado?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "observaciones_embalaje",
                "label": "Observaciones sobre embalaje adecuado",
                "type": "text",
                "required": False
            },
            {
                "key": "embalaje_acorde_producto",
                "label": "¿El embalaje está de acuerdo con el producto?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "observaciones_embalaje_producto",
                "label": "Observaciones sobre embalaje acorde al producto",
                "type": "text",
                "required": False
            },
            {
                "key": "sigue_condiciones_operaciones",
                "label": "¿Sigue condiciones definidas por operaciones?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "observaciones_condiciones",
                "label": "Observaciones sobre condiciones de operaciones",
                "type": "text",
                "required": False
            },
            {
                "key": "impresora_codigos_barras",
                "label": "¿Cuenta con impresora de códigos de barras?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "tecnologia_lectura_codigos",
                "label": "¿Cuenta con tecnología de lectura de códigos (láser, QR)?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "pistolas_lectoras",
                "label": "¿Tienen pistolas lectoras?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "fotos_empaque",
                "label": "Fotos de empaque (subida múltiple)",
                "type": "file",
                "required": False,
                "multiple": True
            }
        ]
    },
    {
        "section": "transporte_despacho",
        "title": "Transporte y Despacho",
        "fields": [
            {
                "key": "flota_propia",
                "label": "¿Dispone de flota propia?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "envia_ultima_milla",
                "label": "¿Envía en última milla?",
                "type": "enum",
                "options": ["Propia", "Operador", "No"],
                "required": True
            },
            {
                "key": "transportadoras_propias",
                "label": "¿Tiene transportadoras propias?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "lista_transportadoras",
                "label": "Lista de transportadoras",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "transportadoras_propias",
                    "value": "Sí"
                }
            },
            {
                "key": "modo_despacho",
                "label": "Modo de despacho",
                "type": "enum",
                "options": ["Dropi", "Proveedor", "Ambos"],
                "required": True
            },
            {
                "key": "horarios_recepcion_despacho",
                "label": "Horarios de recepción y despacho",
                "type": "text",
                "required": True
            }
        ]
    },
    {
        "section": "personal_capacidad_operativa",
        "title": "Personal y Capacidad Operativa",
        "fields": [
            {
                "key": "personas_almacenamiento",
                "label": "Nº de personas en almacenamiento/empaque",
                "type": "string",
                "required": True
            },
            {
                "key": "personas_administrativa",
                "label": "Nº de personas en área administrativa",
                "type": "string",
                "required": True
            },
            {
                "key": "observaciones_capacidad",
                "label": "Observaciones sobre capacidad",
                "type": "text",
                "required": True
            }
        ]
    },
    {
        "section": "sistemas_gestion_canales_venta",
        "title": "Sistemas de Gestión / Canales de Venta",
        "fields": [
            {
                "key": "sistema_inventarios",
                "label": "¿Sistema de gestión de inventarios?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "cual_sistema_inventarios",
                "label": "¿Cuál sistema de inventarios?",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "sistema_inventarios",
                    "value": "Sí"
                }
            },
            {
                "key": "wms",
                "label": "¿WMS?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "cual_wms",
                "label": "¿Cuál WMS?",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "wms",
                    "value": "Sí"
                }
            },
            {
                "key": "software_facturacion",
                "label": "Software de facturación",
                "type": "enum",
                "options": ["Siigo", "Alegra", "Zoho", "SAP", "Otro", "Ninguno"],
                "required": True
            },
            {
                "key": "otro_software_facturacion",
                "label": "Especifique otro software de facturación",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "software_facturacion",
                    "value": "Otro"
                }
            },
            {
                "key": "vende_punto_fisico",
                "label": "¿Vende en punto físico?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "ubicacion_punto_fisico",
                "label": "Ubicación del punto físico",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "vende_punto_fisico",
                    "value": "Sí"
                }
            },
            {
                "key": "marketplace_mercadolibre",
                "label": "MercadoLibre",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "marketplace_amazon",
                "label": "Amazon",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "marketplace_facebook",
                "label": "Facebook/Instagram",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "marketplace_tienda_online",
                "label": "Tienda Online Propia",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "marketplace_otro",
                "label": "Otro canal",
                "type": "checkbox",
                "required": False
            },
            {
                "key": "otro_canal_especificar",
                "label": "Especifique otro canal de venta",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "marketplace_otro",
                    "value": True
                }
            }
        ]
    },
    {
        "section": "ubicacion_tipo_local",
        "title": "Ubicación y Tipo de Local",
        "fields": [
            {
                "key": "tipo_instalacion",
                "label": "Tipo de instalación",
                "type": "enum",
                "options": ["Bodega", "Local", "Mixto", "Otro"],
                "required": True
            },
            {
                "key": "otro_tipo_instalacion",
                "label": "Especifique otro tipo de instalación",
                "type": "string",
                "required": False,
                "depends_on": {
                    "field": "tipo_instalacion",
                    "value": "Otro"
                }
            },
            {
                "key": "direccion_exacta",
                "label": "Dirección exacta",
                "type": "string",
                "required": True
            },
            {
                "key": "fotos_local",
                "label": "Fotos del local (hasta 3)",
                "type": "file",
                "required": False,
                "multiple": True,
                "max_files": 3
            }
        ]
    },
    {
        "section": "sostenibilidad_responsabilidad_social",
        "title": "Sostenibilidad y Responsabilidad Social",
        "fields": [
            {
                "key": "programa_sostenibilidad",
                "label": "Participación en programa de sostenibilidad",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "conocimiento_escalera",
                "label": "Conocimiento de Escalera de Sostenibilidad",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": True
            },
            {
                "key": "nivel_sostenibilidad",
                "label": "Nivel de sostenibilidad",
                "type": "enum",
                "options": ["Nivel 1", "Nivel 2", "Nivel 3", "Nivel 4", "No aplica"],
                "required": False,
                "depends_on": {
                    "field": "conocimiento_escalera",
                    "value": "Sí"
                }
            },
            {
                "key": "actividades_nivel1",
                "label": "Actividades nivel 1 - Describe las actividades básicas de sostenibilidad",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "nivel_sostenibilidad",
                    "value": "Nivel 1"
                }
            },
            {
                "key": "actividades_nivel2",
                "label": "Actividades nivel 2 - Describe las actividades intermedias de sostenibilidad",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "nivel_sostenibilidad",
                    "value": "Nivel 2"
                }
            },
            {
                "key": "actividades_nivel3",
                "label": "Actividades nivel 3 - Describe las actividades avanzadas de sostenibilidad",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "nivel_sostenibilidad",
                    "value": "Nivel 3"
                }
            },
            {
                "key": "actividades_nivel4",
                "label": "Actividades nivel 4 - Describe las actividades expertas de sostenibilidad",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "nivel_sostenibilidad",
                    "value": "Nivel 4"
                }
            }
        ]
    },
    {
        "section": "condiciones_generales_cumplimiento",
        "title": "Condiciones Generales de Cumplimiento",
        "fields": [
            {
                "key": "evaluacion_orden",
                "label": "Orden en las instalaciones",
                "type": "enum",
                "options": ["Excelente", "Bueno", "Regular", "Deficiente"],
                "required": True
            },
            {
                "key": "evaluacion_limpieza",
                "label": "Limpieza en las instalaciones",
                "type": "enum",
                "options": ["Excelente", "Bueno", "Regular", "Deficiente"],
                "required": True
            },
            {
                "key": "evaluacion_documentos",
                "label": "Organización de documentos",
                "type": "enum",
                "options": ["Excelente", "Bueno", "Regular", "Deficiente"],
                "required": True
            },
            {
                "key": "evaluacion_identificacion",
                "label": "Identificación de productos/áreas",
                "type": "enum",
                "options": ["Excelente", "Bueno", "Regular", "Deficiente"],
                "required": True
            },
            {
                "key": "observaciones_evaluacion",
                "label": "Observaciones adicionales de la evaluación",
                "type": "text",
                "required": False
            },
            {
                "key": "resultado_evaluacion",
                "label": "Resultado final",
                "type": "enum",
                "options": ["Aprobado", "Con observaciones", "Rechazado"],
                "required": True
            },
            {
                "key": "observaciones_resultado",
                "label": "Observaciones del resultado final",
                "type": "text",
                "required": False,
                "depends_on": {
                    "field": "resultado_evaluacion",
                    "value": "Con observaciones"
                }
            },
            {
                "key": "firma_evaluador",
                "label": "Firma digital del evaluador",
                "type": "string",
                "required": True,
                "placeholder": "Escriba su nombre completo como firma"
            },
            {
                "key": "cargo_evaluador",
                "label": "Cargo del evaluador",
                "type": "string",
                "required": True
            },
            {
                "key": "firma_representante",
                "label": "Firma digital del representante del proveedor",
                "type": "string",
                "required": True,
                "placeholder": "Escriba su nombre completo como firma"
            },
            {
                "key": "cargo_representante",
                "label": "Cargo del representante",
                "type": "string",
                "required": True
            },
            {
                "key": "fecha_evaluacion",
                "label": "Fecha de evaluación",
                "type": "date",
                "required": True,
                "default": "today"
            }
        ]
    }
] 