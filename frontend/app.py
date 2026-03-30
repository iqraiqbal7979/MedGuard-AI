import streamlit as st
import requests
import sys
import os
import tempfile

# ─────────────────────────────────────────
# Module Path Setup
# Add backend, ocr, and visualizer folders to the Python path
# so their modules can be imported directly by name
# ─────────────────────────────────────────
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ocr'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'visualizer'))

from drug_checker  import check_interaction
from drug_detail   import get_medicine_detail
from alternatives  import get_alternatives
from charts        import get_side_effects
import plotly.graph_objects as go
import plotly.express as px

# ─────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────
st.set_page_config(
    page_title="MedGuard AI",
    page_icon="💊",
    layout="wide"
)

# ─────────────────────────────────────────
# Custom CSS — Style the main header and subheader
# ─────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #e63946;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #457b9d;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# App Header
# ─────────────────────────────────────────
st.markdown('<p class="main-header">💊 MedGuard AI</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">🏥 Your Personal Medical Safety Assistant</p>', unsafe_allow_html=True)
st.divider()

# ─────────────────────────────────────────
# Sidebar — Navigation
# ─────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/color/96/000000/caduceus.png", width=80)
st.sidebar.title("🧭 Navigation")
page = st.sidebar.radio("Select a feature:", [
    "🏠 Home",
    "🔄 Drug Interaction Checker",
    "💊 Medicine Detail",
    "🤖 AI Medical Chatbot",
    "🔀 Medicine Alternatives",
    "📊 Side Effects Visualizer",
    "⏰ Medicine Reminder",
    "📸 Prescription Scanner",
])

# ─────────────────────────────────────────
# Sidebar — Settings
# API URL and Groq key are stored in session state so they
# persist across page navigations without re-entering
# ─────────────────────────────────────────
st.sidebar.divider()
st.sidebar.markdown("### ⚙️ Settings")

if 'api_url' not in st.session_state:
    st.session_state.api_url = ""
if 'groq_key' not in st.session_state:
    st.session_state.groq_key = ""

st.session_state.api_url = st.sidebar.text_input(
    "🌐 Colab API URL",
    value=st.session_state.api_url,
    placeholder="https://xxxx.ngrok-free.dev"
)

st.session_state.groq_key = st.sidebar.text_input(
    "🔑 Groq API Key",
    value=st.session_state.groq_key,
    type="password",
    placeholder="gsk_..."
)

st.sidebar.divider()
st.sidebar.markdown("⚠️ **Disclaimer:** For educational purposes only!")


# ═════════════════════════════════════════
# Page 0: Home
# ═════════════════════════════════════════
if page == "🏠 Home":
    st.header("🏠 Welcome to MedGuard AI!")

    # Feature overview cards — one per column
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.info("🔄 **Drug Interaction**\nCheck if 2 medicines are safe to take together")
    with col2:
        st.info("💊 **Medicine Detail**\nComplete info — usage, dosage, warnings")
    with col3:
        st.info("🤖 **AI Chatbot**\nGet answers to medical questions from WHO data")
    with col4:
        st.info("📸 **Prescription Scanner**\nScan medicines automatically from a photo")

    col5, col6, col7 = st.columns(3)
    with col5:
        st.success("🔀 **Alternatives**\nFind safe medicine alternatives")
    with col6:
        st.success("📊 **Side Effects**\nVisualize side effects in charts")
    with col7:
        st.success("⏰ **Reminders**\nSet medicine reminders")

    st.divider()
    st.markdown("### 🚀 How to Use")
    st.markdown("""
    1. Select a **feature** from the left sidebar
    2. Enter the **medicine name**
    3. View the **results**!
    """)


# ═════════════════════════════════════════
# Page 1: Drug Interaction Checker
# ═════════════════════════════════════════
elif page == "🔄 Drug Interaction Checker":
    st.header("🔄 Drug Interaction Checker")
    st.markdown("Enter 2 medicines to check whether they are safe to take together.")

    col1, col2 = st.columns(2)
    with col1:
        drug1 = st.text_input("💊 First Medicine", placeholder="e.g. aspirin")
    with col2:
        drug2 = st.text_input("💊 Second Medicine", placeholder="e.g. warfarin")

    if st.button("🔍 Check Interaction", use_container_width=True):
        if drug1 and drug2:
            with st.spinner("Checking interaction..."):
                result = check_interaction(drug1, drug2)

            if "error" in result:
                st.error(f"❌ {result['error']}")
            elif result['interactions_found']:
                st.error("⚠️ INTERACTION DETECTED!")
                st.error(f"💊 Taking {drug1} + {drug2} together may be dangerous!")
                st.warning("👨‍⚕️ Please consult your doctor immediately!")
            else:
                st.success(f"✅ Safe! No known interaction found between {drug1} and {drug2}.")
        else:
            st.warning("⚠️ Please enter both medicine names!")


# ═════════════════════════════════════════
# Page 2: Medicine Detail
# ═════════════════════════════════════════
elif page == "💊 Medicine Detail":
    st.header("💊 Medicine Detail")
    st.markdown("Enter a medicine name to get complete information.")

    drug_name = st.text_input("Medicine name", placeholder="e.g. aspirin")

    if st.button("🔍 Get Details", use_container_width=True):
        if drug_name:
            with st.spinner("Fetching details..."):
                info = get_medicine_detail(drug_name)

            if "error" in info:
                st.error(f"❌ {info['error']}")
            else:
                st.success(f"✅ Details found for {info['name']}!")
                st.divider()

                # Display medicine info in two columns for a cleaner layout
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("📋 Purpose")
                    st.info(info['purpose'])

                    st.subheader("💡 Usage")
                    st.info(info['usage'][:400])

                    st.subheader("📏 Dosage")
                    st.info(info['dosage'][:400])

                    st.subheader("💊 Active Ingredient")
                    st.info(info['ingredients'])

                with col2:
                    st.subheader("⚠️ Warnings")
                    st.warning(info['warnings'][:400])

                    st.subheader("🚫 Do Not Use If")
                    st.error(info['do_not_use'][:300])

                    st.subheader("🛑 Stop Use If")
                    st.error(info['stop_use'][:300])

                    st.subheader("🤰 Pregnancy Warning")
                    st.warning(info['pregnancy'][:300])
        else:
            st.warning("⚠️ Please enter a medicine name!")


# ═════════════════════════════════════════
# Page 3: AI Medical Chatbot
# ═════════════════════════════════════════
elif page == "🤖 AI Medical Chatbot":
    st.header("🤖 AI Medical Chatbot")
    st.markdown("Ask medical questions — answers are sourced from WHO data via RAG.")

    api_url  = st.session_state.api_url
    groq_key = st.session_state.groq_key

    # Block access if the user has not configured the API settings
    if not api_url or not groq_key:
        st.warning("⚠️ Please enter your API URL and Groq Key in the sidebar first!")
        st.stop()

    # Initialize chat history in session state on first load
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    # Render all previous messages from session state
    for chat in st.session_state.chat_history:
        if chat['role'] == 'user':
            st.chat_message("user").write(chat['message'])
        else:
            st.chat_message("assistant").write(chat['message'])

    # Accept new input from the user
    question = st.chat_input("Type your medical question...")

    if question:
        st.chat_message("user").write(question)
        st.session_state.chat_history.append({
            "role": "user",
            "message": question
        })

        with st.spinner("Searching for an answer..."):
            try:
                # Send the question to the FastAPI backend via the ngrok public URL
                response = requests.post(
                    f"{api_url}/ask",
                    json={
                        "question": question,
                        "groq_api_key": groq_key
                    },
                    headers={"ngrok-skip-browser-warning": "true"},
                    timeout=30
                )
                data   = response.json()
                answer = data['answer'] if data.get('status') == 'success' else f"❌ {data.get('error')}"
            except Exception as e:
                answer = f"❌ Connection Error: {str(e)}"

        st.chat_message("assistant").write(answer)
        st.session_state.chat_history.append({
            "role": "assistant",
            "message": answer
        })

    # Allow the user to clear the conversation history
    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()


# ═════════════════════════════════════════
# Page 4: Medicine Alternatives
# ═════════════════════════════════════════
elif page == "🔀 Medicine Alternatives":
    st.header("🔀 Medicine Alternatives")
    st.markdown("If two medicines interact — find a safe alternative for one of them.")

    col1, col2 = st.columns(2)
    with col1:
        drug_replace = st.text_input("💊 Medicine to replace", placeholder="e.g. aspirin")
    with col2:
        drug_keep = st.text_input("💊 Medicine to keep", placeholder="e.g. warfarin")

    if st.button("🔍 Find Alternatives", use_container_width=True):
        if drug_replace and drug_keep:
            with st.spinner("Searching for alternatives..."):
                alternatives = get_alternatives(drug_replace)

                if not alternatives:
                    st.error("❌ No alternatives found!")
                else:
                    safe   = []
                    unsafe = []

                    # Classify each alternative as safe or unsafe against the kept drug
                    for alt in alternatives:
                        result = check_interaction(alt, drug_keep)
                        if result.get('interactions_found'):
                            unsafe.append(alt)
                        elif 'error' not in result:
                            safe.append(alt)

                    st.divider()
                    if safe:
                        st.success("✅ Safe Alternatives:")
                        for alt in safe:
                            st.success(f"✅ {alt.title()}")
                    else:
                        st.error("❌ No safe alternatives found!")

                    if unsafe:
                        st.warning("⚠️ Unsafe — Please Avoid:")
                        for alt in unsafe:
                            st.error(f"❌ {alt.title()}")

                    st.info("⚠️ Note: Always consult your doctor before switching medications!")
        else:
            st.warning("⚠️ Please enter both medicine names!")


# ═════════════════════════════════════════
# Page 5: Side Effects Visualizer
# ═════════════════════════════════════════
elif page == "📊 Side Effects Visualizer":
    st.header("📊 Side Effects Visualizer")
    st.markdown("Enter a medicine name to visualize its side effects in charts.")

    drug_name = st.text_input("Medicine name", placeholder="e.g. aspirin")

    if st.button("📊 Show Charts", use_container_width=True):
        if drug_name:
            with st.spinner("Loading data..."):
                side_effects = get_side_effects(drug_name)

            if not side_effects:
                st.error(f"❌ No side effects data found for '{drug_name}'!")
            else:
                effects = [item['effect'] for item in side_effects]
                counts  = [item['count']  for item in side_effects]

                col1, col2 = st.columns(2)
                with col1:
                    # Horizontal bar chart — shows absolute report counts per effect
                    fig1 = go.Figure(go.Bar(
                        x=counts,
                        y=effects,
                        orientation='h',
                        marker_color='crimson'
                    ))
                    fig1.update_layout(
                        title=f"💊 {drug_name.upper()} — Top Side Effects",
                        xaxis_title="Reported Cases",
                        height=400,
                        template="plotly_white"
                    )
                    st.plotly_chart(fig1, use_container_width=True)

                with col2:
                    # Pie chart — shows proportional distribution of side effects
                    fig2 = px.pie(
                        names=effects,
                        values=counts,
                        title=f"💊 {drug_name.upper()} — Distribution"
                    )
                    st.plotly_chart(fig2, use_container_width=True)
        else:
            st.warning("⚠️ Please enter a medicine name!")


# ═════════════════════════════════════════
# Page 6: Medicine Reminder
# ═════════════════════════════════════════
elif page == "⏰ Medicine Reminder":
    st.header("⏰ Medicine Reminder")
    st.markdown("Set reminders for your medicines.")

    # Initialize reminders list in session state on first load
    if 'reminders' not in st.session_state:
        st.session_state.reminders = []

    col1, col2, col3 = st.columns(3)
    with col1:
        med_name = st.text_input("💊 Medicine", placeholder="e.g. Aspirin")
    with col2:
        med_time = st.time_input("⏰ Time")
    with col3:
        med_dose = st.text_input("📏 Dosage", placeholder="e.g. 81mg")

    if st.button("➕ Add Reminder", use_container_width=True):
        if med_name:
            st.session_state.reminders.append({
                "medicine": med_name,
                "time":     str(med_time),
                "dosage":   med_dose
            })
            st.success(f"✅ Reminder added for {med_name}!")

    # Display all active reminders with a delete button for each
    if st.session_state.reminders:
        st.divider()
        st.subheader("📋 Your Reminders:")
        for i, r in enumerate(st.session_state.reminders):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.info(f"💊 {r['medicine']} | ⏰ {r['time']} | 📏 {r['dosage']}")
            with col2:
                # Each delete button has a unique key to avoid Streamlit widget conflicts
                if st.button("🗑️", key=f"del_{i}"):
                    st.session_state.reminders.pop(i)
                    st.rerun()


# ═════════════════════════════════════════
# Page 7: Prescription Scanner
# ═════════════════════════════════════════
elif page == "📸 Prescription Scanner":
    st.header("📸 Prescription Scanner")
    st.markdown("Upload a prescription photo — medicines will be scanned automatically.")

    uploaded_file = st.file_uploader(
        "Upload prescription image",
        type=['png', 'jpg', 'jpeg']
    )

    if uploaded_file:
        st.image(uploaded_file, caption="Uploaded Prescription", width=400)

        if st.button("🔍 Scan", use_container_width=True):
            # Save the uploaded file to a temporary path for OCR processing
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = tmp.name

            with st.spinner("Scanning prescription..."):
                from scanner import extract_text, find_medicines
                extracted = extract_text(tmp_path)
                medicines = find_medicines(extracted)

            if not medicines:
                st.error("❌ No medicines detected in the prescription!")
            else:
                st.success(f"✅ Medicines detected: {medicines}")
                st.divider()

                # If multiple medicines found, check all pairwise interactions
                if len(medicines) >= 2:
                    st.subheader("🔍 Interaction Results:")
                    for i in range(len(medicines)):
                        for j in range(i + 1, len(medicines)):
                            result = check_interaction(medicines[i], medicines[j])
                            if result.get('interactions_found'):
                                st.error(f"⚠️ {medicines[i]} + {medicines[j]} — DANGEROUS!")
                            else:
                                st.success(f"✅ {medicines[i]} + {medicines[j]} — Safe!")


# ─────────────────────────────────────────
# Footer — Disclaimer
# ─────────────────────────────────────────
st.divider()
st.markdown("⚠️ **Disclaimer:** MedGuard AI is for educational purposes only. Always consult a qualified doctor before making any medical decisions!")