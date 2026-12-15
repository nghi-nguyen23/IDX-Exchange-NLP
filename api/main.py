import sys
import pandas as pd
from pathlib import Path
from fastapi.responses import JSONResponse

# Allow imports from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from fastapi import FastAPI, HTTPException, Request

from api.models import (
    SearchRequest,
    QueryRequest,
    TextRequest,
    SummaryRequest,
    ComplianceRequest,
)

from api.cache import cache
from api.rate_limiter import is_rate_limited

from scripts.query_parser import QueryParser
from scripts.entity_extractor import EntityExtractor
from scripts.listing_summarizer import ListingSummarizer
from scripts.compliance_checker import ComplianceChecker
from scripts.semantic_search import SemanticSearcher


app = FastAPI(
    title="Real Estate NLP API",
    version="1.0.0"
)


# Initialize NLP components

query_parser = QueryParser()
entity_extractor = EntityExtractor()
summarizer = ListingSummarizer()
compliance_checker = ComplianceChecker()
semantic_searcher = SemanticSearcher()

# Load listings and build semantic search index
listings_df = pd.read_csv(
    PROJECT_ROOT / "data/processed/listing_sample.csv"
)

remarks = (
    listings_df["remarks"]
    .fillna("")
    .astype(str)
    .tolist()
)

semantic_searcher.build_index(remarks)


# Rate limiting middleware
# 10 requests per second per IP

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    ip_address = request.client.host

    if is_rate_limited(ip_address):
        return JSONResponse(
            status_code=429,
            content={
                "detail": "Rate limit exceeded. Maximum 10 requests per second."
            }
        )

    response = await call_next(request)

    return response

# 1. Health endpoint

@app.get("/health")
def health():
    return {
        "status": "ok"
    }


# 2. Parse Query

@app.post("/parse-query")
def parse_query(request: QueryRequest):
    cache_key = f"parse:{request.query}"

    cached = cache.get(cache_key)

    if cached is not None:
        return cached

    filters = query_parser.parse(request.query)

    result = {
        "query": request.query,
        "filters": filters
    }

    cache.set(cache_key, result)

    return result


# 3. Extract Entities

@app.post("/extract-entities")
def extract_entities(request: TextRequest):
    cache_key = f"entities:{request.text}"

    cached = cache.get(cache_key)

    if cached is not None:
        return cached

    entities = entity_extractor.extract_all(request.text)

    result = {
        "text": request.text,
        "entities": entities
    }

    cache.set(cache_key, result)

    return result


# 4. Summarize Listing

@app.post("/summarize")
def summarize_listing(request: SummaryRequest):
    cache_key = f"summary:{request.model_dump_json()}"

    cached = cache.get(cache_key)

    if cached is not None:
        return cached

    entities = entity_extractor.extract_all(request.text)

    listing_record = {
        "beds": request.beds,
        "baths": request.baths,
        "price": request.price,
        "L_City": request.city
    }

    summary = summarizer.extractive_summary(
        request.text,
        entities,
        listing_record=listing_record,
        num_sentences=2
    )

    result = {
        "summary": summary
    }

    cache.set(cache_key, result)

    return result


# 5. Compliance Check

@app.post("/check-compliance")
def check_compliance(request: ComplianceRequest):
    cache_key = f"compliance:{request.text}"

    cached = cache.get(cache_key)

    if cached is not None:
        return cached

    result = compliance_checker.check_listing(request.text)

    cache.set(cache_key, result)

    return result


# 6. Semantic Search

@app.post("/search")
def search_listings(request: SearchRequest):
    if semantic_searcher.index is None:
        raise HTTPException(
            status_code=503,
            detail="Semantic search index has not been loaded."
        )

    cache_key = f"search:{request.query}:{request.top_k}"

    cached = cache.get(cache_key)

    if cached is not None:
        return cached

    filters = query_parser.parse(request.query)

    semantic_results = semantic_searcher.search(
        request.query,
        request.top_k
    )

    results = []

    for result in semantic_results:
        cleaned_result = {}

        for key, value in result.items():
            if hasattr(value, "item"):
                value = value.item()

            cleaned_result[key] = value

        results.append(cleaned_result)

    response = {
        "query": request.query,
        "filters": filters,
        "results": results,
        "count": len(results)
    }

    cache.set(cache_key, response)

    return response


# 7. Cache Status

@app.get("/cache")
def cache_status():
    return {
        "cached_items": len(cache.cache)
    }


# 8. Clear Cache

@app.delete("/cache")
def clear_cache():
    cache.clear()

    return {
        "message": "Cache cleared"
    }