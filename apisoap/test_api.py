"""
Script de Prueba Automatizada para la API SOAP
Prueba todos los endpoints (SOAP y JSON Bridge)
Útil para demostrar que todo funciona correctamente
"""

import requests
import json
from datetime import datetime

# Configuración
API_BASE_URL = "http://localhost:5001"
SOAP_ENDPOINT = f"{API_BASE_URL}/soap"
JSON_CREATE_ENDPOINT = f"{API_BASE_URL}/api/puente/crear"
JSON_DELETE_ENDPOINT = f"{API_BASE_URL}/api/puente/eliminar"

# Colores para la terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{text}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*70}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.YELLOW}ℹ️  {text}{Colors.END}")


# ============================================================================
# PRUEBAS JSON BRIDGE
# ============================================================================

def test_json_crear_alumno():
    """Prueba el endpoint JSON para crear alumno"""
    print_header("TEST 1: JSON Bridge - Crear Alumno")
    
    # Generar matrícula única con timestamp
    timestamp = datetime.now().strftime("%H%M%S")
    test_data = {
        "nombre": f"Alumno Test {timestamp}",
        "matricula": f"TEST{timestamp}",
        "carrera": "Ingeniería de Pruebas"
    }
    
    print_info(f"Enviando: {json.dumps(test_data, indent=2)}")
    
    try:
        response = requests.post(
            JSON_CREATE_ENDPOINT,
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        result = response.json()
        print_info(f"Respuesta: {json.dumps(result, indent=2)}")
        
        if result.get('success'):
            print_success("Alumno creado exitosamente")
            return test_data['matricula']
        else:
            print_error(f"Error: {result.get('message')}")
            return None
            
    except Exception as e:
        print_error(f"Error de conexión: {str(e)}")
        return None


def test_json_eliminar_alumno(matricula):
    """Prueba el endpoint JSON para eliminar alumno"""
    print_header("TEST 2: JSON Bridge - Eliminar Alumno")
    
    test_data = {"matricula": matricula}
    
    print_info(f"Enviando: {json.dumps(test_data, indent=2)}")
    
    try:
        response = requests.post(
            JSON_DELETE_ENDPOINT,
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        result = response.json()
        print_info(f"Respuesta: {json.dumps(result, indent=2)}")
        
        if result.get('success'):
            print_success("Alumno eliminado exitosamente")
            return True
        else:
            print_error(f"Error: {result.get('message')}")
            return False
            
    except Exception as e:
        print_error(f"Error de conexión: {str(e)}")
        return False


def test_json_eliminar_no_existente():
    """Prueba eliminar un alumno que no existe (debe fallar)"""
    print_header("TEST 3: JSON Bridge - Eliminar Alumno No Existente (Validación)")
    
    test_data = {"matricula": "NOEXISTE99999"}
    
    print_info(f"Enviando: {json.dumps(test_data, indent=2)}")
    print_info("Este test DEBE fallar para demostrar la validación SELECT")
    
    try:
        response = requests.post(
            JSON_DELETE_ENDPOINT,
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        result = response.json()
        print_info(f"Respuesta: {json.dumps(result, indent=2)}")
        
        if not result.get('success'):
            print_success("✅ Validación funcionando correctamente - Error esperado recibido")
            return True
        else:
            print_error("⚠️  La validación no funcionó - debería haber fallado")
            return False
            
    except Exception as e:
        print_error(f"Error de conexión: {str(e)}")
        return False


# ============================================================================
# PRUEBAS SOAP
# ============================================================================

def test_soap_crear_alumno():
    """Prueba el servicio SOAP para crear alumno"""
    print_header("TEST 4: SOAP - Crear Alumno")
    
    timestamp = datetime.now().strftime("%H%M%S")
    
    soap_request = f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" xmlns:tns="universidad.soap.alumnos">
    <soap:Body>
        <tns:crear_alumno>
            <nombre>SOAP Test {timestamp}</nombre>
            <matricula>SOAP{timestamp}</matricula>
            <carrera>Ingeniería SOAP</carrera>
        </tns:crear_alumno>
    </soap:Body>
</soap:Envelope>"""
    
    print_info("Enviando petición SOAP...")
    
    try:
        response = requests.post(
            SOAP_ENDPOINT,
            data=soap_request,
            headers={
                "Content-Type": "text/xml",
                "SOAPAction": "crear_alumno"
            }
        )
        
        print_info(f"Respuesta recibida (Status: {response.status_code})")
        
        if "success>true" in response.text:
            print_success("Alumno creado exitosamente vía SOAP")
            return f"SOAP{timestamp}"
        else:
            print_error("Error al crear alumno")
            print_info(f"Respuesta: {response.text[:200]}")
            return None
            
    except Exception as e:
        print_error(f"Error de conexión: {str(e)}")
        return None


def test_soap_eliminar_alumno(matricula):
    """Prueba el servicio SOAP para eliminar alumno"""
    print_header("TEST 5: SOAP - Eliminar Alumno")
    
    soap_request = f"""<?xml version="1.0" encoding="UTF-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" xmlns:tns="universidad.soap.alumnos">
    <soap:Body>
        <tns:eliminar_alumno>
            <matricula>{matricula}</matricula>
        </tns:eliminar_alumno>
    </soap:Body>
</soap:Envelope>"""
    
    print_info("Enviando petición SOAP...")
    
    try:
        response = requests.post(
            SOAP_ENDPOINT,
            data=soap_request,
            headers={
                "Content-Type": "text/xml",
                "SOAPAction": "eliminar_alumno"
            }
        )
        
        print_info(f"Respuesta recibida (Status: {response.status_code})")
        
        if "success>true" in response.text:
            print_success("Alumno eliminado exitosamente vía SOAP")
            return True
        else:
            print_error("Error al eliminar alumno")
            print_info(f"Respuesta: {response.text[:200]}")
            return False
            
    except Exception as e:
        print_error(f"Error de conexión: {str(e)}")
        return False


# ============================================================================
# EJECUTAR TODAS LAS PRUEBAS
# ============================================================================

def run_all_tests():
    """Ejecuta todas las pruebas"""
    print(f"\n{Colors.BOLD}{'='*70}")
    print(f"🧪 PRUEBAS AUTOMATIZADAS - API SOAP GESTIÓN DE ALUMNOS")
    print(f"{'='*70}{Colors.END}\n")
    
    print_info(f"Servidor: {API_BASE_URL}")
    print_info(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {
        'passed': 0,
        'failed': 0
    }
    
    # Pruebas JSON Bridge
    matricula_json = test_json_crear_alumno()
    if matricula_json:
        results['passed'] += 1
        
        if test_json_eliminar_alumno(matricula_json):
            results['passed'] += 1
        else:
            results['failed'] += 1
    else:
        results['failed'] += 1
    
    # Prueba de validación
    if test_json_eliminar_no_existente():
        results['passed'] += 1
    else:
        results['failed'] += 1
    
    # Pruebas SOAP
    matricula_soap = test_soap_crear_alumno()
    if matricula_soap:
        results['passed'] += 1
        
        if test_soap_eliminar_alumno(matricula_soap):
            results['passed'] += 1
        else:
            results['failed'] += 1
    else:
        results['failed'] += 1
    
    # Resumen final
    print_header("RESUMEN DE PRUEBAS")
    total = results['passed'] + results['failed']
    print(f"{Colors.GREEN}✅ Pruebas exitosas: {results['passed']}/{total}{Colors.END}")
    print(f"{Colors.RED}❌ Pruebas fallidas: {results['failed']}/{total}{Colors.END}")
    
    if results['failed'] == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 ¡TODAS LAS PRUEBAS PASARON! La API está funcionando correctamente.{Colors.END}\n")
    else:
        print(f"\n{Colors.YELLOW}⚠️  Algunas pruebas fallaron. Verifica la configuración del servidor.{Colors.END}\n")


if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Pruebas interrumpidas por el usuario.{Colors.END}\n")
    except Exception as e:
        print(f"\n{Colors.RED}Error fatal: {str(e)}{Colors.END}\n")
