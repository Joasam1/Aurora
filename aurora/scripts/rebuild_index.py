"""Rebuild the Aurora vector store index from local PDFs."""
from __future__ import annotations

from pathlib import Path


def rebuild_index(pdf_dir: str = "aurora/data/pdfs", index_path: str = "aurora/memory/vector_store/index.faiss") -> None:
    """Parse all PDFs in *pdf_dir* and rebuild the FAISS index.

    Args:
        pdf_dir:    Directory containing PDF files.
        index_path: Output path for the FAISS index.
    """
    from aurora.utils.pdf_parser import PDFParser
    from aurora.utils.text_cleaner import TextCleaner
    from aurora.retrieval.corpus_retriever import CorpusRetriever

    pdf_path = Path(pdf_dir)
    pdf_files = list(pdf_path.glob("*.pdf"))

    if not pdf_files:
        print(f"No PDF files found in {pdf_dir}.")
        return

    print(f"Found {len(pdf_files)} PDF file(s). Parsing…")
    parser = PDFParser()
    cleaner = TextCleaner()
    documents = []

    for pdf in pdf_files:
        print(f"  Parsing: {pdf.name}")
        parsed = parser.parse(str(pdf))
        if parsed.get("text"):
            parsed["text"] = cleaner.clean(parsed["text"])
            parsed["title"] = parsed.get("metadata", {}).get("title") or pdf.stem
            chunks = parser.chunk_text(parsed["text"])
            for i, chunk in enumerate(chunks):
                documents.append({
                    "title": parsed["title"],
                    "text": chunk,
                    "source": str(pdf),
                    "chunk_id": i,
                })

    if not documents:
        print("No text extracted from PDFs.")
        return

    print(f"Indexing {len(documents)} text chunks…")
    retriever = CorpusRetriever(index_path=index_path)
    retriever.index_documents(documents)
    retriever.vector_store.save()
    print(f"✅ Index rebuilt: {len(documents)} chunks → {index_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Rebuild Aurora's vector store index.")
    parser.add_argument("--pdf-dir", default="aurora/data/pdfs")
    parser.add_argument("--index-path", default="aurora/memory/vector_store/index.faiss")
    args = parser.parse_args()
    rebuild_index(args.pdf_dir, args.index_path)
