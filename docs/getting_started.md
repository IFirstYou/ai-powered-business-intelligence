# Getting Started

This guide walks you through setting up and running the AI-Powered Business Intelligence Platform.

## Prerequisites

- Python 3.10 or higher
- pip package manager
- (Optional) Docker for containerized deployment
- (Optional) OpenAI API key for LLM features

## Installation

### Option 1: Local Development

```bash
# Clone the repository
git clone https://github.com/IFirstYou/ai-powered-business-intelligence.git
cd ai-powered-business-intelligence

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# For development
pip install -e ".[dev]"
```

### Option 2: Docker

```bash
# Build and run with Docker Compose
cd deployment/docker
docker-compose up -d
```

## Configuration

1. Copy the environment template:
```bash
cp .env.example .env
```

2. Edit `.env` with your settings:
```env
OPENAI_API_KEY=your_api_key_here
LOG_LEVEL=INFO
DEBUG=False
```

## Running the Application

### Dashboard (Streamlit)

```bash
# Using make
make run

# Or directly
streamlit run apps/dashboard/main.py
```

Access at: http://localhost:8501

### API Server (FastAPI)

```bash
# Using make
make run-api

# Or directly
uvicorn api.routes:app --reload --port 8000
```

API docs at: http://localhost:8000/docs

## Quick Start Example

```python
from core.analytics import DataLoader, SalesAnalyzer

# Load and process data
loader = DataLoader("data/raw/sales_data.csv")
data = loader.load_data()
processed = loader.preprocess_data()

# Analyze sales
analyzer = SalesAnalyzer(processed)
trends = analyzer.analyze_sales_trends()
print(f"Total Sales: ${trends['total_sales']:,.2f}")

# Generate AI insights
from llm import InsightGenerator
generator = InsightGenerator()
insights = generator.generate_sales_insights(trends)
```

## Project Structure

```
├── core/           # Core business logic
├── llm/            # LLM integration
├── knowledge/      # RAG system
├── apps/           # Application interfaces
├── api/            # REST API
├── safety/         # Observability
├── config/         # Configuration
├── data/           # Data storage
├── tests/          # Test suite
└── deployment/     # Docker/CI configs
```

## Next Steps

- Read the [Architecture Overview](architecture.md)
- Explore the [API Reference](api_reference.md)
- Check example notebooks in `examples/notebooks/`
