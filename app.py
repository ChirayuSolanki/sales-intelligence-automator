import streamlit as st
from core.research import research_graph
from core.models import SalesBrief
import asyncio
from concurrent.futures import ThreadPoolExecutor

st.set_page_config(page_title="Sales Intelligence Automator", layout="wide")
st.title("🚀 Sales Intelligence Automator")
st.caption("Automated lead research → Structured sales briefs")

# Input
st.subheader("Enter Leads")
leads_input = st.text_area(
    "One lead per line (URL or company name + location)",
    value="""https://www.houstonroofingonline.com
BrightPlay Turf – Artificial Turf & Landscaping, Chicago IL
https://www.springhilllandscaping.com
Joe's Backyard Landscaping – Phoenix AZ
https://www.centraltexasbarkery.com
Sunrise Plumbing & Drain Services – Tampa FL
https://www.denverlockandsafe.com
Green Leaf Lawn Care – Columbus OH
https://www.redtruckbakery.com
Blue Ridge HVAC Services – Roanoke VA
Acme Roofing & Construction – Dallas TX
https://www.bostonplumbing.com
Pacific Northwest Tree Care – Portland OR
Maple Street Auto Repair – Madison WI
https://www.piedmontmoving.com""",
    height=300
)

if st.button("🔍 Research All Leads", type="primary"):
    leads = [line.strip() for line in leads_input.splitlines() if line.strip()]
    
    with st.spinner(f"Researching {len(leads)} leads..."):
        results = []
        
        def process_lead(lead):
            try:
                result = research_graph.invoke({"lead": lead})
                return lead, result["sales_brief"]
            except Exception as e:
                return lead, f"Error: {str(e)}"
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(process_lead, leads))
    
    # Display results
    for lead, brief in results:
        with st.expander(f"✅ {lead}", expanded=True):
            if isinstance(brief, str):
                st.error(brief)
            else:
                st.markdown(f"**Company Overview**  \n{brief.company_overview}")
                st.markdown(f"**Core Product / Service**  \n{brief.core_product_or_service}")
                st.markdown(f"**Target Customer**  \n{brief.target_customer_or_audience}")
                st.markdown(f"**B2B Qualification**  \n{brief.b2b_qualification_decision}")
                st.markdown("**Three Sales Questions**")
                for q in brief.three_sales_questions:
                    st.markdown(f"- {q}")
                st.divider()

st.info("✅ Ready for CRM integration. Just call the research function from your backend.")