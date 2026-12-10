import streamlit as st
import httpx

st.set_page_config(page_title="RAG Agentique", page_icon="🤖")
st.title("🤖 Assistant technique agentique")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if query := st.chat_input("Posez votre question…"):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner("Raisonnement en cours…"):
            try:
                resp = httpx.post(
                    "http://localhost:8000/ask",
                    json={"query": query, "thread_id": "streamlit-user"},
                    timeout=60.0,
                )
                data = resp.json()
                st.markdown(data["answer"])
                if data["sources"]:
                    with st.expander("📚 Sources"):
                        for s in data["sources"]:
                            st.write(s)
                if data["tools_used"]:
                    st.caption(f"🛠️ Outils utilisés : {', '.join(data['tools_used'])}")
                st.session_state.messages.append({"role": "assistant", "content": data["answer"]})
            except Exception as e:
                st.error(f"Erreur : {e}")