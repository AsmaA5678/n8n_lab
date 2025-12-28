import streamlit as st
import requests
import json
from datetime import datetime
from agents import (
    IntentClassifierAgent,
    CoordinatorAgent,
    KnowledgeAgent,
    OrderSupportAgent,
    RefundAgent,
    EscalationAgent
)
from vector_memory import VectorMemory
import re

# Configuration de la page
st.set_page_config(
    page_title="AI Customer Support",
    page_icon="🤖",
    layout="wide"
)

# Initialisation
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'user_id' not in st.session_state:
    st.session_state.user_id = f"user_{datetime.now().timestamp()}"

if 'memory' not in st.session_state:
    st.session_state.memory = VectorMemory()

# Agents
@st.cache_resource
def load_agents():
    return {
        'classifier': IntentClassifierAgent(),
        'coordinator': CoordinatorAgent(),
        'knowledge': KnowledgeAgent(),
        'order': OrderSupportAgent(),
        'refund': RefundAgent(),
        'escalation': EscalationAgent()
    }

agents = load_agents()

# Interface
st.title("🤖 AI Customer Support System")
st.markdown("### Multi-Agent Support with Memory")

# Sidebar
with st.sidebar:
    st.header("⚙️ System Status")
    
    # Vérification des services
    try:
        ollama_status = requests.get("http://localhost:11434/api/tags", timeout=2)
        st.success("✅ Ollama: Running")
    except:
        st.error("❌ Ollama: Offline")
    
    try:
        mcp_status = requests.get("http://localhost:3333/", timeout=2)
        st.success("✅ MCP Server: Running")
    except:
        st.error("❌ MCP Server: Offline")
    
    st.markdown("---")
    st.info(f"**User ID:** {st.session_state.user_id[:12]}...")
    
    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 📊 Agent Stats")
    st.metric("Messages", len(st.session_state.messages))

# Affichage de l'historique
st.markdown("### 💬 Conversation")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "metadata" in message:
            with st.expander("🔍 Agent Details"):
                st.json(message["metadata"])

# Input utilisateur
user_input = st.chat_input("How can we help you today?")

if user_input:
    # Afficher le message utilisateur
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Traitement par les agents
    with st.chat_message("assistant"):
        with st.spinner("🤔 Analyzing your request..."):
            
            # 1. Classification d'intention
            intent = agents['classifier'].classify(user_input)
            st.info(f"**Detected Intent:** {intent}")
            
            # 2. Récupération de la mémoire
            memory_results = st.session_state.memory.retrieve_memory(
                st.session_state.user_id,
                user_input
            )
            
            context = ""
            if memory_results and memory_results['documents']:
                context = " | ".join(memory_results['documents'][0])
            
            # 3. Extraction d'informations
            order_id_match = re.search(r'#?(\d{5})', user_input)
            order_id = order_id_match.group(1) if order_id_match else None
            
            # 4. Routage vers l'agent approprié
            response = ""
            metadata = {
                "intent": intent,
                "order_id": order_id,
                "timestamp": datetime.now().isoformat()
            }
            
            if "ORDER" in intent:
                response = agents['order'].handle(user_input, order_id)
            elif "REFUND" in intent:
                response = agents['refund'].handle(user_input, order_id)
            elif "ESCALATION" in intent:
                response = agents['escalation'].handle(user_input, st.session_state.user_id)
            else:
                response = agents['knowledge'].answer(user_input)
            
            # Affichage de la réponse
            st.markdown(response)
            
            # Affichage des métadonnées
            with st.expander("🔍 Agent Details"):
                st.json(metadata)
            
            # 5. Sauvegarde dans la mémoire
            st.session_state.memory.store_conversation(
                user_id=st.session_state.user_id,
                conversation_text=f"User: {user_input}\nAssistant: {response}",
                summary=f"{intent}: {user_input[:50]}"
            )
            
            # Ajout à l'historique
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "metadata": metadata
            })

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; font-size: 12px;'>
    🔧 Powered by Ollama + n8n + MCP + ChromaDB<br>
    Multi-Agent AI System | Lab Session
</div>
""", unsafe_allow_html=True)