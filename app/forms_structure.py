# app/forms_structure.py

# Diccionario de ciudades por departamento
CIUDADES_POR_DEPARTAMENTO = {
    "Antioquia": ["Medellín", "Bello", "Envigado", "Itagüí", "Sabaneta", "La Estrella", "Caldas", "Copacabana", "Girardota", "Barbosa", "Rionegro", "Marinilla", "El Retiro", "Guatapé", "San Rafael", "San Carlos", "Yarumal", "Santa Rosa de Osos", "Turbo", "Apartadó", "Carepa", "Chigorodó", "Otra"],
    "Atlántico": ["Barranquilla", "Soledad", "Malambo", "Galapa", "Sabanagrande", "Palmar de Varela", "Santo Tomás", "Polonuevo", "Ponedera", "Candelaria", "Manatí", "Repelón", "Luruaco", "Sabanalarga", "Piojó", "Juan de Acosta", "Tubará", "Usiacurí", "Otra"],
    "Bolívar": ["Cartagena", "Turbaco", "Turbana", "Arjona", "Mahates", "San Juan Nepomuceno", "María La Baja", "Clemencia", "Santa Catalina", "Villanueva", "El Guamo", "Calamar", "San Jacinto", "San Jacinto del Cauca", "Magangué", "Pinillos", "Achí", "Montecristo", "San Martín de Loba", "Barranco de Loba", "Hatillo de Loba", "El Peñón", "Regidor", "Río Viejo", "Tiquisio", "Cicuco", "Mompós", "Córdoba", "Talaigua Nuevo", "Guamo", "Margarita", "San Fernando", "Otra"],
    "Boyacá": ["Tunja", "Duitama", "Sogamoso", "Chiquinquirá", "Paipa", "Villa de Leyva", "Nobsa", "Samacá", "Tibasosa", "Firavitoba", "Iza", "Cómbita", "Oicatá", "Chivatá", "Sora", "Soracá", "Siachoque", "Toca", "Cucaita", "Motavita", "Chíquiza", "Jenesano", "Nuevo Colón", "Ramiriquí", "Ciénega", "Ráquira", "Sutamarchán", "Tinjacá", "Villa de San Diego de Ubaté", "Guachetá", "Lenguazaque", "Cucunubá", "Suesca", "Sesquilé", "Machetá", "Tibiritá", "Villapinzón", "Chocontá", "Sáchica", "Sutatenza", "Tenza", "La Capilla", "Turmequé", "Úmbita", "Ventaquemada", "Viracachá", "Rondón", "Berbeo", "Miraflores", "Páez", "San Eduardo", "Zetaquira", "Pajarito", "Labranzagrande", "Paya", "Pisba", "Socha", "Tasco", "Gámeza", "Topagá", "Tópaga", "Corrales", "Gachantivá", "Otanche", "Cucaita", "Chíquiza", "Jenesano", "Nuevo Colón", "Ramiriquí", "Ciénega", "Ráquira", "Sutamarchán", "Tinjacá", "Villa de San Diego de Ubaté", "Guachetá", "Lenguazaque", "Cucunubá", "Suesca", "Sesquilé", "Machetá", "Tibiritá", "Villapinzón", "Chocontá", "Sáchica", "Sutatenza", "Tenza", "La Capilla", "Turmequé", "Úmbita", "Ventaquemada", "Viracachá", "Rondón", "Berbeo", "Miraflores", "Páez", "San Eduardo", "Zetaquira", "Pajarito", "Labranzagrande", "Paya", "Pisba", "Socha", "Tasco", "Gámeza", "Topagá", "Tópaga", "Corrales", "Gachantivá", "Otanche", "Otra"],
    "Caldas": ["Manizales", "La Dorada", "Chinchiná", "Villamaría", "Neira", "Palestina", "Aguadas", "Pácora", "Salamina", "Aranzazu", "Filadelfia", "Marmato", "Supía", "Riosucio", "Anserma", "Belalcázar", "Risaralda", "San José", "Viterbo", "Marquetalia", "Marulanda", "Pensilvania", "Manzanares", "Victoria", "Norcasia", "Samaná", "La Merced", "Otra"],
    "Caquetá": ["Florencia", "San Vicente del Caguán", "Cartagena del Chairá", "Solano", "Albania", "Belén de los Andaquíes", "El Paujil", "La Montañita", "Milán", "Morelia", "Puerto Rico", "San José del Fragua", "Valparaíso", "Otra"],
    "Casanare": ["Yopal", "Aguazul", "Tauramena", "Villanueva", "Monterrey", "Pore", "Sabanalarga", "Nunchía", "San Luis de Palenque", "Trinidad", "Paz de Ariporo", "Hato Corozal", "Sácama", "La Salina", "Chámeza", "Recetor", "Otra"],
    "Cauca": ["Popayán", "Santander de Quilichao", "Patía", "Puerto Tejada", "Piendamó", "El Tambo", "Cajibío", "Timbío", "Sotará", "Inzá", "Páez", "Silvia", "Totoró", "Puracé", "Almaguer", "La Vega", "Balboa", "Argelia", "Jambaló", "Mercaderes", "Florencia", "Sucre", "Bolívar", "Guapi", "Timbiquí", "López de Micay", "Otra"],
    "Cesar": ["Valledupar", "Aguachica", "Agustín Codazzi", "La Jagua de Ibirico", "Chimichagua", "Curumaní", "El Copey", "El Paso", "La Paz", "Manaure Balcón del Cesar", "Pailitas", "Pelaya", "Pueblo Bello", "Río de Oro", "San Alberto", "San Diego", "San Martín", "Tamalameque", "Becerril", "Bosconia", "Chiriguaná", "Astrea", "Gamarra", "González", "La Gloria", "Manaure", "Otra"],
    "Chocó": ["Quibdó", "Istmina", "Tadó", "Condoto", "El Carmen de Atrato", "Lloró", "Medio Atrato", "Medio Baudó", "Medio San Juan", "Nóvita", "Río Iró", "Río Quito", "San José del Palmar", "Sipí", "Unguía", "Acandí", "Alto Baudó", "Bagadó", "Bajo Baudó", "Bojayá", "Cértegui", "Carmen del Darién", "Juradó", "Litoral del San Juan", "Nuquí", "Río Sucio", "Unión Panamericana", "Otra"],
    "Córdoba": ["Montería", "Cereté", "Sahagún", "Lorica", "Tierralta", "Montelíbano", "Planeta Rica", "Chinú", "San Andrés de Sotavento", "Ayapel", "Puerto Libertador", "San Pelayo", "Ciénaga de Oro", "San Carlos", "Pueblo Nuevo", "Valencia", "Momil", "San Antero", "San Bernardo del Viento", "Moñitos", "Los Córdobas", "Purísima", "Santa Cruz de Lorica", "Otra"],
    "Cundinamarca": ["Bogotá", "Soacha", "Facatativá", "Zipaquirá", "Chía", "Girardot", "Mosquera", "Madrid", "Funza", "Fusagasugá", "Cajicá", "Tocancipá", "Sibaté", "La Calera", "Cota", "Gachancipá", "Cogua", "Nemocón", "Sopó", "Tabio", "Tenjo", "Cota", "La Calera", "Gachancipá", "Cogua", "Nemocón", "Sopó", "Tabio", "Tenjo", "Subachoque", "Pacho", "Villeta", "Guaduas", "Caparrapí", "Puerto Salgar", "Honda", "Mariquita", "Fresno", "Herveo", "Líbano", "Murillo", "Casabianca", "Villahermosa", "Cajamarca", "Ibagué", "Alvarado", "Anzoátegui", "Coyaima", "Espinal", "Flandes", "Guamo", "Melgar", "Natagaima", "Ortega", "Piedras", "Purificación", "Saldaña", "San Luis", "Valle de San Juan", "Villa Rica", "Otra"],
    "Guainía": ["Inírida", "Barranco Minas", "Mapiripana", "San Felipe", "Puerto Colombia", "La Guadalupe", "Cacahual", "Pana Pana", "Morichal", "Otra"],
    "Guaviare": ["San José del Guaviare", "Calamar", "El Retorno", "Miraflores", "Otra"],
    "Huila": ["Neiva", "Pitalito", "Garzón", "La Plata", "Campoalegre", "Palermo", "Aipe", "Villavieja", "Tello", "Teruel", "Yaguará", "Tesalia", "Agrado", "Altamira", "Elías", "Isnos", "Oporapa", "Saladoblanco", "San Agustín", "Timaná", "Acevedo", "Algeciras", "Baraya", "Colombia", "Hobo", "Iquira", "Nátaga", "Paicol", "Rivera", "Santa María", "Suaza", "Tarqui", "Otra"],
    "La Guajira": ["Riohacha", "Maicao", "Uribia", "Manaure", "Fonseca", "Barrancas", "San Juan del Cesar", "Villanueva", "El Molino", "Urumita", "La Jagua del Pilar", "Hatonuevo", "Distracción", "Albania", "Dibulla", "Otra"],
    "Magdalena": ["Santa Marta", "Ciénaga", "Fundación", "Aracataca", "El Retén", "Zona Bananera", "Pivijay", "Plato", "Salamina", "Remolino", "Sitionuevo", "Tenerife", "Zapayán", "Chibolo", "Nueva Granada", "Algarrobo", "Concordia", "Pedraza", "Pijiño del Carmen", "San Sebastián de Buenavista", "San Zenón", "Santa Ana", "Santa Bárbara de Pinto", "Sabanas de San Ángel", "Otra"],
    "Meta": ["Villavicencio", "Acacías", "Granada", "Puerto López", "Puerto Gaitán", "Puerto Lleras", "Puerto Concordia", "Mapiripán", "Vista Hermosa", "San Martín", "El Castillo", "El Dorado", "Fuente de Oro", "Cubarral", "Lejanías", "San Carlos de Guaroa", "San Juan de Arama", "Castilla la Nueva", "San Luis de Cubarral", "Otra"],
    "Nariño": ["Pasto", "Tumaco", "Ipiales", "La Unión", "Túquerres", "El Charco", "Francisco Pizarro", "La Tola", "Mosquera", "Olaya Herrera", "Roberto Payán", "Santa Bárbara", "Magüí Payán", "Mallama", "Ricaurte", "Sapuyes", "Taminango", "Aldana", "Contadero", "Córdoba", "Cuaspud", "Cumbal", "Funes", "Guachucal", "Gualmatán", "Iles", "Imués", "Jamuya", "Linares", "Los Andes", "Mallama", "Ospina", "Policarpa", "Potosí", "Providencia", "Puerres", "Pupiales", "Ricaurte", "Samaniego", "San Bernardo", "San Lorenzo", "San Pablo", "San Pedro de Cartago", "Sandoná", "Santa Cruz", "Sapuyes", "Taminango", "Tangua", "Túquerres", "Yacuanquer", "Otra"],
    "Norte de Santander": ["Cúcuta", "Ocaña", "Pamplona", "Villa del Rosario", "Los Patios", "El Zulia", "Sardinata", "Tibú", "La Playa", "Hacarí", "San Calixto", "La Esperanza", "El Tarra", "Teorama", "Convención", "El Carmen", "San Cayetano", "Santiago", "Villa Caro", "Cácota", "Mutiscua", "Chinácota", "Ragonvalia", "Herrán", "Toledo", "Labateca", "Bochalema", "Durania", "Arboledas", "Cucutilla", "Gramalote", "Lourdes", "Salazar", "Silos", "Otra"],
    "Putumayo": ["Mocoa", "Puerto Asís", "Orito", "Valle del Guamuéz", "San Miguel", "Colón", "Sibundoy", "Santiago", "Villagarzón", "Puerto Caicedo", "Puerto Guzmán", "Leguízamo", "Otra"],
    "Quindío": ["Armenia", "Calarcá", "La Tebaida", "Montenegro", "Quimbaya", "Circasia", "Salento", "Pijao", "Córdoba", "Buenavista", "Filandia", "Génova", "Otra"],
    "Risaralda": ["Pereira", "Dosquebradas", "Santa Rosa de Cabal", "La Virginia", "Belén de Umbría", "Marsella", "Pueblo Rico", "Quinchía", "Guática", "Santuario", "Mistrató", "Apía", "Balboa", "La Celia", "Otra"],
    "San Andrés y Providencia": ["San Andrés", "Providencia y Santa Catalina", "Otra"],
    "Santander": ["Bucaramanga", "Floridablanca", "Girón", "Piedecuesta", "Barrancabermeja", "San Gil", "Málaga", "Socorro", "Oiba", "Puerto Wilches", "Puerto Parra", "Sabana de Torres", "Rionegro", "Matanza", "Capitanejo", "San Vicente de Chucurí", "El Playón", "Lebrija", "Los Santos", "Villanueva", "Betulia", "Galán", "Zapatoca", "Jordán", "Confines", "Mogotes", "Ocamonte", "Coromoro", "Curití", "El Guacamayo", "El Peñón", "Enciso", "Guaca", "Guadalupe", "Guapotá", "Hato", "Jesús María", "La Belleza", "Landázuri", "La Paz", "Macaravita", "Matanza", "Mogotes", "Molagavita", "Ocamonte", "Oiba", "Onzaga", "Palmar", "Palmas del Socorro", "Páramo", "Piedecuesta", "Pinchote", "Puente Nacional", "Puerto Parra", "Puerto Wilches", "Rionegro", "Sabana de Torres", "San Andrés", "San Benito", "San Gil", "San Joaquín", "San José de Miranda", "San Miguel", "San Vicente de Chucurí", "Santa Bárbara", "Santa Helena del Opón", "Simacota", "Suaita", "Sucre", "Suratá", "Tona", "Valle de San José", "Vélez", "Vetas", "Villanueva", "Zapatoca", "Otra"],
    "Sucre": ["Sincelejo", "Corozal", "Sampués", "San Marcos", "Coveñas", "Tolú", "San Onofre", "Palmito", "Los Palmitos", "Morroa", "Ovejas", "Chalán", "Colosó", "Toluviejo", "San Antonio de Palmito", "San Juan de Betulia", "Sincé", "Buenavista", "Caimito", "La Unión", "Majagual", "San Benito Abad", "San Luis de Sincé", "Santiago de Tolú", "Sucre", "Otra"],
    "Tolima": ["Ibagué", "Espinal", "Honda", "Mariquita", "Líbano", "Melgar", "Fresno", "Guamo", "Purificación", "Natagaima", "Coyaima", "Ortega", "Piedras", "Saldaña", "Valle de San Juan", "Villa Rica", "Cajamarca", "Alvarado", "Anzoátegui", "Flandes", "Prado", "Rovira", "San Luis", "Villarrica", "Ambalema", "Armero", "Casabianca", "Chaparral", "Coello", "Cunday", "Dolores", "Falan", "Flandes", "Fresno", "Guamo", "Herveo", "Honda", "Icononzo", "Lérida", "Líbano", "Mariquita", "Melgar", "Murillo", "Natagaima", "Ortega", "Palocabildo", "Piedras", "Planadas", "Prado", "Purificación", "Rioblanco", "Roncesvalles", "Rovira", "Saldaña", "San Antonio", "San Luis", "Santa Isabel", "Suárez", "Valle de San Juan", "Venadillo", "Villahermosa", "Villarrica", "Otra"],
    "Valle del Cauca": ["Cali", "Buenaventura", "Palmira", "Tuluá", "Buga", "Cartago", "Jamundí", "Yumbo", "Florida", "Pradera", "Candelaria", "Vijes", "Ginebra", "Zarzal", "El Cerrito", "Roldanillo", "La Unión", "Sevilla", "Caicedonia", "Guacarí", "Dagua", "Andalucía", "Bugalagrande", "Trujillo", "Riofrío", "Alcalá", "Ansermanuevo", "Bolívar", "El Águila", "El Cairo", "El Dovio", "La Victoria", "Obando", "Restrepo", "Toro", "Ulloa", "Versalles", "Zarzal", "Otra"],
    "Vaupés": ["Mitú", "Carurú", "Pacoa", "Taraira", "Papunaua", "Yavaraté", "Otra"],
    "Vichada": ["Puerto Carreño", "Cumaribo", "La Primavera", "Santa Rosalía", "Otra"]
}

# Configuración de documentos por país
DOCUMENTOS_POR_PAIS = {
    "Colombia": [
        {
            "key": "certificado_existencia",
            "label": "Certificado de Existencia y Representación Legal",
            "type": "file",
            "required": False,
            "description": "Expedido por la Cámara de Comercio"
        },
        {
            "key": "rut",
            "label": "RUT - Registro Único Tributario", 
            "type": "file",
            "required": False,
            "description": "Documento vigente de la DIAN"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file", 
            "required": False,
            "description": "Documento de identidad vigente"
        }
    ],
    "México": [
        {
            "key": "acta_constitutiva",
            "label": "Acta Constitutiva",
            "type": "file",
            "required": False,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "rfc",
            "label": "RFC - Registro Federal de Contribuyentes",
            "type": "file",
            "required": False,
            "description": "Documento del SAT vigente"
        },
        {
            "key": "identificacion_representante",
            "label": "INE/IFE del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Identificación oficial vigente"
        }
    ],
    "Perú": [
        {
            "key": "escritura_publica",
            "label": "Escritura Pública de Constitución",
            "type": "file",
            "required": False,
            "description": "Documento notarial de constitución"
        },
        {
            "key": "ruc",
            "label": "RUC - Registro Único de Contribuyentes",
            "type": "file",
            "required": False,
            "description": "Documento de SUNAT vigente"
        },
        {
            "key": "dni_representante",
            "label": "DNI del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Documento nacional de identidad"
        }
    ],
    "Chile": [
        {
            "key": "escritura_constitucion",
            "label": "Escritura de Constitución",
            "type": "file",
            "required": False,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "rut_empresa",
            "label": "RUT de la Empresa",
            "type": "file",
            "required": False,
            "description": "Documento del SII vigente"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula de Identidad del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Cédula de identidad vigente"
        }
    ],
    "Ecuador": [
        {
            "key": "escritura_constitucion",
            "label": "Escritura de Constitución",
            "type": "file",
            "required": False,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "ruc",
            "label": "RUC Ecuador",
            "type": "file",
            "required": False,
            "description": "Registro Único de Contribuyentes del SRI"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Cédula de identidad ecuatoriana"
        }
    ],
    "Argentina": [
        {
            "key": "estatuto_social",
            "label": "Estatuto Social",
            "type": "file",
            "required": False,
            "description": "Estatuto social inscrito"
        },
        {
            "key": "cuit",
            "label": "CUIT",
            "type": "file",
            "required": False,
            "description": "Clave Única de Identificación Tributaria"
        },
        {
            "key": "dni_representante",
            "label": "DNI del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Documento nacional de identidad"
        }
    ],
    "Costa Rica": [
        {
            "key": "escritura_constitucion",
            "label": "Escritura de Constitución",
            "type": "file",
            "required": False,
            "description": "Escritura pública de constitución"
        },
        {
            "key": "cedula_juridica",
            "label": "Cédula Jurídica",
            "type": "file",
            "required": False,
            "description": "Cédula jurídica vigente"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Cédula de identidad costarricense"
        }
    ],
    "Panamá": [
        {
            "key": "pacto_social",
            "label": "Pacto Social",
            "type": "file",
            "required": False,
            "description": "Escritura de constitución de la sociedad"
        },
        {
            "key": "ruc",
            "label": "RUC Panamá",
            "type": "file",
            "required": False,
            "description": "Registro Único de Contribuyentes de la DGI"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Cédula de identidad panameña"
        }
    ],
    "República Dominicana": [
        {
            "key": "estatutos_sociales",
            "label": "Estatutos Sociales",
            "type": "file",
            "required": False,
            "description": "Estatutos constitutivos de la empresa"
        },
        {
            "key": "rnc",
            "label": "RNC - Registro Nacional del Contribuyente",
            "type": "file",
            "required": False,
            "description": "Documento de la DGII vigente"
        },
        {
            "key": "cedula_representante",
            "label": "Cédula del Representante Legal",
            "type": "file",
            "required": False,
            "description": "Cédula de identidad dominicana"
        }
    ],
    "Otro": [
        {
            "key": "documento_constitucion",
            "label": "Documento de Constitución/Registro",
            "type": "file",
            "required": False,
            "description": "Documento oficial de constitución de la empresa"
        },
        {
            "key": "registro_tributario",
            "label": "Registro Tributario Nacional",
            "type": "file",
            "required": False,
            "description": "Documento de registro ante autoridad tributaria"
        },
        {
            "key": "identificacion_representante",
            "label": "Identificación del Representante Legal",
            "type": "file",
            "required": False,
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
                "required": False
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
                "required": False,
                "placeholder": "Nombre del proveedor"
            },
            {
                "key": "tipo",
                "label": "Tipo de Proveedor",
                "type": "enum",
                "options": ["Natural", "Jurídico"],
                "required": False
            },
            {
                "key": "identificacion",
                "label": "Documento de Identificación",
                "type": "string",
                "required": False,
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
                "required": False,
                "placeholder": "email@proveedor.com"
            },
            {
                "key": "telefono",
                "label": "Teléfono de Contacto",
                "type": "string",
                "required": False
            },
            {
                "key": "direccion",
                "label": "Dirección Comercial",
                "type": "string",
                "required": False
            },
            {
                "key": "id_bodega",
                "label": "ID de Bodega Dropi",
                "type": "string",
                "required": False
            },
            {
                "key": "departamento",
                "label": "Departamento",
                "type": "enum",
                "options": list(CIUDADES_POR_DEPARTAMENTO.keys()),
                "required": False
            },
            {
                "key": "ciudad",
                "label": "Ciudad",
                "type": "enum",
                "options": [],
                "required": False,
                "depends_on": {
                    "field": "departamento",
                    "value": "dynamic"
                }
            },
            {
                "key": "direccion_valida",
                "label": "¿La dirección física coincide con la plataforma?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "visita_efectiva",
                "label": "¿Se pudo realizar la visita?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "evidencia_direccion",
                "label": "Evidencia de la Dirección Física",
                "type": "file",
                "accept": ["jpg", "png", "pdf"],
                "required": False
            },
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
                "required": False,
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
                "required": False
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
                "required": False,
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
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
            },
            {
                "key": "principales_clientes",
                "label": "Describa sus principales clientes",
                "type": "text",
                "required": False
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
                "required": False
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
                "required": False
            },
            {
                "key": "capacidad_mensual",
                "label": "Capacidad de producción mensual",
                "type": "string",
                "required": False
            },
            {
                "key": "instalaciones_propias",
                "label": "¿Las instalaciones son propias?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "fotos_instalaciones",
                "label": "Fotos de las Instalaciones (JPG/PNG)",
                "type": "file",
                "required": False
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
                "key": "id_producto_auditado",
                "label": "ID de producto auditado (stock aleatorio)",
                "type": "string",
                "required": False
            },
            {
                "key": "embalaje_adecuado",
                "label": "¿Realiza embalaje adecuado?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
            },
            {
                "key": "tecnologia_lectura_codigos",
                "label": "¿Cuenta con tecnología de lectura de códigos (láser, QR)?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "pistolas_lectoras",
                "label": "¿Tienen pistolas lectoras?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "fotos_empaque",
                "label": "Fotos de empaque (subida múltiple)",
                "type": "file",
                "required": False,
                "multiple": True
            },
            {
                "key": "evidencia_producto",
                "label": "Evidencia fotográfica del producto auditado",
                "type": "file",
                "accept": ["jpg", "png"],
                "required": False
            }
        ]
    },
    {
        "section": "transporte_despacho",
        "title": "Transporte y Despacho",
        "fields": [
            {
                "key": "cuenta_con_zona_de_recepcion",
                "label": "¿Cuenta con zona de recepción de mercancía?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "evidencia_zona_recepcion",
                "label": "Evidencia de la zona de recepción",
                "type": "file",
                "accept": ["jpg", "png", "pdf"],
                "required": False
            },
            {
                "key": "cuenta_con_zona_de_alistamiento",
                "label": "¿Cuenta con zona de alistamiento de mercancía?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "evidencia_zona_alistamiento",
                "label": "Evidencia de la zona de alistamiento",
                "type": "file",
                "accept": ["jpg", "png", "pdf"],
                "required": False
            },
            {
                "key": "cuenta_con_zona_de_despacho",
                "label": "¿Cuenta con zona de despacho de mercancía y expedición?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "evidencia_zona_despacho",
                "label": "Evidencia de la zona de despacho",
                "type": "file",
                "accept": ["jpg", "png", "pdf"],
                "required": False
            },
            {
                "key": "cuenta_con_inventario_visible",
                "label": "¿Cuenta con inventario visible para despacho?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "flota_propia",
                "label": "¿Dispone de flota propia?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
            },
            {
                "key": "envia_ultima_milla",
                "label": "¿Envía en última milla?",
                "type": "enum",
                "options": ["Propia", "Operador", "No"],
                "required": False
            },
            {
                "key": "transportadoras_propias",
                "label": "¿Tiene transportadoras propias?",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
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
                "required": False
            },
            {
                "key": "horarios_recepcion_despacho",
                "label": "Horarios de recepción y despacho",
                "type": "text",
                "required": False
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
                "required": False
            },
            {
                "key": "personas_administrativa",
                "label": "Nº de personas en área administrativa",
                "type": "string",
                "required": False
            },
            {
                "key": "observaciones_capacidad",
                "label": "Observaciones sobre capacidad",
                "type": "text",
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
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
                "required": False
            },
            {
                "key": "conocimiento_escalera",
                "label": "Conocimiento de Escalera de Sostenibilidad",
                "type": "enum",
                "options": ["Sí", "No"],
                "required": False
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
                "required": False
            },
            {
                "key": "evaluacion_limpieza",
                "label": "Limpieza en las instalaciones",
                "type": "enum",
                "options": ["Excelente", "Bueno", "Regular", "Deficiente"],
                "required": False
            },
            {
                "key": "evaluacion_documentos",
                "label": "Organización de documentos",
                "type": "enum",
                "options": ["Excelente", "Bueno", "Regular", "Deficiente"],
                "required": False
            },
            {
                "key": "evaluacion_identificacion",
                "label": "Identificación de productos/áreas",
                "type": "enum",
                "options": ["Excelente", "Bueno", "Regular", "Deficiente"],
                "required": False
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
                "required": False
            },
            {
                "key": "calificacion_general",
                "label": "Calificación general de la auditoría (1–5)",
                "type": "enum",
                "options": ["1", "2", "3", "4", "5"],
                "required": False
            },
            {
                "key": "observaciones_generales",
                "label": "Observaciones generales del auditor",
                "type": "text",
                "required": False
            },
            {
                "key": "nombre_evaluador",
                "label": "Nombre del evaluador",
                "type": "string",
                "required": False,
                "placeholder": "Escriba su nombre completo como firma"
            },
            {
                "key": "cargo_evaluador",
                "label": "Cargo del evaluador",
                "type": "string",
                "required": False
            },
            {
                "key": "nombre_representante",
                "label": "Nombre del representante del proveedor",
                "type": "string",
                "required": False,
                "placeholder": "Escriba su nombre completo como firma"
            },
            {
                "key": "cargo_representante",
                "label": "Cargo del representante",
                "type": "string",
                "required": False
            },
            {
                "key": "fecha_evaluacion",
                "label": "Fecha de evaluación",
                "type": "date",
                "required": False,
                "default": "today"
            }
        ]
    }
] 