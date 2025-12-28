import requests
import json

def check_ollama():
    """Vérifie si Ollama est accessible"""
    print("=" * 50)
    print("🔍 Checking Ollama...")
    print("=" * 50)
    
    try:
        # Test 1: API tags
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        print(f"✅ Ollama API is accessible")
        print(f"Status Code: {response.status_code}")
        print(f"Available models: {json.dumps(response.json(), indent=2)}")
        
        # Test 2: Generate test
        print("\n🧪 Testing generation...")
        payload = {
            "model": "llama3.1:8b",
            "prompt": "Say hello",
            "stream": False,
            "options": {
                "num_predict": 10
            }
        }
        
        gen_response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        
        if gen_response.status_code == 200:
            print(f"✅ Generation successful")
            result = gen_response.json()
            print(f"Response: {result.get('response', 'No response')[:100]}")
        else:
            print(f"❌ Generation failed: {gen_response.status_code}")
            print(f"Error: {gen_response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama")
        print("   Please run: ollama serve")
    except requests.exceptions.Timeout:
        print("❌ Ollama timeout - it might be starting up")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def check_mcp_server():
    """Vérifie si le serveur MCP est accessible"""
    print("\n" + "=" * 50)
    print("🔍 Checking MCP Server...")
    print("=" * 50)
    
    try:
        response = requests.get("http://localhost:3333/", timeout=5)
        print(f"✅ MCP Server is accessible")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        # Test tools list
        tools_response = requests.get("http://localhost:3333/tools/list", timeout=5)
        print(f"\n📋 Available tools:")
        print(json.dumps(tools_response.json(), indent=2))
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP Server")
        print("   Please run: python mcp_server.py")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def check_n8n():
    """Vérifie si n8n est accessible"""
    print("\n" + "=" * 50)
    print("🔍 Checking n8n...")
    print("=" * 50)
    
    try:
        response = requests.get("http://localhost:5678/", timeout=5)
        print(f"✅ n8n is accessible")
        print(f"Status Code: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to n8n")
        print("   Please run: n8n start")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_webhook():
    """Test le webhook n8n"""
    print("\n" + "=" * 50)
    print("🔍 Testing n8n Webhook...")
    print("=" * 50)
    
    try:
        payload = {
            "message": "Test message",
            "user_id": "test_user"
        }
        
        response = requests.post(
            "http://localhost:5678/webhook/customer-support",
            json=payload,
            timeout=30
        )
        
        print(f"✅ Webhook responded")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to webhook")
        print("   Make sure the workflow is activated in n8n")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    print("\n🚀 Multi-Agent System Diagnostic Tool\n")
    
    check_ollama()
    check_mcp_server()
    check_n8n()
    test_webhook()
    
    print("\n" + "=" * 50)
    print("✅ Diagnostic complete!")
    print("=" * 50)