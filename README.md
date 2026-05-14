# LexGuard Core

LexGuard Core is the open-source RAG (Retrieval-Augmented Generation) engine that powers LexGuard AI. It is designed to perform deep statutory audits of privacy policies against the **Digital Personal Data Protection Act (DPDP), 2023** of India.

## 🚀 Features

- **Statutory RAG Engine**: Automatically retrieves relevant sections of the DPDP Act 2023 to provide grounded legal analysis.
- **FastAPI Boilerplate**: Clean, production-ready API structure.
- **PiI Redaction**: Built-in safety net to prevent PII leakage in audit reports.
- **Knowledge Base**: Bundled with a structured reference of the DPDP Act 2023.

## 🛠️ Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   Copy `env.example` to `.env` and add your `GOOGLE_API_KEY`.

3. **Run the Server**:
   ```bash
   python main.py
   ```

## 📂 Structure

- `main.py`: FastAPI entry point and audit endpoints.
- `rag_engine.py`: Core retrieval and prompt enrichment logic.
- `dpdp_knowledge_base.py`: Structured legal reference data.

## ⚖️ Disclaimer

This tool provides AI-generated pre-audit screenings for informational purposes only. It does not constitute legal advice. High-confidence findings should be reviewed by qualified legal counsel.

---
Built with ❤️ by the LexGuard AI team.
