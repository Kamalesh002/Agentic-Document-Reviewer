# Weekly Work — Agentic AI Document Review System

This folder contains the implementation files for the 3-week internship milestone plan. Each week builds on the previous, progressively constructing the full multi-agent document review system. All work through **Week 3** is demonstrated via a single `main.py` script.

---

## 📂 Files in This Folder

| File | Week | Purpose |
|------|:----:|---------|
| `prompts.py` | 1 | System prompts with few-shot examples, document type guidelines |
| `models.py` | 1–3 | Pydantic data models (CriticFeedback, DocumentState, etc.) |
| `agents.py` | 2–3 | Writer & Critic agent functions, programmatic guardrails |
| `workflow.py` | 2 | LangGraph state graph, nodes, conditional edges, routing |
| `main.py` | 1–3 | **FastAPI server** — serves UI and API for Weeks 1–3 |
| `static/index.html` | 1–3 | **Web UI** — glassmorphism interface to run the pipeline |
| `.env.example` | Setup | API key configuration template |
| `requirements.txt` | Setup | Python dependencies |

---

## 🚀 Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
copy .env.example .env
# Edit .env and add your GROQ_API_KEY

# 4. Run the server
python main.py

# 5. Open the UI in your browser
#    http://localhost:8000/ui/
#    API docs: http://localhost:8000/docs
```

---

## 📅 Week 1: Prompt Engineering and System Prompts

### Objective
Design the strict system prompts for the two core agents (Writer & Critic). Experiment with few-shot prompting. Test basic API calls.

### Key Files
- **`prompts.py`** — Main deliverable
  - `WRITER_SYSTEM_PROMPT`: 3 critical anti-fabrication rules + few-shot input/output example
  - `CRITIC_SYSTEM_PROMPT`: Negative-scoring rubric (start at 100, subtract 20 per fabrication), JSON output format, negative example
  - `DOCUMENT_TYPE_GUIDELINES`: Per-type templates for meeting_minutes, report, memo, proposal, PRD
  - `get_writer_prompt()` / `get_critic_prompt()`: Merge base prompt + type-specific guidelines
- **`models.py`** — CriticFeedback (structured output schema), DocumentState, DocumentInput

### Demonstrated in `main.py`
- Sections 1A–1E: Prompt overview, few-shot analysis, Writer API call, Critic JSON output, document type guidelines

---

## 📅 Week 2: Implementing the Multi-Agent Graph

### Objective
Build the LangGraph workflow with stateful nodes, edges, and conditional routing logic that loops the Writer-Critic cycle.

### Key Files
- **`workflow.py`** — Main deliverable
  - `create_document_state()`: Initializes DocumentState from input
  - `writer_node()`: Graph node that calls Writer agent, updates state
  - `critic_node()`: Graph node that calls Critic agent, updates state
  - `decision_node()`: Logic gate — checks score threshold (≥90) and revision count
  - `should_continue()`: Conditional edge → returns `"writer"` / `"human_review"` / `"max_revisions"`
  - `DocumentWorkflow`: Class with `_build_graph()`, `start_document()`, `resume_document()`, `get_status()`
- **`agents.py`** — `writer_agent()` and `critic_agent()` called by workflow nodes

### Architecture
```
Entry → writer_node → critic_node → decision_node
               ↑                         |
               |         ┌───────────────┤
               |         ↓               ↓
               └── (score < 90)    (score ≥ 90)  →  human_review → END
                                   (max revisions) → max_revisions → END
```

### Demonstrated in `main.py`
- Sections 2A–2E: State schema, initial state creation, individual node testing, full workflow execution, max revisions guard

---

## 📅 Week 3: Structured Output and Tool Calling

### Objective
Implement Function Calling/Tool Use to force the LLM to output its final review in a strict JSON format. Ensure the backend can predictably parse the AI's output.

### Key Files
- **`agents.py`** — Main deliverable
  - `response_format={"type": "json_object"}`: Forces Groq LLM to return valid JSON
  - JSON parsing with `try/except` fallback (graceful degradation on bad output)
  - `programmatic_validation()`: 6 code-based guardrail checks:
    1. Content inflation ratio (word count draft vs source)
    2. Fabricated numbers/percentages (set difference)
    3. Document type mismatch
    4. Wrong sections for document type
    5. Excessive placeholder count
    6. Sparse source detection
  - Score merging: `final_score = max(0, llm_score - penalties)`
- **`models.py`** — `CriticFeedback` Pydantic model with constraints: `score: int (0-100)`, `passed: bool`, `missing_elements: List[str]`, `improvement_suggestions: List[str]`

### Structured Output Pipeline
```
Critic Prompt (schema definition)
       ↓
Groq LLM with response_format=json_object
       ↓
json.loads() parsing with try/except fallback
       ↓
programmatic_validation() — 6 code-based checks
       ↓
Score merging (LLM score - penalties)
       ↓
CriticFeedback Pydantic model validation
       ↓
Typed, validated output → workflow decision gate
```

### Demonstrated in `main.py`
- Sections 3A–3H: JSON mode, Pydantic validation, graceful fallback, 6 guardrail checks, number extraction, score merging, end-to-end pipeline, type mismatch detection

---

## 📖 Reference
- Full project source: `../` (parent AAA-Document-Review folder)
- API Documentation: Run `python main.py` from parent folder → `http://localhost:8000/docs`
- PRD: `../Agentic_Document_Review_PRD.md`
