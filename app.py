
import streamlit as st
import pandas as pd

from pathlib import Path
from tempfile import TemporaryDirectory

from financial_agent.config import (
    CATEGORIES,
    initialize_directories
)

from financial_agent.pdf_loader import load_all_documents
from financial_agent.chunking import create_document_chunks
from financial_agent.retrieval import SemanticRetriever
from financial_agent.financial_parser import load_financial_tables

from financial_agent.calculations import (
    calculate_revenue_change,
    category_ranking
)

from financial_agent.workflow import (
    build_agent,
    run_agent
)

from financial_agent.charts import (
    create_revenue_chart,
    create_category_chart,
    create_all_charts
)

from financial_agent.pdf_report import (
    build_combined_report
)


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Apple Financial Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Apple Financial Intelligence")

st.caption(
    "Financial Document Analysis Agent | "
    "Apple Form 10-K Reports"
)


# =====================================
# 2. INITIALIZE THE AI SYSTEM
# =====================================

def initialize_system():

    initialize_directories()

    pdf_by_year, pages = load_all_documents()

    chunks = create_document_chunks(pages)

    financial_tables = load_financial_tables(
        pdf_by_year
    )

    retriever = SemanticRetriever()

    retriever.prepare(chunks)

    agent = build_agent(
        retriever,
        financial_tables
    )

    return agent, financial_tables, len(chunks)


if "system" not in st.session_state:

    try:

        with st.spinner("Initializing financial agent..."):

            st.session_state.system = initialize_system()

    except Exception as error:

        st.error(f"Initialization failed: {error}")

        st.stop()


agent, financial_tables, chunk_count = (
    st.session_state.system
)


# =====================================
# 3. SESSION STATE
# =====================================

if "results" not in st.session_state:

    st.session_state.results = []

if "last_result" not in st.session_state:

    st.session_state.last_result = None

if "pdf_bytes" not in st.session_state:

    st.session_state.pdf_bytes = None


# =====================================
# 4. FINANCIAL SUMMARY METRICS
# =====================================

years = sorted(financial_tables)

first_year = years[0]

latest_year = years[-1]

latest_revenue = financial_tables[
    latest_year
]["values"]["Total net sales"]

growth = calculate_revenue_change(
    financial_tables,
    "Total net sales",
    first_year,
    latest_year
)

winner = category_ranking(
    financial_tables,
    latest_year
)[0]


col1, col2, col3 = st.columns(3)

col1.metric(
    f"{latest_year} Revenue",
    f"${latest_revenue / 1000:.2f}B"
)

col2.metric(
    f"{first_year}-{latest_year} Growth",
    f"{growth['percentage_change']:+.2f}%"
)

col3.metric(
    "Top Revenue Category",
    winner["category"]
)


# =====================================
# 5. SIDEBAR
# =====================================

with st.sidebar:

    st.header("System Information")

    st.success("Agent ready")

    st.write("Available years:", years)

    st.write("Indexed chunks:", chunk_count)

    st.write(
        "Successful analyses:",
        len(st.session_state.results)
    )

    st.divider()

    if st.button("Clear analysis history"):

        st.session_state.results = []

        st.session_state.last_result = None

        st.session_state.pdf_bytes = None

        st.rerun()

    if st.button("Reload financial documents"):

        for key in (
            "system",
            "results",
            "last_result",
            "pdf_bytes"
        ):

            st.session_state.pop(key, None)

        st.rerun()

    st.divider()

    st.caption(
        "Powered by PyMuPDF, Sentence Transformers, "
        "FAISS and LangGraph."
    )


# =====================================
# 6. APPLICATION TABS
# =====================================

overview_tab, agent_tab, reports_tab = st.tabs(
    [
        "Financial Overview",
        "Ask Agent",
        "Reports"
    ]
)


# =====================================
# 7. FINANCIAL OVERVIEW
# =====================================

with overview_tab:

    st.header("Financial Performance")

    financial_df = pd.DataFrame({
        year: financial_tables[year]["values"]
        for year in years
    })

    st.caption("All values are in USD millions.")

    st.dataframe(
        financial_df,
        use_container_width=True
    )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        st.subheader("Annual Revenue")

        with create_revenue_chart(
            financial_tables
        ) as buffer:

            st.image(buffer.getvalue())

    with chart_col2:

        selected_year = st.selectbox(
            "Revenue breakdown by year",
            years,
            index=len(years) - 1
        )

        with create_category_chart(
            financial_tables,
            selected_year
        ) as buffer:

            st.image(buffer.getvalue())


# =====================================
# 8. INTERACTIVE AI AGENT
# =====================================

with agent_tab:

    st.header("Ask the Financial Agent")

    examples = [
        "Compare total revenue between 2023 and 2025",
        "Compare iPhone revenue between 2023 and 2025",
        "How did Services revenue grow between 2023 and 2025?",
        "Which product generated the most revenue in 2025?"
    ]

    with st.expander("Example questions"):

        for example in examples:

            st.write(example)

    with st.form("question_form"):

        question = st.text_input(
            "Enter your financial question",
            placeholder="Compare revenue between 2023 and 2025"
        )

        submitted = st.form_submit_button(
            "Analyze Question"
        )

    if submitted:

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            try:

                with st.spinner("Analyzing documents..."):

                    result = run_agent(
                        agent,
                        question.strip()
                    )

                st.session_state.last_result = result

                if "error" not in result["calculation"]:

                    st.session_state.results.append(
                        result
                    )

                    # Previous PDF is now outdated
                    st.session_state.pdf_bytes = None

            except Exception as error:

                st.session_state.last_result = None

                st.error(f"Analysis failed: {error}")


    result = st.session_state.last_result

    if result is not None:

        st.subheader("Analysis Result")

        if "error" in result["calculation"]:

            st.warning(result["report"])

        else:

            st.success("Analysis completed successfully")

            st.text(result["report"])

            # Display numerical results
            with st.expander("Calculation details"):

                st.json(result["calculation"])

        # Display agent execution steps
        st.subheader("Agent Workflow")

        st.write(
            " → ".join(result["steps_done"])
        )

        # Display retrieved evidence
        st.subheader("Retrieved Context")

        st.caption(
            "Related passages retrieved using semantic "
            "similarity. Financial calculations use "
            "validated table values."
        )

        for hit in result.get("evidence", []):

            label = (
                f"{hit['source']} | "
                f"Page {hit['page']} | "
                f"Score: {hit['score']:.4f}"
            )

            with st.expander(label):

                st.write(hit["text"])

                st.caption(
                    f"Chunk ID: {hit['chunk_id']}"
                )


# =====================================
# 9. PDF REPORTS
# =====================================

with reports_tab:

    st.header("Financial Analysis Reports")

    results = st.session_state.results

    if not results:

        st.info(
            "Complete a successful financial analysis "
            "before generating a report."
        )

    else:

        st.write(
            f"Successful analyses: {len(results)}"
        )

        for i, result in enumerate(results, 1):

            with st.expander(
                f"{i}. {result['question']}"
            ):

                st.text(result["report"])

        if st.button("Generate PDF Report"):

            charts = {}

            try:

                with st.spinner("Generating PDF..."):

                    charts = create_all_charts(
                        financial_tables
                    )

                    with TemporaryDirectory() as folder:

                        output = (
                            Path(folder)
                            / "Financial_Report.pdf"
                        )

                        path = build_combined_report(
                            results,
                            financial_tables,
                            charts,
                            output_path=output
                        )

                        st.session_state.pdf_bytes = (
                            path.read_bytes()
                        )

                st.success("PDF report generated!")

            except Exception as error:

                st.session_state.pdf_bytes = None

                st.error(
                    f"Report generation failed: {error}"
                )

            finally:

                for buffer in charts.values():

                    buffer.close()

        if st.session_state.pdf_bytes is not None:

            st.download_button(
                label="Download Financial Report",
                data=st.session_state.pdf_bytes,
                file_name="Apple_Financial_Report.pdf",
                mime="application/pdf"
            )
