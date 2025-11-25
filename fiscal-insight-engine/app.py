# frontend

# app.py
import streamlit as st
import requests
import json

# 1. Configuration
API_URL = "http://localhost:8000/api/v1"
st.set_page_config(page_title="Fiscal Insight Engine", layout="wide")

st.title("📊 Fiscal Insight Engine")
st.markdown("### Autonomous Financial RAG Agent")

# 2. Session State (Chat History)
if "messages" not in st.session_state:
    st.session_state.messages = []

# 3. Sidebar: File Upload
with st.sidebar:
    st.header("1. Upload Document")
    uploaded_file = st.file_uploader("Upload a financial PDF (e.g., 10-K)", type="pdf")
    
    if uploaded_file and "file_uploaded" not in st.session_state:
        with st.spinner("Ingesting document... (This typically takes 20-30s)"):
            try:
                files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
                response = requests.post(f"{API_URL}/ingest", files=files)
                if response.status_code == 200:
                    st.success("✅ Document Indexed Successfully!")
                    st.session_state.file_uploaded = True
                else:
                    st.error(f"Error: {response.text}")
            except Exception as e:
                st.error(f"Connection failed: {e}")

# 4. Chat Interface
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. Handle User Input
if prompt := st.chat_input("Ask a question about the report (e.g. 'What are the risk factors?')"):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Stream the response from the API
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # Connect to your Docker API
            with requests.post(
                f"{API_URL}/chat", 
                json={"question": prompt, "session_id": "streamlit_user"}, 
                stream=True
            ) as r:
                for line in r.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith("data: "):
                            json_str = decoded_line.replace("data: ", "")
                            try:
                                data = json.loads(json_str)
                                if data['type'] == 'token':
                                    full_response += data['content']
                                    message_placeholder.markdown(full_response + "▌")
                                # You can also display sources here if you want!
                            except:
                                pass
            
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"API Error: {e}")