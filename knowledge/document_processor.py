"""
Document processing module for RAG system.
Handles PDF document processing and text extraction.
"""

import os
import logging
from typing import List, Dict, Any, Optional
import pandas as pd
from pathlib import Path

try:
    import PyPDF2
    import pdfplumber
    from sentence_transformers import SentenceTransformer
    import faiss
    import numpy as np
except ImportError as e:
    logging.warning(f"Some RAG dependencies not installed: {e}")
    # Set numpy as None if not available
    np = None

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """
    A class to process documents for the RAG system.
    Handles PDF parsing, text extraction, and vector embedding generation.
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the DocumentProcessor.
        
        Args:
            model_name (str): Name of the sentence transformer model to use
        """
        self.model_name = model_name
        self.model = None
        self.documents = []
        self.embeddings = None
        self.index = None
        
    def load_model(self):
        """Load the sentence transformer model."""
        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Loaded model: {self.model_name}")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def process_pdf_documents(self, pdf_directory: str) -> List[Dict[str, Any]]:
        """
        Process PDF documents from a directory.
        
        Args:
            pdf_directory (str): Path to directory containing PDF files
            
        Returns:
            List[Dict[str, Any]]: List of processed documents
        """
        if self.model is None:
            self.load_model()
        
        documents = []
        pdf_path = Path(pdf_directory)
        
        if not pdf_path.exists():
            logger.error(f"PDF directory not found: {pdf_directory}")
            return documents
        
        for pdf_file in pdf_path.glob("*.pdf"):
            try:
                logger.info(f"Processing PDF: {pdf_file.name}")
                
                # Extract text from PDF
                text_content = self._extract_text_from_pdf(str(pdf_file))
                
                if text_content.strip():
                    document = {
                        'filename': pdf_file.name,
                        'filepath': str(pdf_file),
                        'content': text_content,
                        'chunks': self._chunk_text(text_content),
                        'metadata': {
                            'file_size': pdf_file.stat().st_size,
                            'processed_at': pd.Timestamp.now()
                        }
                    }
                    documents.append(document)
                    logger.info(f"Successfully processed: {pdf_file.name}")
                else:
                    logger.warning(f"No text content extracted from: {pdf_file.name}")
                    
            except Exception as e:
                logger.error(f"Error processing {pdf_file.name}: {str(e)}")
        
        self.documents = documents
        logger.info(f"Processed {len(documents)} documents")
        return documents
    
    def _extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text content from a PDF file.
        
        Args:
            pdf_path (str): Path to the PDF file
            
        Returns:
            str: Extracted text content
        """
        text_content = ""
        
        try:
            # Try with pdfplumber first (better for complex layouts)
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content += page_text + "\n"
        except Exception as e:
            logger.warning(f"pdfplumber failed for {pdf_path}, trying PyPDF2: {str(e)}")
            
            try:
                # Fallback to PyPDF2
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text_content += page.extract_text() + "\n"
            except Exception as e2:
                logger.error(f"Both PDF extraction methods failed for {pdf_path}: {str(e2)}")
        
        return text_content.strip()
    
    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text (str): Input text to chunk
            chunk_size (int): Size of each chunk
            overlap (int): Overlap between chunks
            
        Returns:
            List[str]: List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                for i in range(min(100, chunk_size)):
                    if text[end - i] in '.!?':
                        end = end - i + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
        
        return chunks
    
    def generate_embeddings(self):
        """
        Generate embeddings for all document chunks.
        
        Returns:
            Array of embeddings (numpy array if numpy is available)
        """
        if self.model is None:
            self.load_model()
        
        if not self.documents:
            logger.warning("No documents to process")
            return [] if np is None else np.array([])
        
        all_chunks = []
        for doc in self.documents:
            all_chunks.extend(doc['chunks'])
        
        logger.info(f"Generating embeddings for {len(all_chunks)} chunks")
        
        try:
            embeddings = self.model.encode(all_chunks, show_progress_bar=True)
            self.embeddings = embeddings
            logger.info(f"Generated embeddings with shape: {embeddings.shape}")
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    def build_index(self):
        """
        Build FAISS index for similarity search.
        
        Returns:
            Built FAISS index (if faiss is available)
        """
        if self.embeddings is None:
            self.generate_embeddings()
        
        if self.embeddings is None or len(self.embeddings) == 0:
            logger.error("No embeddings available to build index")
            return None
        
        if faiss is None:
            logger.error("FAISS not available - cannot build index")
            return None
        
        # Create FAISS index
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        normalized_embeddings = self.embeddings / np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        
        # Add embeddings to index
        self.index.add(normalized_embeddings.astype('float32'))
        
        logger.info(f"Built FAISS index with {self.index.ntotal} vectors")
        return self.index
    
    def search_similar_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents based on query.
        
        Args:
            query (str): Search query
            top_k (int): Number of top results to return
            
        Returns:
            List[Dict[str, Any]]: List of similar documents with scores
        """
        if self.model is None:
            self.load_model()
        
        if self.index is None:
            self.build_index()
        
        if self.index is None or len(self.documents) == 0:
            logger.warning("No index or documents available for search")
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.model.encode([query])
            query_embedding = query_embedding / np.linalg.norm(query_embedding, axis=1, keepdims=True)
            
            # Search in index
            scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
            
            # Get results
            results = []
            chunk_index = 0
            
            for doc in self.documents:
                for chunk in doc['chunks']:
                    if chunk_index in indices[0]:
                        score_idx = list(indices[0]).index(chunk_index)
                        results.append({
                            'document': doc['filename'],
                            'chunk': chunk,
                            'score': float(scores[0][score_idx]),
                            'metadata': doc['metadata']
                        })
                    chunk_index += 1
            
            # Sort by score and return top results
            results.sort(key=lambda x: x['score'], reverse=True)
            return results[:top_k]
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    def get_document_summary(self) -> Dict[str, Any]:
        """
        Get summary of processed documents.
        
        Returns:
            Dict[str, Any]: Document processing summary
        """
        if not self.documents:
            return {'total_documents': 0, 'total_chunks': 0}
        
        total_chunks = sum(len(doc['chunks']) for doc in self.documents)
        total_size = sum(doc['metadata']['file_size'] for doc in self.documents)
        
        return {
            'total_documents': len(self.documents),
            'total_chunks': total_chunks,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'documents': [
                {
                    'filename': doc['filename'],
                    'chunks': len(doc['chunks']),
                    'size_mb': round(doc['metadata']['file_size'] / (1024 * 1024), 2)
                }
                for doc in self.documents
            ]
        }
