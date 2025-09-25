#!/usr/bin/env python3
"""
DROPI API Testing Tool
Script para probar todos los endpoints fácilmente
"""

import requests
import json
from typing import Dict, Any
import sys
import os

# Base URL del API
BASE_URL = "http://localhost:8080"

class APITester:
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.token = None
        self.session = requests.Session()
    
    def test_health(self):
        """Test health endpoint"""
        print("🔍 Testing Health Check...")
        response = self.session.get(f"{self.base_url}/health")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200
    
    def test_root(self):
        """Test root endpoint"""
        print("🔍 Testing Root Endpoint...")
        response = self.session.get(f"{self.base_url}/")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200
    
    def test_api_info(self):
        """Test API info endpoint"""
        print("🔍 Testing API Info...")
        response = self.session.get(f"{self.base_url}/api/v1/info")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200
    
    def login(self, email: str, password: str):
        """Login to get JWT token"""
        print(f"🔐 Logging in as {email}...")
        
        login_data = {
            "email": email,
            "password": password
        }
        
        response = self.session.post(
            f"{self.base_url}/api/v1/auth/login",
            json=login_data
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
            print(f"   ✅ Login successful!")
            print(f"   User: {data.get('user', {}).get('nombre')}")
            return True
        else:
            print(f"   ❌ Login failed: {response.text}")
            return False
    
    def test_me(self):
        """Test get current user info"""
        print("🔍 Testing /auth/me...")
        
        if not self.token:
            print("   ❌ Not logged in")
            return False
        
        response = self.session.get(f"{self.base_url}/api/v1/auth/me")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"   User Info: {response.json()}")
            return True
        else:
            print(f"   Error: {response.text}")
            return False
    
    def test_users_list(self):
        """Test list users (admin only)"""
        print("🔍 Testing /auth/users (admin only)...")
        
        if not self.token:
            print("   ❌ Not logged in")
            return False
        
        response = self.session.get(f"{self.base_url}/api/v1/auth/users")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            users = response.json()
            print(f"   Found {len(users)} users")
            return True
        elif response.status_code == 403:
            print("   ⚠️ Access denied (need admin role)")
            return True  # Expected for non-admin users
        else:
            print(f"   Error: {response.text}")
            return False
    
    def create_submission(self, submission_data: dict):
        """Create a new submission"""
        print("🔍 Testing Create Submission...")
        
        if not self.token:
            print("   ❌ Not logged in")
            return False
        
        response = self.session.post(
            f"{self.base_url}/api/v1/submissions",
            json=submission_data
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 201:
            submission = response.json()
            print(f"   ✅ Created submission ID: {submission.get('id')}")
            return submission.get('id')
        else:
            print(f"   ❌ Error: {response.text}")
            return None
    
    def test_submissions_list(self):
        """Test list submissions"""
        print("🔍 Testing List Submissions...")
        
        if not self.token:
            print("   ❌ Not logged in")
            return False
        
        response = self.session.get(f"{self.base_url}/api/v1/submissions")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            submissions = response.json()
            print(f"   Found {len(submissions)} submissions")
            return True
        else:
            print(f"   Error: {response.text}")
            return False
    
    def logout(self):
        """Logout"""
        print("🔐 Logging out...")
        
        if not self.token:
            print("   Already logged out")
            return True
        
        response = self.session.post(f"{self.base_url}/api/v1/auth/logout")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            self.token = None
            self.session.headers.pop("Authorization", None)
            print("   ✅ Logout successful")
            return True
        else:
            print(f"   Error: {response.text}")
            return False


def main():
    """Main testing routine"""
    print("🚀 DROPI API Testing Tool")
    print("=" * 50)
    
    tester = APITester()
    
    # Test public endpoints
    print("\n📊 Testing Public Endpoints...")
    tester.test_health()
    tester.test_root()
    tester.test_api_info()
    
    # Test authentication (you'll need a real user)
    print("\n🔐 Testing Authentication...")
    print("Note: Create users with the appropriate email domains")
    
    print("\n📋 Usuarios del sistema:")
    print("🏢 Empleados DROPI (admin/validator):")
    print("   - Deben usar email @dropi.co")
    print("   - Ejemplo: admin@dropi.co, validator@dropi.co")
    print("\n🏭 Proveedores externos:")
    print("   - NO pueden usar @dropi.co")
    print("   - Ejemplo: contacto@proveedor.com, gerencia@empresa.co")
    
    print("\n� Endpoints disponibles:")
    print("   POST /api/v1/auth/users - Crear empleado DROPI")
    print("   POST /api/v1/auth/providers - Crear usuario proveedor")
    print("   POST /api/v1/auth/login - Login (ambos tipos)")
    
    # Uncomment and update with real credentials
    # Ejemplo para empleado DROPI:
    # if tester.login("admin@dropi.co", "password123"):
    #     tester.test_me()
    #     tester.test_users_list()
    #     tester.logout()
    #
    # Ejemplo para proveedor:
    # if tester.login("contacto@proveedor.com", "password123"):
    #     tester.test_me()
    #     # Proveedores tienen acceso limitado
    #     tester.logout()
    
    print("\n✅ Testing completed!")
    print("\n💡 Para probar con autenticación:")
    print("   1. Crear usuarios según su tipo:")
    print("      - Empleados: email @dropi.co")
    print("      - Proveedores: cualquier otro dominio")
    print("   2. Descomentar las líneas de login apropiadas")
    print("   3. Actualizar las credenciales según el tipo")


if __name__ == "__main__":
    main()