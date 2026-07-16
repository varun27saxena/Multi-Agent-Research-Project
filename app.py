import streamlit as st
from agents import build_reader_agent, build_search_agent, writter_chain, critics_chain

st.set_page_config(page_title="Multi-Agent Research System", page_icon="🔎", layout="wide")


def to_text(x):
    """Normalize chain/agent outputs (str or AIMessage-like) into plain text."""
    return x.content if hasattr(x, "content") else str(x)


def run_pipeline(topic: str) -> dict:
    state = {}

    with st.status("Step 1 — Search agent gathering sources...", expanded=True) as status:
        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })
        state["search_results"] = to_text(search_result["messages"][-1])
        st.write(state["search_results"])
        status.update(label="Step 1 — Search complete", state="complete")

    with st.status("Step 2 — Reader agent scraping top resource...", expanded=True) as status:
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:800]}"
            )]
        })
        state["scrapped_content"] = to_text(reader_result["messages"][-1])
        st.write(state["scrapped_content"])
        status.update(label="Step 2 — Scraping complete", state="complete")

    with st.status("Step 3 — Writer drafting report...", expanded=True) as status:
        research_combined = (
            f"SEARCH RESULTS : \n {state['search_results']} \n\n"
            f"DETAILED SCRAPED CONTENT : \n {state['scrapped_content']}"
        )
        state["report"] = to_text(writter_chain.invoke({
            "topic": topic,
            "research": research_combined
        }))
        st.markdown(state["report"])
        status.update(label="Step 3 — Report drafted", state="complete")

    with st.status("Step 4 — Critic reviewing report...", expanded=True) as status:
        state["feedback"] = to_text(critics_chain.invoke({"report": state["report"]}))
        st.write(state["feedback"])
        status.update(label="Step 4 — Review complete", state="complete")

    return state


st.title("🔎 Multi-Agent Research System")
st.caption("Search agent → Reader agent → Writer chain → Critic chain")

if "state" not in st.session_state:
    st.session_state.state = {}
if "running" not in st.session_state:
    st.session_state.running = False

with st.sidebar:
    st.header("New Research")
    topic = st.text_input("Research topic", placeholder="e.g. Impact of AI on healthcare in 2026")
    run_btn = st.button("Run Pipeline", type="primary", disabled=st.session_state.running)
    st.divider()
    if st.button("Clear results"):
        st.session_state.state = {}
        st.rerun()

if run_btn:
    if not topic or not topic.strip():
        st.sidebar.error("Enter a topic first.")
    else:
        st.session_state.running = True
        try:
            result = run_pipeline(topic.strip())
            result["topic"] = topic.strip()
            st.session_state.state = result
        except Exception as e:
            st.error(f"Pipeline failed: {e}")
        finally:
            st.session_state.running = False

if st.session_state.state:
    state = st.session_state.state
    st.divider()
    st.subheader(f"📄 Results: {state.get('topic', '')}")

    tab_report, tab_feedback, tab_search, tab_scraped = st.tabs(
        ["Final Report", "Critic Feedback", "Search Results", "Scraped Content"]
    )
    with tab_report:
        st.markdown(state.get("report", "—"))
    with tab_feedback:
        st.write(state.get("feedback", "—"))
    with tab_search:
        st.text(state.get("search_results", "—"))
    with tab_scraped:
        st.text(state.get("scrapped_content", "—"))

    st.download_button(
        "Download report (.md)",
        data=str(state.get("report", "")),
        file_name=f"{state.get('topic', 'report').replace(' ', '_')}_report.md",
        mime="text/markdown",
    )
elif not run_btn:
    st.info("Enter a topic in the sidebar and click **Run Pipeline** to start.")