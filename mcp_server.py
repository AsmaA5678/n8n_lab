from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uvicorn
from datetime import datetime, timedelta

app = FastAPI(title="MCP Tool Server", version="1.0.0")

# Base de données simulée
orders_db = {
    "12345": {
        "status": "Shipped",
        "delivery_date": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
        "tracking": "TRK123456789",
        "items": ["Laptop", "Mouse"]
    },
    "67890": {
        "status": "Processing",
        "delivery_date": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"),
        "tracking": None,
        "items": ["Keyboard"]
    }
}

refunds_db = {
    "12345": {
        "eligible": True,
        "amount": 899.99,
        "reason": "Defective product"
    }
}

tickets_db = []

# Modèles Pydantic
class OrderStatusRequest(BaseModel):
    order_id: str

class RefundRequest(BaseModel):
    order_id: str
    reason: str

class TicketRequest(BaseModel):
    user_id: str
    subject: str
    description: str
    priority: str = "medium"

# Endpoints MCP
@app.get("/")
def root():
    return {
        "service": "MCP Tool Server",
        "version": "1.0.0",
        "tools": ["get_order_status", "process_refund", "create_support_ticket"]
    }

@app.post("/tools/get_order_status")
def get_order_status(request: OrderStatusRequest) -> Dict[str, Any]:
    """Récupère le statut d'une commande"""
    order_id = request.order_id
    
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_db[order_id]
    return {
        "order_id": order_id,
        "status": order["status"],
        "delivery_date": order["delivery_date"],
        "tracking": order["tracking"],
        "items": order["items"]
    }

@app.post("/tools/process_refund")
def process_refund(request: RefundRequest) -> Dict[str, Any]:
    """Traite une demande de remboursement"""
    order_id = request.order_id
    
    if order_id not in refunds_db:
        return {
            "success": False,
            "message": "Order not eligible for refund"
        }
    
    refund_info = refunds_db[order_id]
    
    return {
        "success": True,
        "refund_id": f"REF_{order_id}",
        "amount": refund_info["amount"],
        "estimated_days": 5,
        "message": "Refund request processed successfully"
    }

@app.post("/tools/create_support_ticket")
def create_support_ticket(request: TicketRequest) -> Dict[str, Any]:
    """Crée un ticket de support"""
    ticket_id = f"TKT_{len(tickets_db) + 1:05d}"
    
    ticket = {
        "ticket_id": ticket_id,
        "user_id": request.user_id,
        "subject": request.subject,
        "description": request.description,
        "priority": request.priority,
        "status": "open",
        "created_at": datetime.now().isoformat()
    }
    
    tickets_db.append(ticket)
    
    return {
        "success": True,
        "ticket_id": ticket_id,
        "message": "Support ticket created successfully",
        "estimated_response_time": "24 hours"
    }

@app.get("/tools/list")
def list_tools():
    """Liste tous les outils disponibles"""
    return {
        "tools": [
            {
                "name": "get_order_status",
                "description": "Get the status of an order",
                "parameters": ["order_id"]
            },
            {
                "name": "process_refund",
                "description": "Process a refund request",
                "parameters": ["order_id", "reason"]
            },
            {
                "name": "create_support_ticket",
                "description": "Create a support ticket",
                "parameters": ["user_id", "subject", "description", "priority"]
            }
        ]
    }

if __name__ == "__main__":
    print("🚀 Starting MCP Server on http://localhost:3333")
    uvicorn.run(app, host="0.0.0.0", port=3333)