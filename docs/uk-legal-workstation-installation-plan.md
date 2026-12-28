# UK Legal AI Workstation Installation Plan
**Fedora 45 • NVIDIA RTX 5070 (12GB VRAM) • 32GB RAM**  
*All inference local • No cloud uploads • UK law authoritative sources only*

---

## Executive Summary

Build a privacy-first AI workstation for UK legal research, document intelligence, and fact-checking using local models via Ollama. Prioritizes reasoning, OCR, vision capabilities within VRAM constraints while maintaining access to OpenCode's web search/fetch tools for real-time verification against live official sources.

---

## Phase 1: Model Selection & Installation

### Current Models (Preserved)
- `qwen2.5-coder:14b` (9GB) - Code tasks
- `qwen3.5:9b` (6.6GB, Q8_0 quant) - General reasoning

### Recommended Additional Models

#### Reasoning & Legal Analysis
| Model | VRAM | Purpose | Install Command |
|-------|------|---------|------------------|
| `gemma3-27b-it` or `qwen3.5-27b` | 18GB (QLoRA/4-bit) | Complex reasoning, legal analysis | `ollama pull gemma3:27b` |
| `phi-4` or `qwen3.5-8b` | ~6GB | Quick fact-checks, queries | `ollama pull phi-4` (if available) or `ollama pull qwen3.5:8b` |

**Note**: Given 12GB VRAM constraint with system RAM at 18GB free:
- **Optimal setup**: Use smaller models for routine tasks (`qwen3.5:9b`, `phi-3`)  
- **Complex cases**: Offload to CPU/GPU hybrid using QLoRA or larger model on demand
- **Recommendation**: Start with `qwen3.5:9b` + `phi-3` (or similar small model) for daily use

#### OCR & Vision Models
| Model | VRAM | Purpose | Install Command |
|-------|------|---------|------------------|
| `matERN/LightOnOCR-2` | 1.5GB | Text extraction from scans/old documents | `ollama pull mathern/lightonocr-2` |
| `qwen3-vl:8b` | 6.1GB | Layout-aware OCR, document understanding | `ollama pull qwen3-vl:8b` |
| `rolmocr-reducto` (via GGUF) | ~4GB | Lightweight OCR for tight VRAM | External GGUF via llama.cpp if needed |

#### Embedding & Retrieval
| Model | VRAM | Purpose | Install Command |
|-------|------|---------|------------------|
| `bge-m3` or `sentence-transformers/all-MiniLM-L6-v2` | ~2-3GB | RAG embeddings for legislation/cases | `pip install sentence-transformers` |

---

## Phase 2: Document Intelligence Stack

### Required Packages (local-first)

#### Text & PDF Processing
```bash
# Install via pip
pip install pdfplumber pymupdf textstat python-docx markdownify

# Optional: Unstructured for complex layouts
pip install "unstructured[all-docs]"
```

#### Image OCR (non-LLM alternatives)
```bash
# Tesseract + OCR engines
dnf install tesseract tesseract-langpack-eng poppler-utils

# Advanced OCR libraries
pip install easyocr paddleocr
```

### Document Pipeline Architecture

1. **Input**: PDF, DOCX, images, scans (TIFF, PNG, JPG)
2. **Preprocessing**: 
   - `pdfplumber` or `pymupdf` for text extraction
   - OCR fallback (`easyocr`, `LightOnOCR-2`) for low-quality/scanned docs
3. **Embedding**: `sentence-transformers` for RAG indexing
4. **Storage**: ChromaDB (local), SQLite for metadata

---

## Phase 3: UK Legal RAG System

### Data Sources (All Public, No API Keys Needed)

#### Official Sources
- **legislation.gov.uk** - Primary legislation, acts, statutes
- **Find Case Law** (findcase law.co.uk) - Judgments and decisions
- **BAILII** (bailii.org) - Cases, legislation, treaties
- **Law reports**: [www.birdandco.com/law](http://www.birdandco.com/law) for historical cases

#### Jurisdiction Handling
- England & Wales: BAILII + legislation.gov.uk (primary focus)
- Scotland: Scottish Parliament + BAILII Scotland section
- Northern Ireland: NI Assembly + BAILII NI
- **Fact-checking behavior**: Always note jurisdiction distinctions in responses

### RAG Index Architecture

```
┌─────────────────────────────────────────────┐
│         UK Legislation Index                │
│  - Acts of Parliament (current & revoked)   │
│  - Statutory Instruments                    │
│  - Retained EU legislation                  │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│          Case Law Index                     │
│  - Judgments (England/Wales, Scotland, NI)  │
│  - Court decisions & rulings                │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│           Custom Document Store             │
│  - User uploads                           │
│  - Client briefs                         │
│  - Research papers                       │
└─────────────────────────────────────────────┘
```

### Implementation Tools
- **Vector DB**: ChromaDB (local file-based) or Qdrant (lightweight Docker if preferred)
- **Indexing**: Use `unstructured` for document chunking with context retention
- **Search Interface**: OpenCode's native web fetch + LLM reasoning

---

## Phase 4: OpenCode Configuration

### Global Instructions for Legal AI Persona

Create configuration to enforce:
1. **Verification-first behavior** - Always cross-reference claims
2. **Jurisdiction clarity** - Explicitly state which UK jurisdiction applies
3. **Source citation** - Reference legislation.gov.uk, BAILII, or Find Case Law URLs
4. **No hallucinated precedents** - If a case cannot be verified, flag it as unverified

### OpenCode Settings

Edit `~/.opencode/settings` or create if absent:

```json
{
  "global_instructions": [
    "Always cite UK legal sources from legislation.gov.uk, BAILII, or Find Case Law",
    "When uncertain about a legal precedent, note jurisdiction differences (England/Wales vs Scotland)",
    "Flag any unverified claims as 'needs verification' rather than hallucinating",
    "Use official terminology from gov.uk style guides"
  ],
  "default_model_for_research": "qwen3.5:9b",
  "vision_models_available": [
    "qwen3-vl:8b",
    "matERN/LightOnOCR-2"
  ]
}
```

---

## Phase 5: Installation Steps (Ordered)

### Step 1: Verify Environment
```bash
# Confirm GPU availability
nvidia-smi

# Check Ollama version
ollama --version

# List existing models
ollama list
```

### Step 2: Pull Legal Analysis Models
```bash
# Core reasoning model (within VRAM budget)
ollama pull qwen3.5:9b

# Optional: Additional capacity if needed
ollama pull gemma3:27b
```

### Step 3: Install Document Processing
```bash
dnf install tesseract tesseract-langpack-ens poppler-utils libreoffice

python -m pip install --user pdfplumber pymupdf python-docx markdownify \
  sentence-transformers chromadb unstructured "unstructured[all-docs]"
```

### Step 4: Pull Vision/OCR Models
```bash
ollama pull qwen3-vl:8b
ollama pull mathern/lightonocr-2
```

### Step 5: Initialize RAG Store
```bash
# Create ChromaDB persistent store
mkdir -p ~/.local/share/chroma
chroma db init --dir ~/.local/share/chroma \
  --embeddings-model sentence-transformers/all-MiniLM-L6-v2
```

---

## Phase 6: Usage Workflows

### Legal Research Session
1. Load `qwen3.5:9b` via OpenCode
2. Submit query about legislation or case law
3. System performs:
   - Text search + semantic retrieval from RAG index
   - Web fetch to legislation.gov.uk or BAILII for verification
   - Generates response with citations
4. If document attached:
   - `qwen3-vl:8b` extracts text/layout if scanned/image
   - Embeddings added to session context

### Document Review Session
1. Upload PDF/DOCX/images via drag-drop or file picker
2. System parses using:
   - `pymupdf` for clean PDFs
   - `pdfplumber` + OCR fallback for scans
3. Creates index entries with metadata (title, date, jurisdiction if detectable)

### Fact-Checking Mode
1. User submits claim/argument
2. System:
   - Searches RAG for related legislation/cases
   - Fetches official sources via web tools
   - Cross-references multiple jurisdictions if applicable
   - Returns verified + unverified claims separately

---

## Phase 7: Monitoring & Maintenance

### VRAM Management
- Track active model memory with `nvidia-smi`
- Consider model swapping for long sessions if running multiple models
- Set OpenCode to unload unused models after inactivity

### Legal Data Freshness
- Web fetch tools handle live sources automatically
- For offline fallback, consider periodic snapshots of BAILII/legislation.gov.uk

---

## Appendix: Emergency Fallbacks

If VRAM pressure exceeds 12GB:
1. Unload vision model first (`qwen3-vl:8b` uses most resources)
2. Switch OCR to lightweight `LightOnOCR-2` (1.5GB)
3. Use Tesseract for simple text extraction if needed

### Budget Allocation Reference
| Model | VRAM Used | Notes |
|-------|-----------|-------|
| qwen3.5:9b | 6.6GB | Primary reasoning model |
| qwen3-vl:8b | 6.1GB | Vision tasks |
| gemma3:27b (QLoRA) | ~9GB | Larger reasoning (shared RAM+VRAM) |
| LightOnOCR-2 | 1.5GB | OCR fallback |
| sentence-transformers | 2GB | Embeddings |

**Recommendation**: Don't run vision model + large LLM simultaneously; use routing to balance load.

---

## Approval Checklist

Before proceeding with installation:

- [ ] Environment verified (GPU, RAM, Ollama installed)
- [ ] Models selected and approved by user
- [ ] Package requirements acknowledged
- [ ] Understand jurisdiction handling for UK law
- [ ] Approve downloading models (will use internet to fetch)

**To begin**: Reply "approve" or confirm any model/package adjustments.
