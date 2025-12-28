import chromadb
from chromadb.config import Settings
import uuid
from datetime import datetime

class VectorMemory:
    def __init__(self):
        # Initialisation du client ChromaDB
        self.client = chromadb.Client(Settings(
            persist_directory="./chroma_db",
            anonymized_telemetry=False
        ))
        
        # Création ou récupération de la collection
        try:
            self.collection = self.client.get_collection(name="customer_memory")
        except:
            self.collection = self.client.create_collection(
                name="customer_memory",
                metadata={"description": "Customer support conversation memory"}
            )
    
    def store_conversation(self, user_id, conversation_text, summary):
        """Stocke une conversation dans la mémoire vectorielle"""
        conversation_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        self.collection.add(
            documents=[summary],
            metadatas=[{
                "user_id": user_id,
                "timestamp": timestamp,
                "full_text": conversation_text
            }],
            ids=[conversation_id]
        )
        
        return conversation_id
    
    def retrieve_memory(self, user_id, query, n_results=3):
        """Récupère les conversations pertinentes"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"user_id": user_id}
            )
            return results
        except:
            return None
    
    def get_user_history(self, user_id, limit=5):
        """Récupère l'historique complet d'un utilisateur"""
        try:
            results = self.collection.get(
                where={"user_id": user_id},
                limit=limit
            )
            return results
        except:
            return None

# Test de la classe
if __name__ == "__main__":
    memory = VectorMemory()
    
    # Test de stockage
    conv_id = memory.store_conversation(
        user_id="user_123",
        conversation_text="Je veux suivre ma commande #12345",
        summary="Client demande suivi commande 12345"
    )
    print(f"Conversation stockée: {conv_id}")
    
    # Test de récupération
    results = memory.retrieve_memory(
        user_id="user_123",
        query="commande"
    )
    print(f"Résultats trouvés: {results}")