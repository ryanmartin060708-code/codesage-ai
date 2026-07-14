import chromadb
from chromadb.config import Settings as ChromaSettings
import os
import logging
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.ai.ollama_client import ollama_client

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self):
        self.collection_name = "codesage_repository_embeddings"
        self._init_chroma_client()

    def _init_chroma_client(self):
        try:
            # Connect via HTTP to the standalone ChromaDB container
            self.client = chromadb.HttpClient(
                host=settings.CHROMADB_HOST,
                port=int(settings.CHROMADB_PORT)
            )
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name
            )
            logger.info("RAGService: Connected successfully to ChromaDB container.")
        except Exception as e:
            logger.warning(f"RAGService: HTTP connection to ChromaDB container failed: {str(e)}. Falling back to in-memory SQLite persistent client.")
            # Fallback path inside the container workspace
            fallback_dir = os.path.join(os.path.dirname(settings.REPOS_DIR), "chromadb_fallback")
            os.makedirs(fallback_dir, exist_ok=True)
            self.client = chromadb.PersistentClient(path=fallback_dir)
            self.collection = self.client.get_or_create_collection(name=self.collection_name)

    def index_repository(self, repo_id: int, repo_path: str):
        """
        Walks the repository, chunks code files, gets embeddings from Ollama,
        and saves them to ChromaDB.
        """
        logger.info(f"RAGService: Indexing repository ID {repo_id} from path {repo_path}...")
        
        # Clean existing entries for this repository first
        try:
            self.collection.delete(where={"repository_id": repo_id})
        except Exception as e:
            logger.warning(f"Error deleting old embeddings for repo_id {repo_id}: {str(e)}")

        code_files = []
        for root, dirs, files in os.walk(repo_path):
            # Prune directories
            dirs[:] = [d for d in dirs if d not in {
                "node_modules", "venv", ".venv", "env", "dist", "build",
                "target", ".git", ".github", "__pycache__"
            } and not d.startswith('.')]
            
            for file in files:
                _, ext = os.path.splitext(file)
                if ext.lower() in {".py", ".java", ".js", ".jsx", ".ts", ".tsx"}:
                    code_files.append(os.path.join(root, file))

        # Read and chunk files
        chunk_size = 1000  # chars
        chunk_overlap = 200
        
        documents = []
        metadatas = []
        ids = []
        embeddings = []
        
        chunk_count = 0
        for filepath in code_files:
            rel_path = os.path.relpath(filepath, repo_path)
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                
                if len(content.strip()) < 10:
                    continue
                
                # Chunk content
                start = 0
                while start < len(content):
                    end = start + chunk_size
                    chunk = content[start:end]
                    
                    # Store chunk
                    chunk_id = f"repo_{repo_id}_file_{rel_path.replace('/', '_').replace('.', '_')}_chunk_{chunk_count}"
                    
                    # Generate embedding vector
                    vector = ollama_client.get_embeddings(chunk)
                    if vector:
                        documents.append(chunk)
                        metadatas.append({
                            "repository_id": repo_id,
                            "filepath": rel_path,
                            "start_char": start,
                            "end_char": min(end, len(content))
                        })
                        ids.append(chunk_id)
                        embeddings.append(vector)
                        chunk_count += 1
                    
                    start += chunk_size - chunk_overlap
            except Exception as e:
                logger.error(f"Failed to chunk/index file {rel_path}: {str(e)}")
        
        # Save in batches of 100 to avoid request body size limits in Chroma
        batch_size = 100
        for i in range(0, len(ids), batch_size):
            try:
                self.collection.add(
                    ids=ids[i:i+batch_size],
                    embeddings=embeddings[i:i+batch_size],
                    metadatas=metadatas[i:i+batch_size],
                    documents=documents[i:i+batch_size]
                )
            except Exception as e:
                logger.error(f"Failed to load embedding batch into Chroma: {str(e)}")
                
        logger.info(f"RAGService: Finished indexing repository ID {repo_id}. Indexed {chunk_count} chunks.")

    def query_repository(self, repo_id: int, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Searches ChromaDB for relevant code snippets matching the query context.
        """
        query_vector = ollama_client.get_embeddings(query)
        if not query_vector:
            return []
            
        try:
            results = self.collection.query(
                query_embeddings=[query_vector],
                n_results=top_k,
                where={"repository_id": repo_id}
            )
            
            hits = []
            if results and results.get("documents"):
                docs = results["documents"][0]
                metas = results["metadatas"][0]
                distances = results["distances"][0] if "distances" in results else [0]*len(docs)
                
                for doc, meta, dist in zip(docs, metas, distances):
                    hits.append({
                        "content": doc,
                        "filepath": meta.get("filepath"),
                        "distance": dist
                    })
            return hits
        except Exception as e:
            logger.error(f"Error querying ChromaDB collection: {str(e)}")
            return []

    def answer_query(self, repo_id: int, repo_name: str, query: str, history: List[Dict[str, str]] = None) -> str:
        """
        Retrieves context and asks Ollama to answer user query with repository awareness.
        """
        # Retrieve relative context
        hits = self.query_repository(repo_id, query, top_k=4)
        
        context_str = ""
        if hits:
            context_str = "Below are relevant code chunks from the repository:\n\n"
            for idx, hit in enumerate(hits):
                context_str += f"--- Chunk {idx+1} (File: {hit['filepath']}) ---\n"
                context_str += f"{hit['content']}\n\n"
        else:
            context_str = "No specific relevant code chunks found in repository vector index.\n"
            
        # Assemble historical messages
        history_str = ""
        if history:
            history_str = "Conversation history:\n"
            for msg in history:
                role = "User" if msg["role"] == "user" else "Assistant"
                history_str += f"{role}: {msg['content']}\n"
            history_str += "\n"

        prompt = f"""You are CodeSage AI, a repository-aware chat assistant for the repository '{repo_name}'.
Answer the user's question about the codebase. Be detailed, refer to code structure, patterns, or architecture where possible.
If files or code parts are referenced, mention their filenames.

{context_str}

{history_str}User's Question: {query}
Answer:"""

        system_msg = "You are CodeSage AI, an expert software developer assisting with code explanation, test generation, and architectural reviews."
        response = ollama_client.generate(prompt, system=system_msg)
        return response

rag_service = RAGService()
