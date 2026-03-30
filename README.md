# 💊 MedGuard AI
### AI-Powered Personal Medical Safety Assistant

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.0+-red)
![LangChain](https://img.shields.io/badge/LangChain-latest-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📌 Overview

**MedGuard AI** is an intelligent medical safety assistant built using cutting-edge AI technologies. It helps patients, doctors, and pharmacists make safer medication decisions by providing real-time drug interaction checks, detailed medicine information, and AI-powered medical consultations — all powered by official medical databases and large language models.

> ⚠️ **Disclaimer:** MedGuard AI is strictly for educational purposes only. Always consult a licensed medical professional before making any healthcare decisions.

---

## 🚀 Features

| Feature | Description | Technology |
|---|---|---|
| 🔄 Drug Interaction Checker | Check if 2 medicines are safe to take together | RxNorm + OpenFDA API |
| 💊 Medicine Detail Page | Complete drug info — usage, dosage, warnings | OpenFDA API |
| 🤖 AI Medical Chatbot | Ask medical questions — answers from WHO data | RAG + LangChain + Groq |
| 📸 Prescription Scanner | Scan prescription images — auto detect medicines | EasyOCR + OpenCV |
| 🔀 Medicine Alternatives | Find safe alternatives for interacting medicines | RxNorm + OpenFDA |
| 📊 Side Effects Visualizer | Visual charts of drug side effects | Plotly + OpenFDA |
| ⏰ Medicine Reminder | Set daily medicine reminders | Schedule library |

---

## 🛠️ Tech Stack

### Backend
- **Python 3.10+**
- **FastAPI** — REST API for RAG chatbot
- **LangChain** — RAG pipeline
- **ChromaDB** — Vector database for medical documents
- **Groq LLM** — Fast inference (LLaMA 3.3 70B)
- **HuggingFace Embeddings** — sentence-transformers/all-MiniLM-L6-v2

### Frontend
- **Streamlit** — Interactive web interface

### AI & ML
- **RAG (Retrieval Augmented Generation)** — WHO Model Formulary 2008
- **EasyOCR** — Optical Character Recognition
- **OpenCV** — Image preprocessing

### APIs
- **RxNorm API** — Drug identification (NIH)
- **OpenFDA API** — Drug information & interactions (FDA)

---

## 📁 Project Structure
```
MedGuard-AI/
├── backend/
│   ├── drug_checker.py       # Drug interaction checker
│   ├── drug_detail.py        # Medicine detail page
│   ├── alternatives.py       # Medicine alternatives
│   ├── reminder.py           # Medicine reminder system
│   └── main.py               # FastAPI entry point
├── frontend/
│   └── app.py                # Streamlit UI
├── rag/
│   ├── data/                 # Medical PDFs (WHO Formulary)
│   └── chatbot.py            # RAG pipeline
├── ocr/
│   ├── scanner.py            # Prescription scanner
│   └── create_test_image.py  # Test image generator
├── visualizer/
│   └── charts.py             # Side effects charts
├── .env.example              # Environment variables template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10 or higher
- Git
- Google Colab account (for RAG chatbot)
- Groq API key (free)

---

### Step 1 — Clone the Repository
```bash
git clone https://github.com/your_username/MedGuard-AI.git
cd MedGuard-AI
```

### Step 2 — Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate
```

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Add your Groq API key in .env
GROQ_API_KEY=your_groq_api_key_here
```

### Step 5 — Setup RAG Chatbot (Google Colab)
1. Open [Google Colab](https://colab.research.google.com)
2. Upload `WHO Model Formulary 2008 PDF`
3. Run the RAG setup notebook
4. Copy the generated **ngrok URL**
5. Paste it in the Streamlit sidebar

### Step 6 — Run the Application
```bash
cd frontend
streamlit run app.py
```

Open your browser at `http://localhost:8501` 🚀

---

## 🔑 API Keys Required

| API | Purpose | Cost | Link |
|---|---|---|---|
| **Groq API** | LLM inference | Free | [console.groq.com](https://console.groq.com) |
| **RxNorm API** | Drug identification | Free | [rxnav.nlm.nih.gov](https://rxnav.nlm.nih.gov) |
| **OpenFDA API** | Drug information | Free | [open.fda.gov](https://open.fda.gov) |
| **Ngrok** | Colab tunnel | Free | [ngrok.com](https://ngrok.com) |

---

## 📊 System Architecture
```
┌─────────────────────────────────────────┐
│           Streamlit Frontend             │
│              (app.py)                    │
└──────────────┬──────────────────────────┘
               │
       ┌───────▼────────┐
       │   Backend APIs  │
       └───────┬─────────┘
               │
    ┌──────────┼──────────────┐
    │          │              │
    ▼          ▼              ▼
RxNorm     OpenFDA       FastAPI
  API        API      (Google Colab)
  │           │              │
Drug ID    Drug Info      RAG Chain
           Details     LangChain +
                       ChromaDB +
                       Groq LLM
```

---

## 🧪 Test Cases

### Drug Interaction Checker
```
✅ warfarin + aspirin    → DANGEROUS interaction
✅ amoxicillin + paracetamol → Safe
❌ xyz123 + abc456       → Error (not found)
```

### Medicine Detail
```
✅ aspirin      → Complete info
✅ ibuprofen    → Complete info
❌ xyzabc       → Error (not found)
```

### Prescription Scanner
```
✅ Clear printed prescription → Medicines detected
✅ Aspirin + Warfarin image   → Interaction found
❌ Blank image                → No medicines found
```

---

## 🔮 Future Improvements

- [ ] Docker deployment
- [ ] Handwritten prescription support (TrOCR)
- [ ] Urdu language support
- [ ] Mobile app (Flutter)
- [ ] Patient history management
- [ ] Doctor dashboard
- [ ] Hospital system integration

---
