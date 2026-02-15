import streamlit as st
import os
import sys
import re
import json
import psutil
import GPUtil
from datetime import datetime

# Ensure imports work from project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.core import AquaaXAgent

# 1. Page Configuration
st.set_page_config(
    page_title="AquaaX | Intelligence Orchestrator", 
    page_icon="🧊", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Advanced Glassmorphism & UI Styling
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
    .hw-card {
        background: rgba(22, 27, 34, 0.4);
        border: 1px solid #30363d;
        padding: 12px;
        border-radius: 10px;
        margin-top: 10px;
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
    /* Expander Styling */
    .stExpander {
        background-color: transparent !important;
        border: 1px solid rgba(88, 166, 255, 0.2) !important;
    }
</style>
""", unsafe_allow_html=True)

def format_ai_message(text):
    if not text: return ""
    text = re.sub(r'\[(.*?)\]', r'<span class="dir-pill">📁 \1</span>', text)
    text = re.sub(r'`(.*?)`', r'<span class="file-pill">📄 \1</span>', text)
    return text

# 3. Hardware Stats
def get_hw_stats():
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

# 4. Export Functionality
def prepare_export(messages):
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

# 5. Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/000000/processor.png", width=60)
    st.title("AquaaX Core")
    
    # Telemetry
    hw = get_hw_stats()
    col1, col2 = st.columns(2)
    with col1:
        st.metric("GPU Load", f"{hw['gpu_load']}%")
        st.metric("CPU Use", f"{hw['cpu']}%")
    with col2:
        st.metric("VRAM Used", f"{hw['vram_used']} GB")
        st.metric("RAM Use", f"{hw['ram']}%")

    st.markdown("---")
    
    # EXPORT BUTTON
    if 'messages' in st.session_state and len(st.session_state.messages) > 0:
        log_text = prepare_export(st.session_state.messages)
        st.download_button(
            label="📂 Export Intelligence Log",
            data=log_text,
            file_name=f"AquaaX_Log_{datetime.now().strftime('%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )

    # PURGE BUTTON
    if st.button("🗑️ Purge Context", use_container_width=True):
        st.session_state.messages = []
        if 'agent' in st.session_state:
            st.session_state.agent.memory.clear()
        st.cache_resource.clear()
        st.rerun()

# 6. Initialization
if 'agent' not in st.session_state:
    with st.spinner("Locking 33/33 Layers to RTX 5060..."):
        st.session_state.agent = AquaaXAgent()

if 'messages' not in st.session_state:
    st.session_state.messages = []

# 7. Chat History Rendering
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        content = format_ai_message(message["content"]) if message["role"] == "assistant" else message["content"]
        st.markdown(content, unsafe_allow_html=True)
        
        # PERSISTENT THOUGHTS DROPDOWN
        if message["role"] == "assistant" and "reasoning" in message and message["reasoning"]:
            with st.expander("👁️ View Logic Chain", expanded=False):
                for step in message["reasoning"]:
                    st.markdown(f"**Step {step['num']}**")
                    st.markdown(f"<div class='thought-container'>{step['thought']}</div>", unsafe_allow_html=True)
                    st.caption(f"🔧 {step['system']}")

# 8. Command Loop
if prompt := st.chat_input("Dispatch command..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        final_answer = ""
        current_reasoning = []
        
        with st.status("🧠 AquaaX Logic Chain", expanded=True) as status:
            chain_container = st.container()
            step_placeholders = {}
            
            for update in st.session_state.agent.handle_query_iterative(prompt):
                if update["type"] == "step_update":
                    num = update['step_num']
                    
                    # Track reasoning for session storage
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
            # Store everything including the reasoning chain
            st.session_state.messages.append({
                "role": "assistant", 
                "content": final_answer,
                "reasoning": current_reasoning # This saves it permanently
            })