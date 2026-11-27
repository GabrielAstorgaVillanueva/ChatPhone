"""Servicio RAG con ChromaDB para indexar y buscar artículos de la base de conocimiento."""

import os
import hashlib
import pathlib
from typing import Optional

import chromadb
from chromadb.config import Settings


# Configuración
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
RAG_SIMILARITY_THRESHOLD = float(os.getenv("RAG_SIMILARITY_THRESHOLD", "0.65"))
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "3"))
COLLECTION_NAME = "chatphone_kb"


class RAGService:
    """Servicio de Retrieval-Augmented Generation con ChromaDB."""

    def __init__(
        self,
        persist_dir: Optional[str] = None,
        similarity_threshold: Optional[float] = None,
        top_k: Optional[int] = None,
    ):
        self.persist_dir = persist_dir or CHROMA_PERSIST_DIR
        self.similarity_threshold = similarity_threshold or RAG_SIMILARITY_THRESHOLD
        self.top_k = top_k or RAG_TOP_K

        # Inicializar ChromaDB con persistencia
        self.client = chromadb.PersistentClient(
            path=self.persist_dir,
            settings=Settings(anonymized_telemetry=False),
        )

        # Obtener o crear la colección con embedding function de fastembed
        # ChromaDB >= 0.4.x usa fastembed por defecto con el modelo
        # "BAAI/bge-small-en-v1.5" que corre en CPU con ONNX
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def _chunk_text(
        self, text: str, chunk_size: int = 500, overlap: int = 100
    ) -> list[str]:
        """
        Fragmenta texto en chunks con overlap.
        
        Args:
            text: Texto completo a fragmentar.
            chunk_size: Tamaño máximo de cada chunk en caracteres.
            overlap: Caracteres de superposición entre chunks.
            
        Returns:
            Lista de chunks de texto.
        """
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size

            # Intentar cortar en un salto de línea o punto
            if end < len(text):
                # Buscar el último salto de línea doble
                last_break = text.rfind("\n\n", start, end)
                if last_break > start + chunk_size // 2:
                    end = last_break + 2
                else:
                    # Buscar el último punto seguido de espacio
                    last_period = text.rfind(". ", start, end)
                    if last_period > start + chunk_size // 2:
                        end = last_period + 2

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - overlap if end < len(text) else len(text)

        return chunks

    def _generate_id(self, source: str, chunk_index: int) -> str:
        """Genera un ID determinístico para un chunk."""
        content = f"{source}:{chunk_index}"
        return hashlib.md5(content.encode()).hexdigest()

    def index_document(
        self,
        content: str,
        source: str,
        metadata: Optional[dict] = None,
    ) -> int:
        """
        Indexa un documento en la colección ChromaDB.

        Args:
            content: Contenido del documento.
            source: Nombre/ruta del archivo fuente.
            metadata: Metadatos adicionales opcionales.

        Returns:
            Número de chunks indexados.
        """
        chunks = self._chunk_text(content)

        ids = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            doc_id = self._generate_id(source, i)
            meta = {
                "source": source,
                "chunk_index": i,
                "total_chunks": len(chunks),
            }
            if metadata:
                meta.update(metadata)

            ids.append(doc_id)
            documents.append(chunk)
            metadatas.append(meta)

        # Upsert para manejar reindexación
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )

        return len(chunks)

    def index_directory(self, directory: str, extensions: tuple = (".md", ".txt")) -> dict:
        """
        Indexa todos los archivos de un directorio.

        Args:
            directory: Ruta del directorio.
            extensions: Extensiones de archivo a indexar.

        Returns:
            Resumen de la indexación.
        """
        dir_path = pathlib.Path(directory)
        if not dir_path.exists():
            return {"error": f"Directorio no encontrado: {directory}"}

        total_files = 0
        total_chunks = 0

        for ext in extensions:
            for filepath in dir_path.glob(f"*{ext}"):
                content = filepath.read_text(encoding="utf-8")
                chunks = self.index_document(
                    content=content,
                    source=filepath.name,
                    metadata={"directory": str(directory)},
                )
                total_files += 1
                total_chunks += chunks

        return {
            "files_indexed": total_files,
            "total_chunks": total_chunks,
            "collection_count": self.collection.count(),
        }

    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
    ) -> list[dict]:
        """
        Búsqueda semántica en la base de conocimiento.

        Args:
            query: Consulta del usuario.
            top_k: Número de resultados a retornar.

        Returns:
            Lista de resultados con contenido, source y similarity_score.
        """
        k = top_k or self.top_k

        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        search_results = []
        if results and results["documents"]:
            for doc, meta, distance in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ):
                # ChromaDB con cosine devuelve distancia (0=idéntico, 2=opuesto)
                # Convertir a similarity: 1 - (distance / 2)
                similarity = 1.0 - (distance / 2.0)

                search_results.append({
                    "content": doc,
                    "source": meta.get("source", "unknown"),
                    "similarity_score": round(similarity, 4),
                    "metadata": meta,
                })

        return search_results

    def search_with_threshold(
        self,
        query: str,
        top_k: Optional[int] = None,
        threshold: Optional[float] = None,
    ) -> dict:
        """
        Búsqueda con umbral de similitud.

        Returns:
            Dict con resultados filtrados y flag de baja similitud.
        """
        _threshold = threshold or self.similarity_threshold
        results = self.search(query, top_k)

        filtered = [r for r in results if r["similarity_score"] >= _threshold]

        return {
            "results": filtered,
            "all_results": results,
            "has_good_match": len(filtered) > 0,
            "max_similarity": max(
                (r["similarity_score"] for r in results), default=0.0
            ),
            "threshold_used": _threshold,
        }

    def get_stats(self) -> dict:
        """Retorna estadísticas de la colección."""
        return {
            "collection_name": COLLECTION_NAME,
            "total_documents": self.collection.count(),
            "persist_dir": self.persist_dir,
        }

    def delete_by_source(self, source: str) -> bool:
        """Elimina todos los chunks de un documento fuente."""
        try:
            results = self.collection.get(
                where={"source": source},
                include=[],
            )
            if results and results["ids"]:
                self.collection.delete(ids=results["ids"])
                return True
            return False
        except Exception:
            return False


# Instancia global singleton
_rag_instance: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """Singleton del servicio RAG."""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGService()
    return _rag_instance
