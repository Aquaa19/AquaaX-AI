#ui/app.py

import streamlit as st
import os
import sys
import re
import json
import psutil
import GPUtil
import traceback
import base64
import mimetypes
from datetime import datetime

# Setup project root imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.core import AquaaXAgent
from logger import log_error

# Page configuration
st.set_page_config(
    page_title="AquaaX | Intelligence Orchestrator", 
    page_icon="🧊", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# UI Styling
st.markdown("""
<style>
    .stApp { background: radial-gradient(circle at 50% 50%, #1a1f29 0%, #0e1117 100%); }
    .stChatMessage {
        background-color: rgba(22, 27, 34, 0.6) !important;
        border: 1px solid rgba(48, 54, 61, 0.8) !important;
        border-radius: 15px !important;
        margin-bottom: 10px;
    }
    .thought-container {
        padding: 12px;
        background-color: rgba(13, 17, 23, 0.8);
        border-left: 4px solid #58a6ff;
        border-radius: 4px 12px 12px 4px;
        color: #c9d1d9;
        font-size: 0.9rem;
        margin-bottom: 8px;
    }
    .dir-pill {
        background-color: rgba(56, 139, 253, 0.15);
        color: #58a6ff;
        padding: 2px 10px;
        border-radius: 6px;
        font-weight: 600;
        border: 1px solid rgba(88, 166, 255, 0.3);
    }
    .file-pill {
        background-color: rgba(63, 185, 80, 0.15);
        color: #3fb950;
        padding: 2px 10px;
        border-radius: 6px;
        font-weight: 600;
        border: 1px solid rgba(63, 185, 80, 0.3);
    }
    .stExpander {
        background-color: transparent !important;
        border: 1px solid rgba(88, 166, 255, 0.2) !important;
    }
</style>
""", unsafe_allow_html=True)

def format_ai_message(text):
    """Format file and directory references with pills."""
    if not text: return ""
    text = re.sub(r'\[(.*?)\]', r'<span class="dir-pill">📁 \1</span>', text)
    text = re.sub(r'`(.*?)`', r'<span class="file-pill">📄 \1</span>', text)
    return text

def get_hw_stats():
    """Fetch live hardware telemetry."""
    stats = {"cpu": psutil.cpu_percent(), "ram": psutil.virtual_memory().percent}
    try:
        gpus = GPUtil.getGPUs()
        if gpus:
            stats["vram_used"] = round(gpus[0].memoryUsed / 1024, 1)
            stats["gpu_load"] = int(gpus[0].load * 100)
        else:
            stats["vram_used"], stats["gpu_load"] = 0, 0
    except:
        stats["vram_used"], stats["gpu_load"] = 0, 0
    return stats

def render_artifacts(text):
    """Detects file paths in text and renders previews/downloads."""
    # Regex to find paths like data/outputs/file.ext or similar
    # Supports common extensions: pdf, txt, png, jpg, md, py, json
    file_pattern = r'(?:[\w\\/:.-]+)\.(pdf|txt|png|jpg|jpeg|md|py|json)'
    matches = re.findall(file_pattern, text, re.IGNORECASE)
    
    unique_files = set()
    # Extract full paths matching the extension
    for ext in matches:
        # Find the full path associated with this extension
        full_path_match = re.search(r'([\w\\/:.-]+\.' + ext + r')', text, re.IGNORECASE)
        if full_path_match:
            full_path = full_path_match.group(1).strip()
            # Basic validation to ensure it looks like a path and exists
            if (os.path.sep in full_path or '/' in full_path) and os.path.exists(full_path):
                 unique_files.add(full_path)

    if not unique_files:
        return

    st.markdown("---")
    st.markdown("### 📂 Generated Artifacts")
    
    cols = st.columns(len(unique_files))
    for idx, file_path in enumerate(unique_files):
        filename = os.path.basename(file_path)
        ext = filename.split('.')[-1].lower()
        
        with cols[idx]:
            if ext == 'pdf':
                with open(file_path, "rb") as f:
                    base64_pdf = base64.b64encode(f.read()).decode('utf-8')
                pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="400" type="application/pdf"></iframe>'
                st.markdown(pdf_display, unsafe_allow_html=True)
                st.download_button(f"⬇️ Download {filename}", data=open(file_path, "rb"), file_name=filename)
                
            elif ext in ['png', 'jpg', 'jpeg']:
                st.image(file_path, caption=filename, use_container_width=True)
                
            elif ext in ['txt', 'md', 'py', 'json', 'log']:
                with open(file_path, "r", encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                st.download_button(f"⬇️ Download {filename}", data=content, file_name=filename)
                with st.expander(f"📄 Preview {filename}"):
                    st.code(content, language=ext if ext != 'txt' else 'text')

def prepare_export(messages):
    """Format chat logs for export in 24h format."""
    export_data = "--- AQUAAX INTELLIGENCE LOG ---\n"
    export_data += f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    export_data += "Hardware: Lenovo LOQ (RTX 5060)\n\n"
    
    for msg in messages:
        role = "USER" if msg["role"] == "user" else "AQUAAX"
        export_data += f"[{role}]: {msg['content']}\n"
        
        if msg["role"] == "assistant" and "reasoning" in msg and msg["reasoning"]:
            export_data += ">> LOGIC CHAIN:\n"
            for step in msg["reasoning"]:
                export_data += f"   - Step {step['num']}: {step['thought']}\n"
                export_data += f"     System: {step['system']}\n"
        export_data += "-" * 40 + "\n"
    return export_data

# Sidebar with synchronized telemetry
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/000000/processor.png", width=60)
    st.title("AquaaX Core")
    
    hw = get_hw_stats()
    col1, col2 = st.columns(2)
    with col1:
        st.metric("GPU Load", f"{hw['gpu_load']}%")
        st.metric("CPU Use", f"{hw['cpu']}%")
    with col2:
        st.metric("VRAM Used", f"{hw['vram_used']} GB")
        st.metric("RAM Use", f"{hw['ram']}%")

    st.markdown("---")
    
    if 'messages' in st.session_state and len(st.session_state.messages) > 0:
        log_text = prepare_export(st.session_state.messages)
        st.download_button(
            label="📂 Export Intelligence Log",
            data=log_text,
            file_name=f"AquaaX_Log_{datetime.now().strftime('%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )

    if st.button("🗑️ Purge Context", use_container_width=True):
        st.session_state.messages = []
        if 'agent' in st.session_state:
            st.session_state.agent.memory.clear()
        st.cache_resource.clear()
        st.rerun()

# Logic Engine Initialization
if 'agent' not in st.session_state:
    with st.spinner("Locking 33/33 Layers to RTX 5060..."):
        st.session_state.agent = AquaaXAgent()

if 'messages' not in st.session_state:
    st.session_state.messages = []

# Persisted Chat History Rendering
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        content = format_ai_message(message["content"]) if message["role"] == "assistant" else message["content"]
        st.markdown(content, unsafe_allow_html=True)
        
        if message["role"] == "assistant":
            # Render artifacts for past messages too
            render_artifacts(message["content"])
            
            if "reasoning" in message and message["reasoning"]:
                with st.expander("👁️ View Logic Chain", expanded=False):
                    for step in message["reasoning"]:
                        st.markdown(f"**Step {step['num']}**")
                        st.markdown(f"<div class='thought-container'>{step['thought']}</div>", unsafe_allow_html=True)
                        st.caption(f"🔧 {step['system']}")

# Command Execution Loop
if prompt := st.chat_input("Dispatch command..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        final_answer = ""
        current_reasoning = []
        
        try:
            with st.status("🧠 AquaaX Logic Chain", expanded=True) as status:
                chain_container = st.container()
                step_placeholders = {}
                
                for update in st.session_state.agent.handle_query_iterative(prompt):
                    if update["type"] == "step_update":
                        num = update['step_num']
                        current_reasoning.append({
                            "num": num,
                            "thought": update['thought'],
                            "system": update['system']
                        })
                        
                        if num not in step_placeholders:
                            step_placeholders[num] = chain_container.empty()
                        
                        with step_placeholders[num].container():
                            st.markdown(f"**ITERATION {num}**")
                            st.markdown(f"<div class='thought-container'><b>THOUGHT:</b> {update['thought']}</div>", unsafe_allow_html=True)
                            st.caption(f"🔧 {update['system']}")
                            st.divider()
                    
                    elif update["type"] == "answer":
                        final_answer = update["content"]
                
                status.update(label="⚡ Logic Complete", state="complete", expanded=False)

            if final_answer:
                st.markdown(format_ai_message(final_answer), unsafe_allow_html=True)
                render_artifacts(final_answer) # Live render of artifacts
                
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": final_answer,
                    "reasoning": current_reasoning
                })
        
        except Exception as e:
            error_trace = traceback.format_exc()
            error_msg = f"UI CRITICAL FAILURE: {str(e)}\n{error_trace}"
            log_error(error_msg, context=f"User Prompt: {prompt}")
            st.error(f"❌ An internal error occurred: {str(e)}. Check logging/Error Logging/ for details.")