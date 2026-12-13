
import streamlit as st
import requests
# Page configuration
st.set_page_config(
    page_title="ResearchPilot AI",
    page_icon="🔎",
    layout="wide"
)

# Application title
st.title("🔎 ResearchPilot AI")

st.write("Your personal AI research assistant.")

# Research input
st.subheader("New Research")

question = st.text_input(
    "What would you like to research?",
    placeholder="Example: What is machine learning?"
)

# Research button
if st.button("Start Research"):
    if question.strip():
        with st.spinner("Researching... Please wait."):
            try:
                response = requests.post(
                    "http://127.0.0.1:8000/research",
                    json={"question": question},
                    timeout=300
                )

                response.raise_for_status()
                result = response.json()

                st.subheader("Research Answer")
                st.write(result.get("answer"))

                st.subheader("Sources")

                for source in result.get("sources", []):
                    st.markdown(
                        f"[{source['title']}]({source['url']})"
                    )

            except requests.exceptions.RequestException as e:
                st.error(f"API connection failed: {e}")

    else:
        st.warning("Please enter a research question.")
