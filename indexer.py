"""
indexer.py
Script de indexación automática de la base de conocimiento en ChromaDB.

Se ejecuta al iniciar el contenedor para indexar todos los archivos .md
del directorio knowledge_base/ en ChromaDB usando fastembed (ONNX CPU).

Uso:
    python indexer.py                           # Indexar knowledge_base/
    python indexer.py --dir /path/to/docs       # Indexar directorio específico
    python indexer.py --file /path/to/doc.md    # Indexar un archivo individual
"""

import argparse
import pathlib
import sys
import time

# Agregar el directorio raíz al path
ROOT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from api.services.rag_service import RAGService


def index_directory(rag: RAGService, directory: str) -> None:
    """Indexa todos los documentos de un directorio."""
    print(f"📂 Indexando directorio: {directory}")
    start = time.time()
    result = rag.index_directory(directory)
    elapsed = time.time() - start

    if "error" in result:
        print(f"❌ Error: {result['error']}")
        return

    print(f"✅ Indexación completada en {elapsed:.1f}s:")
    print(f"   Archivos procesados: {result['files_indexed']}")
    print(f"   Chunks generados:    {result['total_chunks']}")
    print(f"   Total en colección:  {result['collection_count']}")


def index_file(rag: RAGService, filepath: str) -> None:
    """Indexa un archivo individual."""
    path = pathlib.Path(filepath)
    if not path.exists():
        print(f"❌ Archivo no encontrado: {filepath}")
        return

    print(f"📄 Indexando archivo: {path.name}")
    content = path.read_text(encoding="utf-8")
    start = time.time()
    chunks = rag.index_document(content=content, source=path.name)
    elapsed = time.time() - start

    print(f"✅ Indexado en {elapsed:.1f}s: {chunks} chunks generados")
    print(f"   Total en colección: {rag.collection.count()}")


def main():
    parser = argparse.ArgumentParser(
        description="Indexador de base de conocimiento Chat-Phone"
    )
    parser.add_argument(
        "--dir",
        default=str(ROOT_DIR / "knowledge_base"),
        help="Directorio de documentos a indexar (default: knowledge_base/)",
    )
    parser.add_argument(
        "--file",
        help="Archivo individual a indexar (sobreescribe --dir)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("🔍 Chat-Phone EP3 — Indexador de Knowledge Base")
    print("=" * 60)

    rag = RAGService()

    if args.file:
        index_file(rag, args.file)
    else:
        index_directory(rag, args.dir)

    # Mostrar stats finales
    stats = rag.get_stats()
    print(f"\n📊 Estadísticas finales:")
    print(f"   Colección: {stats['collection_name']}")
    print(f"   Documentos: {stats['total_documents']}")
    print(f"   Persist dir: {stats['persist_dir']}")


if __name__ == "__main__":
    main()
