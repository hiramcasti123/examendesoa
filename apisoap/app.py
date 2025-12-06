"""
API SOAP para gestión de Alumnos - Proyecto Universitario (Examen)
Autor: Sistema de gestión universitaria
Descripción: Servicio SOAP con endpoints JSON Bridge para frontend web
Incluye: crear_alumno, eliminar_alumno (con validación), CORS habilitado
"""

from flask import Flask, request, Response, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import xml.etree.ElementTree as ET

# ============================================================================
# CONFIGURACIÓN DE CREDENCIALES DE BASE DE DATOS
# ============================================================================
# ⚠️ IMPORTANTE: Modifica estas variables con tus credenciales locales de MySQL
DB_HOST = 'localhost'
DB_USER = 'root'              # ← Usuario de MySQL
DB_PASSWORD = ''              # ← Contraseña de MySQL (vacía por defecto)
DB_NAME = 'universidad_db'
# ============================================================================


def obtener_conexion():
    """
    Establece y retorna una conexión a la base de datos MySQL
    """
    try:
        conexion = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,           # ← Usuario de MySQL
            password=DB_PASSWORD,   # ← Contraseña de MySQL
            database=DB_NAME
        )
        if conexion.is_connected():
            return conexion
    except Error as e:
        print(f"Error al conectar a MySQL: {e}")
        return None


def crear_alumno_logica(nombre, matricula, carrera):
    """
    Crea un nuevo alumno en la base de datos
    
    Parámetros:
        nombre (str): Nombre completo del alumno
        matricula (str): Matrícula única del alumno
        carrera (str): Carrera que cursa el alumno
        
    Retorna:
        dict: {'success': bool, 'message': str}
    """
    conexion = obtener_conexion()
    
    if conexion is None:
        return {
            'success': False,
            'message': "Error: No se pudo conectar a la base de datos"
        }
    
    try:
        cursor = conexion.cursor()
        query = "INSERT INTO alumnos (nombre, matricula, carrera) VALUES (%s, %s, %s)"
        valores = (nombre, matricula, carrera)
        
        cursor.execute(query, valores)
        conexion.commit()
        
        mensaje = f"Alumno '{nombre}' con matrícula '{matricula}' creado exitosamente"
        
        cursor.close()
        conexion.close()
        
        return {
            'success': True,
            'message': mensaje
        }
        
    except Error as e:
        if conexion:
            conexion.close()
        return {
            'success': False,
            'message': f"Error al crear alumno: {str(e)}"
        }


def eliminar_alumno_logica(matricula):
    """
    Elimina un alumno de la base de datos
    
    LÓGICA OBLIGATORIA DEL EXAMEN:
    1. Primero hace SELECT para verificar si la matrícula existe
    2. Si existe, hace DELETE
    3. Si no existe, devuelve error indicando que no se encontró
    
    Parámetros:
        matricula (str): Matrícula del alumno a eliminar
        
    Retorna:
        dict: {'success': bool, 'message': str}
    """
    conexion = obtener_conexion()
    
    if conexion is None:
        return {
            'success': False,
            'message': "Error: No se pudo conectar a la base de datos"
        }
    
    try:
        cursor = conexion.cursor()
        
        # PASO 1: SELECT para verificar si existe la matrícula
        query_select = "SELECT id, nombre FROM alumnos WHERE matricula = %s"
        cursor.execute(query_select, (matricula,))
        resultado = cursor.fetchone()
        
        # PASO 2: Verificar si se encontró el alumno
        if resultado is None:
            cursor.close()
            conexion.close()
            return {
                'success': False,
                'message': f"Error: No se encontró ningún alumno con la matrícula '{matricula}'"
            }
        
        # PASO 3: Si existe, proceder con el DELETE
        alumno_id = resultado[0]
        alumno_nombre = resultado[1]
        
        query_delete = "DELETE FROM alumnos WHERE matricula = %s"
        cursor.execute(query_delete, (matricula,))
        conexion.commit()
        
        mensaje = f"Alumno '{alumno_nombre}' con matrícula '{matricula}' eliminado exitosamente"
        
        cursor.close()
        conexion.close()
        
        return {
            'success': True,
            'message': mensaje
        }
        
    except Error as e:
        if conexion:
            conexion.close()
        return {
            'success': False,
            'message': f"Error al eliminar alumno: {str(e)}"
        }


# ============================================================================
# CREAR LA APLICACIÓN FLASK CON CORS
# ============================================================================
app = Flask(__name__)
# Habilitar CORS para permitir peticiones desde el frontend web
CORS(app)


# ============================================================================
# ENDPOINTS JSON BRIDGE (Para el frontend web)
# ============================================================================

@app.route('/api/puente/crear', methods=['POST'])
def puente_crear():
    """
    Endpoint JSON Bridge para crear alumno
    Recibe JSON y devuelve JSON
    
    Request JSON:
    {
        "nombre": "Juan Pérez",
        "matricula": "12345",
        "carrera": "Ingeniería"
    }
    """
    try:
        datos = request.get_json()
        
        # Validar que se recibieron todos los campos
        if not datos or 'nombre' not in datos or 'matricula' not in datos or 'carrera' not in datos:
            return jsonify({
                'success': False,
                'message': 'Error: Faltan campos requeridos (nombre, matricula, carrera)'
            }), 400
        
        # Llamar a la lógica de crear alumno
        resultado = crear_alumno_logica(
            datos['nombre'],
            datos['matricula'],
            datos['carrera']
        )
        
        status_code = 200 if resultado['success'] else 400
        return jsonify(resultado), status_code
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en el servidor: {str(e)}'
        }), 500


@app.route('/api/puente/eliminar', methods=['POST'])
def puente_eliminar():
    """
    Endpoint JSON Bridge para eliminar alumno
    Recibe JSON y devuelve JSON
    
    Request JSON:
    {
        "matricula": "12345"
    }
    """
    try:
        datos = request.get_json()
        
        # Validar que se recibió la matrícula
        if not datos or 'matricula' not in datos:
            return jsonify({
                'success': False,
                'message': 'Error: Falta el campo requerido (matricula)'
            }), 400
        
        # Llamar a la lógica de eliminar alumno
        resultado = eliminar_alumno_logica(datos['matricula'])
        
        status_code = 200 if resultado['success'] else 404
        return jsonify(resultado), status_code
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en el servidor: {str(e)}'
        }), 500


@app.route('/api/puente/listar', methods=['GET'])
def puente_listar():
    """
    Endpoint JSON Bridge para listar todos los alumnos
    Devuelve JSON con la lista de alumnos
    
    Response JSON:
    [
        {
            "id": 1,
            "nombre": "Juan Pérez",
            "matricula": "12345",
            "carrera": "Ingeniería"
        }
    ]
    """
    conexion = obtener_conexion()
    
    if conexion is None:
        return jsonify({
            'success': False,
            'message': 'Error: No se pudo conectar a la base de datos',
            'alumnos': []
        }), 500
    
    try:
        cursor = conexion.cursor(dictionary=True)
        query = "SELECT id, nombre, matricula, carrera FROM alumnos ORDER BY id DESC"
        cursor.execute(query)
        alumnos = cursor.fetchall()
        
        cursor.close()
        conexion.close()
        
        return jsonify(alumnos), 200
        
    except Error as e:
        if conexion:
            conexion.close()
        return jsonify({
            'success': False,
            'message': f'Error al listar alumnos: {str(e)}',
            'alumnos': []
        }), 500


# ============================================================================
# SERVICIO SOAP
# ============================================================================

@app.route('/soap', methods=['POST'])
def soap_service():
    """
    Endpoint para el servicio SOAP
    Soporta: crear_alumno y eliminar_alumno
    """
    try:
        # Parsear el XML del request
        soap_request = request.data.decode('utf-8')
        root = ET.fromstring(soap_request)
        
        # Namespaces
        namespaces = {
            'soap': 'http://schemas.xmlsoap.org/soap/envelope/',
            'tns': 'universidad.soap.alumnos'
        }
        
        # Buscar el método llamado
        body = root.find('soap:Body', namespaces)
        
        # ========== MÉTODO: crear_alumno ==========
        crear_elem = body.find('.//tns:crear_alumno', namespaces) or body.find('.//crear_alumno')
        if crear_elem is not None:
            nombre = crear_elem.find('.//nombre').text if crear_elem.find('.//nombre') is not None else ''
            matricula = crear_elem.find('.//matricula').text if crear_elem.find('.//matricula') is not None else ''
            carrera = crear_elem.find('.//carrera').text if crear_elem.find('.//carrera') is not None else ''
            
            resultado = crear_alumno_logica(nombre, matricula, carrera)
            
            response_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" xmlns:tns="universidad.soap.alumnos">
    <soap:Body>
        <tns:crear_alumnoResponse>
            <tns:crear_alumnoResult>
                <tns:success>{str(resultado['success']).lower()}</tns:success>
                <tns:message>{resultado['message']}</tns:message>
            </tns:crear_alumnoResult>
        </tns:crear_alumnoResponse>
    </soap:Body>
</soap:Envelope>"""
            
            return Response(response_xml, mimetype='text/xml')
        
        # ========== MÉTODO: eliminar_alumno ==========
        eliminar_elem = body.find('.//tns:eliminar_alumno', namespaces) or body.find('.//eliminar_alumno')
        if eliminar_elem is not None:
            matricula = eliminar_elem.find('.//matricula').text if eliminar_elem.find('.//matricula') is not None else ''
            
            resultado = eliminar_alumno_logica(matricula)
            
            response_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" xmlns:tns="universidad.soap.alumnos">
    <soap:Body>
        <tns:eliminar_alumnoResponse>
            <tns:eliminar_alumnoResult>
                <tns:success>{str(resultado['success']).lower()}</tns:success>
                <tns:message>{resultado['message']}</tns:message>
            </tns:eliminar_alumnoResult>
        </tns:eliminar_alumnoResponse>
    </soap:Body>
</soap:Envelope>"""
            
            return Response(response_xml, mimetype='text/xml')
        
        # Método no encontrado
        error_xml = """<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
    <soap:Body>
        <soap:Fault>
            <faultcode>soap:Client</faultcode>
            <faultstring>Método no encontrado</faultstring>
        </soap:Fault>
    </soap:Body>
</soap:Envelope>"""
        
        return Response(error_xml, mimetype='text/xml', status=500)
        
    except Exception as e:
        error_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
    <soap:Body>
        <soap:Fault>
            <faultcode>soap:Server</faultcode>
            <faultstring>Error: {str(e)}</faultstring>
        </soap:Fault>
    </soap:Body>
</soap:Envelope>"""
        
        return Response(error_xml, mimetype='text/xml', status=500)


@app.route('/soap', methods=['GET'])
def wsdl():
    """
    Retorna el WSDL del servicio
    """
    wsdl_content = """<?xml version="1.0" encoding="UTF-8"?>
<definitions xmlns="http://schemas.xmlsoap.org/wsdl/"
             xmlns:soap="http://schemas.xmlsoap.org/wsdl/soap/"
             xmlns:tns="universidad.soap.alumnos"
             xmlns:xsd="http://www.w3.org/2001/XMLSchema"
             targetNamespace="universidad.soap.alumnos"
             name="AlumnosService">
    
    <types>
        <xsd:schema targetNamespace="universidad.soap.alumnos">
            <!-- crear_alumno -->
            <xsd:element name="crear_alumno">
                <xsd:complexType>
                    <xsd:sequence>
                        <xsd:element name="nombre" type="xsd:string"/>
                        <xsd:element name="matricula" type="xsd:string"/>
                        <xsd:element name="carrera" type="xsd:string"/>
                    </xsd:sequence>
                </xsd:complexType>
            </xsd:element>
            <xsd:element name="crear_alumnoResponse">
                <xsd:complexType>
                    <xsd:sequence>
                        <xsd:element name="crear_alumnoResult" type="tns:ResultType"/>
                    </xsd:sequence>
                </xsd:complexType>
            </xsd:element>
            
            <!-- eliminar_alumno -->
            <xsd:element name="eliminar_alumno">
                <xsd:complexType>
                    <xsd:sequence>
                        <xsd:element name="matricula" type="xsd:string"/>
                    </xsd:sequence>
                </xsd:complexType>
            </xsd:element>
            <xsd:element name="eliminar_alumnoResponse">
                <xsd:complexType>
                    <xsd:sequence>
                        <xsd:element name="eliminar_alumnoResult" type="tns:ResultType"/>
                    </xsd:sequence>
                </xsd:complexType>
            </xsd:element>
            
            <!-- Tipo de resultado común -->
            <xsd:complexType name="ResultType">
                <xsd:sequence>
                    <xsd:element name="success" type="xsd:boolean"/>
                    <xsd:element name="message" type="xsd:string"/>
                </xsd:sequence>
            </xsd:complexType>
        </xsd:schema>
    </types>
    
    <!-- Mensajes -->
    <message name="crear_alumnoRequest">
        <part name="parameters" element="tns:crear_alumno"/>
    </message>
    <message name="crear_alumnoResponse">
        <part name="parameters" element="tns:crear_alumnoResponse"/>
    </message>
    <message name="eliminar_alumnoRequest">
        <part name="parameters" element="tns:eliminar_alumno"/>
    </message>
    <message name="eliminar_alumnoResponse">
        <part name="parameters" element="tns:eliminar_alumnoResponse"/>
    </message>
    
    <!-- Port Type -->
    <portType name="AlumnosServicePortType">
        <operation name="crear_alumno">
            <input message="tns:crear_alumnoRequest"/>
            <output message="tns:crear_alumnoResponse"/>
        </operation>
        <operation name="eliminar_alumno">
            <input message="tns:eliminar_alumnoRequest"/>
            <output message="tns:eliminar_alumnoResponse"/>
        </operation>
    </portType>
    
    <!-- Binding -->
    <binding name="AlumnosServiceBinding" type="tns:AlumnosServicePortType">
        <soap:binding transport="http://schemas.xmlsoap.org/soap/http"/>
        <operation name="crear_alumno">
            <soap:operation soapAction="crear_alumno"/>
            <input>
                <soap:body use="literal"/>
            </input>
            <output>
                <soap:body use="literal"/>
            </output>
        </operation>
        <operation name="eliminar_alumno">
            <soap:operation soapAction="eliminar_alumno"/>
            <input>
                <soap:body use="literal"/>
            </input>
            <output>
                <soap:body use="literal"/>
            </output>
        </operation>
    </binding>
    
    <!-- Service -->
    <service name="AlumnosService">
        <port name="AlumnosServicePort" binding="tns:AlumnosServiceBinding">
            <soap:address location="http://localhost:5001/soap"/>
        </port>
    </service>
</definitions>"""
    
    return Response(wsdl_content, mimetype='text/xml')


@app.route('/')
def index():
    """
    Página de inicio con información del servicio
    """
    return """
    <html>
        <head>
            <title>API SOAP - Gestión de Alumnos (Examen)</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
                h1 { color: #333; }
                .info { background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }
                code { background-color: #e8f4f8; padding: 3px 8px; border-radius: 4px; color: #0066cc; }
                .success { color: green; font-weight: bold; }
                .section { margin-top: 20px; }
                ul { line-height: 1.8; }
            </style>
        </head>
        <body>
            <h1>🎓 API SOAP - Sistema de Gestión de Alumnos</h1>
            
            <div class="info">
                <h2>📡 Información del Servicio SOAP</h2>
                <p><strong>Endpoint SOAP:</strong> <code>http://localhost:5001/soap</code></p>
                <p><strong>WSDL:</strong> <code>http://localhost:5001/soap?wsdl</code></p>
                
                <div class="section">
                    <h3>Métodos SOAP disponibles:</h3>
                    <ul>
                        <li><strong>crear_alumno</strong>(nombre, matricula, carrera) - Crea un nuevo alumno</li>
                        <li><strong>eliminar_alumno</strong>(matricula) - Elimina un alumno (con validación SELECT)</li>
                    </ul>
                </div>
            </div>
            
            <div class="info">
                <h2>🌉 Endpoints JSON Bridge (Para Frontend Web)</h2>
                <p><strong>CORS:</strong> <span class="success">✓ Habilitado</span></p>
                
                <div class="section">
                    <h3>POST /api/puente/crear</h3>
                    <p>Recibe JSON con: <code>{"nombre": "...", "matricula": "...", "carrera": "..."}</code></p>
                    <p>Devuelve JSON con: <code>{"success": true/false, "message": "..."}</code></p>
                </div>
                
                <div class="section">
                    <h3>POST /api/puente/eliminar</h3>
                    <p>Recibe JSON con: <code>{"matricula": "..."}</code></p>
                    <p>Devuelve JSON con: <code>{"success": true/false, "message": "..."}</code></p>
                </div>
            </div>
            
            <div class="info">
                <h2>💾 Configuración de Base de Datos</h2>
                <p><strong>Host:</strong> <code>localhost</code></p>
                <p><strong>Usuario:</strong> <code>root</code></p>
                <p><strong>Contraseña:</strong> <code>(vacía)</code></p>
                <p><strong>Base de Datos:</strong> <code>universidad_db</code></p>
                <p><strong>Tabla:</strong> <code>alumnos (id, nombre, matricula, carrera)</code></p>
            </div>
            
            <div class="info">
                <h3>Estado del Servicio:</h3>
                <p class="success">✓ Servicio activo y funcionando en puerto 5001</p>
                <p class="success">✓ CORS habilitado para frontend web</p>
                <p class="success">✓ Validación SELECT antes de DELETE implementada</p>
            </div>
        </body>
    </html>
    """


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================
if __name__ == '__main__':
    print("=" * 70)
    print("🚀 Iniciando API SOAP - Sistema de Gestión de Alumnos (EXAMEN)")
    print("=" * 70)
    print(f"📍 Endpoint SOAP:        http://localhost:5001/soap")
    print(f"📄 WSDL:                 http://localhost:5001/soap?wsdl")
    print(f"🌉 JSON Bridge Crear:    http://localhost:5001/api/puente/crear")
    print(f"🌉 JSON Bridge Eliminar: http://localhost:5001/api/puente/eliminar")
    print("=" * 70)
    print("✅ CORS habilitado para frontend web")
    print("✅ Validación SELECT antes de DELETE implementada")
    print("=" * 70)
    
    app.run(debug=True, host='0.0.0.0', port=5001)
