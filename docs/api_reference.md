# API Reference

## Core Analytics

### DataLoader

```python
from core.analytics import DataLoader

loader = DataLoader(file_path: str)
```

#### Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `load_data()` | None | `pd.DataFrame` | Load raw data from CSV |
| `preprocess_data()` | None | `pd.DataFrame` | Clean and preprocess data |
| `get_data_info()` | None | `Dict` | Get data statistics and metadata |
| `save_processed_data(path)` | `path: str` | None | Save processed data to CSV |

### SalesAnalyzer

```python
from core.analytics import SalesAnalyzer

analyzer = SalesAnalyzer(data: pd.DataFrame)
```

#### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `analyze_sales_trends()` | `Dict` | Sales trends, growth rates, daily metrics |
| `analyze_product_performance()` | `Dict` | Product rankings and market share |
| `analyze_seasonal_patterns()` | `Dict` | Monthly/quarterly patterns |
| `analyze_customer_behavior()` | `Dict` | Customer segmentation and value |
| `generate_summary_report()` | `Dict` | Executive summary with KPIs |

---

## LLM Integration

### InsightGenerator

```python
from llm import InsightGenerator

generator = InsightGenerator(
    api_key: Optional[str] = None,
    model: str = "gpt-3.5-turbo"
)
```

#### Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `generate_sales_insights(data)` | `data: Dict` | `Dict` | AI-generated sales insights |
| `generate_document_insights(context, query)` | `context: str, query: str` | `Dict` | RAG-based document Q&A |
| `generate_business_recommendations(data)` | `data: Dict` | `List[str]` | Strategic recommendations |

---

## Knowledge (RAG System)

### DocumentProcessor

```python
from knowledge import DocumentProcessor

processor = DocumentProcessor(model_name: str = "all-MiniLM-L6-v2")
```

#### Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `load_model()` | None | None | Load embedding model |
| `process_pdf_documents(directory)` | `directory: str` | `List[Dict]` | Process PDFs from directory |
| `generate_embeddings()` | None | `np.ndarray` | Generate vector embeddings |
| `build_index()` | None | `faiss.Index` | Build FAISS search index |
| `search_similar_documents(query, top_k)` | `query: str, top_k: int` | `List[Dict]` | Semantic search |
| `get_document_summary()` | None | `Dict` | Processing statistics |

---

## Safety Module

### TokenMonitor

```python
from safety import TokenMonitor

monitor = TokenMonitor(budget_limit: Optional[float] = None)
```

#### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `record_usage(prompt_tokens, completion_tokens, model)` | `TokenUsage` | Record API usage |
| `get_total_usage()` | `Dict` | Total token/cost stats |
| `get_daily_usage(days)` | `Dict` | Daily usage breakdown |
| `check_budget()` | `Dict` | Budget status |
| `get_usage_by_model()` | `Dict` | Per-model breakdown |

### MetricsCollector

```python
from safety import MetricsCollector

metrics = MetricsCollector()
```

#### Methods

| Method | Description |
|--------|-------------|
| `increment(name, value, labels)` | Increment counter |
| `gauge(name, value, labels)` | Set gauge value |
| `histogram(name, value, labels)` | Record histogram |
| `timer(name, labels)` | Context manager for timing |
| `get_summary()` | Get all metrics |

---

## Configuration

### Settings

```python
from config import settings

# Available settings
settings.OPENAI_API_KEY      # OpenAI API key
settings.OPENAI_MODEL        # Model name (default: gpt-3.5-turbo)
settings.DATA_DIR            # Data directory path
settings.LOG_LEVEL           # Logging level
settings.DEBUG               # Debug mode flag
```
