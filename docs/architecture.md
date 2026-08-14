# Architecture Overview

This document describes the architecture of the AI-Powered Business Intelligence Platform.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Applications Layer                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │  Dashboard  │  │     CLI     │  │  REST API   │              │
│  │ (Streamlit) │  │  (Python)   │  │  (FastAPI)  │              │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘              │
└─────────┼────────────────┼────────────────┼─────────────────────┘
          │                │                │
┌─────────▼────────────────▼────────────────▼─────────────────────┐
│                       Core Services                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │    Analytics    │  │   LLM Gateway   │  │   Knowledge     │  │
│  │  (DataLoader,   │  │  (OpenAI GPT,   │  │  (RAG System,   │  │
│  │ SalesAnalyzer)  │  │   Prompts)      │  │   Embeddings)   │  │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
          │                │                │
┌─────────▼────────────────▼────────────────▼─────────────────────┐
│                    Infrastructure Layer                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │     Config      │  │     Safety      │  │      Data       │  │
│  │   (Settings,    │  │   (Logging,     │  │  (Raw, Proc,    │  │
│  │    Env Vars)    │  │    Metrics)     │  │   Embeddings)   │  │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Module Descriptions

### Core Modules

#### `core/analytics/`
- **DataLoader**: Handles data ingestion, preprocessing, and feature engineering
- **SalesAnalyzer**: Performs sales trend analysis, product performance, and customer behavior analysis

#### `llm/`
- **gateway.py**: Unified interface for LLM interactions (OpenAI GPT models)
- **prompt_templates.py**: Centralized prompt management
- **output_parser.py**: Response parsing and validation

#### `knowledge/`
- **document_processor.py**: PDF processing, text extraction, and chunking
- **retriever.py**: Semantic search interface
- **embeddings.py**: Vector embedding generation using Sentence Transformers

### Application Interfaces

#### `apps/dashboard/`
Streamlit-based interactive dashboard for data visualization and AI insights.

#### `apps/cli/`
Command-line interface for batch processing and automation.

#### `api/`
FastAPI-based REST API for programmatic access.

### Infrastructure

#### `safety/`
Production telemetry including logging, metrics collection, and LLM token monitoring.

#### `config/`
Centralized configuration management with environment variable support.

## Data Flow

1. **Data Ingestion**: Raw data (CSV, PDF) loaded via DataLoader/DocumentProcessor
2. **Processing**: Data cleaned, transformed, and feature-engineered
3. **Embedding**: Documents converted to vector embeddings via Sentence Transformers
4. **Storage**: Processed data and embeddings stored in FAISS index
5. **Query**: User queries processed through RAG pipeline
6. **Generation**: LLM generates insights using retrieved context
7. **Presentation**: Results displayed via dashboard/API/CLI

## Technology Stack

| Layer | Technology |
|-------|------------|
| LLM | OpenAI GPT-3.5/GPT-4 |
| Embeddings | Sentence Transformers |
| Vector Store | FAISS |
| Data Processing | Pandas, NumPy |
| Web Framework | Streamlit, FastAPI |
| Visualization | Plotly |
| Containerization | Docker |
| CI/CD | GitHub Actions |
