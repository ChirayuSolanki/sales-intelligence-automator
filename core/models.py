from pydantic import BaseModel, Field
from typing import List

class SalesBrief(BaseModel):
    company_overview: str = Field(..., description="What the company does")
    core_product_or_service: str = Field(..., description="Main product/service offered")
    target_customer_or_audience: str = Field(..., description="Who they sell to")
    b2b_qualification_decision: str = Field(..., description="Yes/No + one-sentence reason. Assume our ICP is B2B companies that could use AI/tech solutions.")
    three_sales_questions: List[str] = Field(..., description="Three specific, high-value questions a sales rep should ask")