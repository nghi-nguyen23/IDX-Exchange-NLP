# IDX Exchange NLP — Real Estate Search & Listing Intelligence

## Overview

This project is a Real Estate Listing Intelligence System developed during the IDX Exchange NLP Internship.

The goal is to improve traditional real estate search by combining structured MLS data with natural language processing. Instead of relying only on exact filters or keyword matching, users can enter natural-language queries such as:

```text
3 bed homes in San Diego with a pool
```

The system parses the query, applies structured filters, performs semantic search, generates listing summaries, and displays results through a Streamlit web application.

The project uses real MLS property data with over 55,000 listings.

---

## Features

- Text cleaning and normalization
- Real estate taxonomy generation
- Entity extraction
- Natural-language query parsing
- Structured filter extraction
- Semantic search using SentenceTransformers and FAISS
- Query intent classification
- Listing summarization
- Fair Housing compliance checking
- FastAPI REST API
- In-memory caching
- Rate limiting
- Pydantic request validation
- OpenAPI documentation
- Streamlit web interface
- NLP search vs keyword-search comparison
- Query volume and latency metrics
- User satisfaction feedback
- Cloud deployment

---

## System Architecture

```text
User Query
    ↓
Query Parser
    ↓
Semantic Search
    ↓
Structured Filtering
    ↓
Listing Summarizer
    ↓
Streamlit UI
```

Supporting NLP components include:

```text
Text Cleaning
Entity Extraction
Intent Classification
Fair Housing Compliance Checker
```

The frontend communicates with the NLP system through a FastAPI backend.

---

## Tech Stack

### NLP / Machine Learning

- Python
- NLTK
- scikit-learn
- SentenceTransformers
- FAISS
- pandas

### Backend

- FastAPI
- Pydantic
- Uvicorn

### Frontend

- Streamlit

### Development / Deployment

- Docker
- MySQL
- GitHub
- Railway
- Streamlit Community Cloud

---

## Project Structure

```text
IDX-Exchange-NLP/
│
├── api/
│   ├── main.py
│   ├── models.py
│   ├── cache.py
│   └── rate_limiter.py
│
├── scripts/
│   ├── data_loading.py
│   ├── taxonomy_builder.py
│   ├── query_parser.py
│   ├── semantic_search.py
│   ├── listing_summarizer.py
│   ├── compliance_checker.py
│   └── ...
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── models/
│
├── notebooks/
│
├── tests/
│
├── app.py
├── Dockerfile
├── docker-compose.yml
├── requirements-api.txt
├── requirements-ui.txt
└── README.md
```

---

## Performance

| Component | Metric | Result |
|---|---|---:|
| Entity Extraction | F1 Score | 0.913 |
| Query Parser | Supported Filter Accuracy | 92.6% |
| Semantic Search | Relevant Queries | 48 / 50 |
| Semantic Search | Relevance Rate | 96% |
| Semantic Search | Average Latency | 18.68 ms |
| Intent Classifier | Accuracy | 90.24% |
| Listing Summarizer | ROUGE-L | 0.491 |
| Summary Evaluation | Overall Rating | 3.90 / 5 |
| Compliance Checker | Precision | 100% |
| Compliance Checker | Recall | 100% |

---

## API

The FastAPI backend provides endpoints including:

```text
GET    /health
POST   /parse-query
POST   /extract-entities
POST   /summarize
POST   /check-compliance
POST   /search
GET    /cache
DELETE /cache
```

Interactive API documentation is automatically generated using OpenAPI.

Deployed API documentation:

```text
https://idx-exchange-nlp-production.up.railway.app/docs
```

---

## Web Application

The deployed Streamlit application is available at:

```text
https://real-estate-intelligent-search.streamlit.app
```

The interface allows users to:

1. Enter a natural-language property search.
2. View parsed search filters.
3. View semantic search results.
4. Read generated listing summaries.
5. Compare semantic results with keyword-based search results.
6. View query volume and latency metrics.
7. Submit user feedback.

---

## Example Query

```text
3 bed homes in San Diego with a pool
```

The query parser may extract:

```json
{
  "bedrooms": 3,
  "city": "San Diego",
  "amenities": [
    "pool"
  ]
}
```

The semantic search engine then retrieves relevant listings and applies the structured filters before returning the final results.

---

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/nghi-nguyen23/IDX-Exchange-NLP.git
cd IDX-Exchange-NLP
```

### 2. Create or activate the Python environment

The project was developed using Python 3.11.

Using Conda:

```bash
conda create -n idx-nlp python=3.11
conda activate idx-nlp
```

### 3. Install API dependencies

```bash
pip install -r requirements-api.txt
```

### 4. Install frontend dependencies

```bash
pip install -r requirements-ui.txt
```

---

## Running the API Locally

From the project directory:

```bash
uvicorn api.main:app --reload
```

The API will run at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

---

## Running the Streamlit App Locally

Open another terminal:

```bash
cd ~/nlp-internship
conda activate idx-nlp
python -m streamlit run app.py
```

The Streamlit application will normally open at:

```text
http://localhost:8501
```

When running locally, the frontend connects to:

```text
http://127.0.0.1:8000
```

---

## Docker

The FastAPI backend can also run inside Docker.

Build the image:

```bash
docker build -t idx-nlp-api .
```

Run the container:

```bash
docker run -p 8000:8000 idx-nlp-api
```

Then open:

```text
http://localhost:8000/docs
```

---

## Development Process

The project was developed incrementally over the internship.

Major stages included:

```text
Week 1  — Taxonomy and data exploration
Week 2  — Text cleaning
Week 3  — Entity extraction
Week 4  — Query parsing
Week 5  — Semantic search
Week 6  — Signal extraction
Week 7  — Query intent classification
Week 8  — Listing summarization
Week 9  — Fair Housing compliance
Week 10 — FastAPI REST API
Week 11 — Product integration and deployment
Week 12 — Final presentation and project documentation
```

---

## Technical Challenges

### Combining Semantic Search and Structured Filters

Semantic similarity alone can return listings that sound relevant but do not satisfy exact user constraints.

The final search pipeline therefore:

```text
1. Parses the natural-language query
2. Retrieves semantically relevant listings
3. Applies structured filters
4. Returns the final ranked results
```

This combines semantic relevance with structured accuracy.

### Deployment Memory Limits

SentenceTransformers and PyTorch required more memory than some free hosting environments provided.

The backend was ultimately deployed using Railway.

### NLTK Deployment Dependency

The summarization component used NLTK sentence tokenization. The required tokenizer resource was available locally but missing in the deployed environment.

The necessary NLTK resources were added during startup so summarization would work correctly in production.

---

## Future Work

Possible improvements include:

- Scale semantic search to millions of listings
- Support more complex natural-language constraints
- Improve price-range parsing
- Connect directly to continuously updated MLS data
- Improve ranking using structured and semantic features together
- Add persistent analytics
- Add production monitoring
- Collect larger-scale user feedback
- Improve summarization quality
- Expand Fair Housing compliance evaluation

---

## Author

**Nghi Nguyen** - team NLP13

IDX Exchange NLP Internship  
Real Estate Search & Listing Intelligence
