import streamlit as st
import requests
import os

API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="CivicAgent AI", page_icon="🏛️", layout="wide")
st.title("🏛️ CivicAgent AI")
st.caption("Multi-Agent Public-Service Assistant with Responsible AI")

with st.sidebar:
    st.header("Specialist agents")
    st.markdown("- 🎓 Education Agent")
    st.markdown("- 🚌 Transport Agent")
    st.markdown("- 🏙️ Civic Agent")
    st.markdown("- 🤖 General AI Agent")
    st.divider()
    st.caption("Responses may require verification against official sources.")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        if item.get("agent"):
            st.caption(f"Handled by: {item['agent']}")
        st.markdown(item["content"])

prompt = st.chat_input("Ask about education, transport, civic services or anything else...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
    with st.chat_message("assistant"):
        with st.spinner("Selecting the right agent and preparing an answer..."):
            try:
                response = requests.post(f"{API}/chat", json={"message": prompt, "history": history[-8:]}, timeout=240)
                response.raise_for_status()
                data = response.json()
                st.caption(f"Handled by: {data['agent']}")
                st.markdown(data["answer"])
                st.session_state.messages.append({"role": "assistant", "content": data["answer"], "agent": data["agent"]})
            except Exception as exc:
                message = f"Could not reach CivicAgent backend: {exc}. Check that FastAPI is running."
                st.error(message)
                st.session_state.messages.append({"role": "assistant", "content": message})
