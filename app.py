import streamlit as st
import pandas as pd
import os

from utils import extract_text_from_pdf
from claim_extractor import extract_claims
from verifier import verify_claim

# Load secrets into environment
os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
os.environ["TAVILY_API_KEY"] = st.secrets["TAVILY_API_KEY"]

st.set_page_config(page_title="AI Fact Checker", layout="wide")

st.title("AI-Powered Fact Verification Platform")
st.write("Upload a PDF to verify claims against live web data.")

uploaded_file = st.file_uploader("Upload PDF Report", type="pdf")

if uploaded_file:
    if st.button("Analyze & Verify"):
        with st.status("Processing Document...", expanded=True) as status:

            # Step 1: Extract Text
            st.write("Extracting text from PDF...")
            text = extract_text_from_pdf(uploaded_file)

            # Step 2: Extract Claims
            st.write("Identifying factual claims...")
            claims = extract_claims(text)

            if not claims:
                st.warning("No factual claims found in the document.")
                st.stop()

            # Step 3: Verify Claims
            results = []
            for claim in claims[:10]:
                st.write(f"Verifying: {claim}")
                verification = verify_claim(claim)

                results.append({
                    "Claim": claim,
                    "Status": verification["status"],
                    "Explanation": verification["explanation"],
                    "Source": verification["source"]
                })

            status.update(
                label="Verification Complete!",
                state="complete",
                expanded=False
            )

        # Display Results
        df = pd.DataFrame(results)

        st.subheader("Verification Report")

        if df.empty:
            st.warning("No verification results available.")
            st.stop()

        def color_status(val):
            if val == "Verified":
                return "color: green; font-weight: bold"
            elif val == "Inaccurate":
                return "color: orange; font-weight: bold"
            else:
                return "color: red; font-weight: bold"

        st.dataframe(
            df.style.applymap(color_status, subset=["Status"]),
            use_container_width=True
        )
