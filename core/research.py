
import requests
from bs4 import BeautifulSoup
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Literal
from pydantic import BaseModel, Field

from .models import SalesBrief
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file
llm = ChatOpenAI(model="gpt-4o", temperature=0)
tavily = TavilySearchResults()

# New model for LLM to suggest better search query
class QuerySuggestion(BaseModel):
    search_query: str = Field(..., description="A highly specific search query to gather the missing information")
    reason: str = Field(..., description="Brief explanation of why this query will help")

class ResearchState(TypedDict):
    lead: str
    raw_content: str
    sales_brief: SalesBrief | None
    next_search_query: str | None
    attempts: int
    max_tries: int
    max_results: int

def clean_website_content(url: str) -> str:
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "button"]):
            tag.decompose()
        
        text = soup.get_text(separator="\n", strip=True)
        return "\n".join([line for line in text.splitlines() if line.strip()])[:30000]
    except Exception:
        return "Scraping failed."

def is_content_sufficient(state: ResearchState) -> Literal["generate_query", "end"]:
    brief = state.get("sales_brief")
    if not brief:
        return "generate_query"
    
    attempts = state.get("attempts", 0)
    max_tries = state.get("max_tries", 3)
    
    missing_count = 0
    fields = [brief.company_overview, brief.core_product_or_service, brief.target_customer_or_audience]
    
    for field in fields:
        if not field or "not found" in field.lower() or len(field.strip()) < 30:
            missing_count += 1
    
    if missing_count >= 2 and attempts < max_tries:
        return "generate_query"   # LLM will create better query
    return "end"

def gather_info(state: ResearchState) -> dict:
    attempts = state.get("attempts", 0) + 1
    current_max = state.get("max_results", 5)
    
    lead = state["lead"]
    next_query = state.get("next_search_query")
    existing_content = state.get("raw_content") or ""

    # 1. SCRAPE: If lead is a URL AND we don't have a follow-up query yet (Attempt 1)
    if lead.startswith("http") and not next_query:
        print(f"[Attempt {attempts}] Scraping URL: {lead}")
        new_content = clean_website_content(lead)
        
    # 2. SEARCH: If it's a text lead OR we are looping back with a generated query (Attempt 2+)
    else:
        # Fallback query if lead isn't a URL and it's the first attempt
        search_query = next_query or f"{lead} company overview products services target customers"
        print(f"[Attempt {attempts}] Searching Tavily: {search_query}")
        
        results = tavily.invoke(search_query) # Note: Langchain Tavily tool handles max_results in initialization usually
        
        # Safely parse Tavily results
        if isinstance(results, list):
            new_content = "\n\n".join([r.get("content", "") for r in results if isinstance(r, dict)])
        else:
            new_content = str(results)

    # Accumulate the knowledge! Append new search data to the existing website data.
    if existing_content:
        combined_content = existing_content + "\n\n--- ADDITIONAL SEARCH INFO ---\n\n" + new_content
    else:
        combined_content = new_content

    # LangGraph automatically updates these specific keys in the State
    return {
        "attempts": attempts,
        "raw_content": combined_content,
        "max_results": min(current_max + 3, 15)
    }
def analyze_with_llm(state: ResearchState) -> ResearchState:
    prompt = f"""You are a senior sales intelligence analyst.
Lead: {state['lead']}

Gathered content:
{state['raw_content'][:25000]}

Extract a professional sales brief. 
If any information is missing, write exactly: "Not found in available data"."""

    structured_llm = llm.with_structured_output(SalesBrief)
    brief = structured_llm.invoke(prompt)
    state["sales_brief"] = brief
    return state

def generate_better_query(state: ResearchState) -> ResearchState:
    """LLM decides what is missing and creates a better search query"""
    brief = state["sales_brief"]
    
    prompt = f"""Lead: {state['lead']}

Current Sales Brief:
Company Overview: {brief.company_overview}
Core Product/Service: {brief.core_product_or_service}
Target Customer: {brief.target_customer_or_audience}

Analyze what key information is still missing or too weak.
Generate ONE highly specific and effective search query that will help fill those gaps.
Focus on the most important missing parts."""

    structured_llm = llm.with_structured_output(QuerySuggestion)
    suggestion = structured_llm.invoke(prompt)
    
    state["next_search_query"] = suggestion.search_query
    return state

# Build the graph
workflow = StateGraph(ResearchState)
workflow.add_node("gather", gather_info)
workflow.add_node("analyze", analyze_with_llm)
workflow.add_node("generate_better_query", generate_better_query)

workflow.add_edge(START, "gather")
workflow.add_edge("gather", "analyze")

# Conditional routing using LLM intelligence
workflow.add_conditional_edges(
    "analyze",
    is_content_sufficient,
    {
        "generate_query": "generate_better_query",
        "end": END
    }
)

workflow.add_edge("generate_better_query", "gather")   # Loop back with new query

research_graph = workflow.compile()
