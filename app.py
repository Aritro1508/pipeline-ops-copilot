import os, requests, streamlit as st

API = os.getenv("API_URL", "https://localhost:8000")

st.title("Pipeline Ops Copilot")
q = st.text_input("Describe the failure or ask about the procedure")

if q:
    with st.spinner("Searching runbooks..."):
        r = requests.post(f"{API}/ask", json={"question": q}, timeout=60)
    if r.ok:
        data = r.json()
        st.markdown(data["answer"])
        with st.expander("Retrieved context"):
            for s in data["sources"]:
                st.caption(f"{s['source']} › {s['section']} (distance {s['distance']:.2f})")
                st.text(s["text"])

    else:
        st.error(f"API error {r.status_code}: {r.json().get('detail')}")