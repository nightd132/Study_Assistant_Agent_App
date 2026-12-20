import requests
import streamlit as st

API = "http://localhost:8000"

if "active_id" not in st.session_state:
    st.session_state.active_id = None

with st.sidebar:
    st.title("Study assistant")
    if st.button("+ New Chat", use_container_width=True):
        st.session_state.active_id = None
        st.rerun()

    st.subheader("Documents")
    uploaded = st.file_uploader("Upload a PDF", type="pdf")
    if uploaded and st.button("Add to knowledge base", use_container_width=True):
        with st.spinner("Reading the document... (images make this slow)"):
            resp = requests.post(
                f"{API}/documents",
                files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
                timeout=1800,
            )
        if resp.status_code == 201:
            st.success(f"Added {uploaded.name}")
        else:
            st.error(f"Error {resp.status_code}: {resp.text}")

    st.subheader("History")
    for conv in requests.get(f"{API}/conversations").json():
        if st.button(conv["title"], key=conv["id"], use_container_width=True):
            st.session_state.active_id = conv["id"]
            st.rerun()

if st.session_state.active_id:
    history = requests.get(
        f"{API}/conversations/{st.session_state.active_id}/messages"
    ).json()
    for m in history:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

if prompt := st.chat_input("Ask me about anything!"):
    if st.session_state.active_id is None:
        st.session_state.active_id = requests.post(
            f"{API}/conversations", json={"title": "New chat"}
        ).json()["id"]

    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer = requests.post(
                f"{API}/conversations/{st.session_state.active_id}/chat",
                json={"message": prompt},
                timeout=300,
            ).json()["answer"]
        st.markdown(answer)

    st.rerun()