import requests
import json
from typing import Dict, Any, Optional

class OllamaAgent:
    def __init__(self, model="llama3.1:8b", base_url="http://localhost:11434"):
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        """Génère une réponse avec Ollama"""
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": 200  # Limiter la longueur pour plus de rapidité
            }
        }
        
        try:
            # Augmenter le timeout à 120 secondes
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "No response generated")
        except requests.exceptions.Timeout:
            return "Error: Request timed out. Ollama took too long to respond."
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to Ollama. Make sure it's running."
        except Exception as e:
            return f"Error: {str(e)}"

class IntentClassifierAgent(OllamaAgent):
    def __init__(self):
        super().__init__()
        self.system_prompt = """You are an intent classifier for customer support.
Classify the user intent into ONE of these categories:
- ORDER_STATUS: Questions about order tracking, delivery
- REFUND: Refund requests or return questions
- PRODUCT_ISSUE: Product problems, defects, complaints
- GENERAL_FAQ: General questions, policies, information
- ESCALATION: Complex issues, angry customers, urgent matters

Respond with ONLY the category name, nothing else."""
    
    def classify(self, user_message: str) -> str:
        """Classifie l'intention de l'utilisateur"""
        response = self.generate(user_message, self.system_prompt)
        return response.strip().upper()

class CoordinatorAgent(OllamaAgent):
    def __init__(self):
        super().__init__()
        self.system_prompt = """You are a coordinator agent managing customer support.
Your job is to:
1. Analyze the user's request
2. Select the appropriate specialized agent
3. Coordinate the response
4. Decide if escalation is needed

Be concise and professional."""
    
    def coordinate(self, user_message: str, intent: str, context: str = "") -> Dict[str, Any]:
        """Coordonne la réponse"""
        prompt = f"""
User message: {user_message}
Detected intent: {intent}
Context: {context}

Provide:
1. Selected agent (order_agent, refund_agent, knowledge_agent, escalation_agent)
2. Brief reasoning
3. Confidence level (high/medium/low)

Format your response as JSON.
"""
        response = self.generate(prompt, self.system_prompt)
        
        # Extraction simple (améliorer avec un parser JSON robuste)
        return {
            "selected_agent": intent.lower(),
            "reasoning": response,
            "confidence": "medium"
        }

class KnowledgeAgent(OllamaAgent):
    def __init__(self):
        super().__init__()
        self.system_prompt = """You are a knowledge agent for e-commerce support.
Answer general questions about:
- Shipping policies
- Return policies (30 days)
- Payment methods
- Product information
- Company policies

Be helpful, accurate, and concise."""
    
    def answer(self, question: str) -> str:
        """Répond aux questions générales"""
        return self.generate(question, self.system_prompt)

class OrderSupportAgent(OllamaAgent):
    def __init__(self, mcp_url="http://localhost:3333"):
        super().__init__()
        self.mcp_url = mcp_url
        self.system_prompt = """You are an order support specialist.
Help customers track their orders and provide delivery information.
Use the order status tool when an order ID is mentioned."""
    
    def handle(self, user_message: str, order_id: Optional[str] = None) -> str:
        """Gère les demandes liées aux commandes"""
        
        # Si un order_id est fourni, appeler le MCP
        if order_id:
            try:
                response = requests.post(
                    f"{self.mcp_url}/tools/get_order_status",
                    json={"order_id": order_id}
                )
                order_data = response.json()
                
                prompt = f"""
User asked: {user_message}
Order data: {json.dumps(order_data, indent=2)}

Provide a friendly response with the order information.
"""
                return self.generate(prompt, self.system_prompt)
            except Exception as e:
                return f"I couldn't retrieve the order information. Error: {str(e)}"
        
        return self.generate(user_message, self.system_prompt)

class RefundAgent(OllamaAgent):
    def __init__(self, mcp_url="http://localhost:3333"):
        super().__init__()
        self.mcp_url = mcp_url
        self.system_prompt = """You are a refund specialist.
Help customers with refund requests.
Policy: 30-day return window, product must be unused."""
    
    def handle(self, user_message: str, order_id: Optional[str] = None, reason: str = "") -> str:
        """Gère les demandes de remboursement"""
        
        if order_id:
            try:
                response = requests.post(
                    f"{self.mcp_url}/tools/process_refund",
                    json={"order_id": order_id, "reason": reason}
                )
                refund_data = response.json()
                
                prompt = f"""
User asked: {user_message}
Refund result: {json.dumps(refund_data, indent=2)}

Provide a professional response about the refund status.
"""
                return self.generate(prompt, self.system_prompt)
            except Exception as e:
                return f"I couldn't process the refund request. Error: {str(e)}"
        
        return self.generate(user_message, self.system_prompt)

class EscalationAgent(OllamaAgent):
    def __init__(self, mcp_url="http://localhost:3333"):
        super().__init__()
        self.mcp_url = mcp_url
        self.system_prompt = """You handle escalations.
Create support tickets for complex issues.
Be empathetic and professional."""
    
    def handle(self, user_message: str, user_id: str) -> str:
        """Gère l'escalade vers un humain"""
        
        try:
            # Créer un ticket
            response = requests.post(
                f"{self.mcp_url}/tools/create_support_ticket",
                json={
                    "user_id": user_id,
                    "subject": "Escalated Support Request",
                    "description": user_message,
                    "priority": "high"
                }
            )
            ticket_data = response.json()
            
            prompt = f"""
User message: {user_message}
Ticket created: {json.dumps(ticket_data, indent=2)}

Inform the user that their issue has been escalated and provide the ticket number.
"""
            return self.generate(prompt, self.system_prompt)
        except Exception as e:
            return f"I've escalated your issue. A human agent will contact you soon."

# Test des agents
if __name__ == "__main__":
    print("Testing Intent Classifier...")
    classifier = IntentClassifierAgent()
    intent = classifier.classify("Where is my order #12345?")
    print(f"Intent: {intent}")
    
    print("\nTesting Order Support Agent...")
    order_agent = OrderSupportAgent()
    response = order_agent.handle("Track my order please", "12345")
    print(f"Response: {response}")