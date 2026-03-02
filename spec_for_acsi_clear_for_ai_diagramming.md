# Rewritten Requirements Specification — ACSI (clear, for people & AI)

> Source: original exercise sheet and guidance (see original file). For reference: fileciteturn0file0

## Purpose
This document is a cleaned, unambiguous, and machine-friendly version of the uploaded exercise sheet. Its goal is to make the **requirements**, **classification**, and **expected diagrams** clear for any reader — and specifically for an AI model that will generate diagrams from those requirements.

## High-level overview
- This is a Requirements Specification guidance document based on the structure recommended by IEEE/ANSI 830-1998.
- It explains the process of: collecting requirements, classifying them, writing a requirements specification document, ensuring traceability, and validating requirements.
- This version rephrases and organizes the content into a consistent template and provides explicit, actionable instructions for diagram generation.

---

## 1. Audience
- Product owners, business analysts, software engineers
- QA / test engineers
- AI models and automation tools that will generate diagrams (UML, ERD, sequence diagrams, etc.) from requirements

## 2. Definitions and conventions
- **REQ-ID**: canonical requirement identifier, format `REQ-XXX` (e.g., `REQ-001`)
- **Priority**: `High`, `Medium`, `Low`
- **Type**: `User`, `System`, `Functional`, `NonFunctional`, `Domain`
- **TraceID**: same as REQ-ID used in traceability matrix
- **Diagrams**: use standard UML or ER notations. Where possible include PlantUML source.

---

## 3. Requirements classification (short)
1. **User requirements (UR)** — high-level capabilities the user expects. Example: "The product shall allow a user to log in."  Type tag: `User`.
2. **System requirements (SR)** — detailed services the system must provide, expressed in technical/implementation terms. Type tag: `System`.
3. **Functional requirements (FR)** — specific functions the system must perform. Type tag: `Functional`.
4. **Non-functional requirements (NFR)** — quality attributes: performance, reliability, security, scalability, maintainability.
5. **Domain requirements (DR)** — constraints imposed by the problem domain (legal, regulatory, business rules).

---

## 4. Recommended structure of the Requirements Specification document
1. **Introduction**
   - Purpose of the document
   - Scope of the product
   - Definitions, acronyms, abbreviations
   - References
2. **General description**
   - Product perspective (context)
   - User characteristics
   - Assumptions and dependencies
3. **Specific requirements**
   - Organized by feature or functional area
   - Each requirement uses the template below
4. **Appendices**
   - Glossary
   - Traceability matrix
   - Templates and example diagrams

---

## 5. Requirement template (must be used for every requirement)
- **REQ-ID**: `REQ-XXX`
- **Title**: one-line summary
- **Type**: `User` / `System` / `Functional` / `NonFunctional` / `Domain`
- **Priority**: `High` / `Medium` / `Low`
- **Source**: who requested it (stakeholder)
- **Description**: detailed, testable sentence(s). Use active voice: e.g., "The system shall..."
- **Rationale**: short reason why it exists
- **Acceptance criteria / Tests**: clear pass/fail conditions (linked to test case IDs)
- **Related diagrams**: list of diagrams and diagram IDs where this requirement appears (e.g., UC-01, SEQ-02)
- **Traceability**: parent/child requirement IDs (if applicable)
- **Notes / Constraints**: design constraints, performance targets, legal constraints

---

## 6. Traceability matrix
Create a CSV/TSV named `traceability.csv` with columns:
- `REQ-ID`, `Title`, `Type`, `Priority`, `DiagramIDs`, `TestCaseIDs`, `Status`

Purpose: to keep mapping between requirements, diagrams, and tests. Every diagram element (actor, use case, class, sequence step) must have an annotation with `REQ-ID`(s) it supports.

---

## 7. Diagrams to produce (detailed instructions for AI)
For each diagram, the AI must produce: (1) the diagram graphic (SVG/PNG), (2) the diagram source (PlantUML, Mermaid, or JSON AST), and (3) a short metadata JSON linking elements to REQ-IDs.

### 7.1 Use Case Diagram(s)
- Purpose: illustrate user interactions (User Requirements → Use Cases).
- Input: all `User` and top-level `Functional` REQs.
- Output files: `uc_overview.puml`, `uc_overview.png`, `uc_overview.meta.json`.
- Meta: list of actors and use cases. Each use case node must include `supportedREQs: [REQ-xxx,...]`.

### 7.2 Sequence Diagrams
- Purpose: show message flow for key scenarios (happy path + 1–2 error paths).
- Input: selected FRs with acceptance criteria describing flows.
- Output files: `seq_{scenario}.puml`, `.png`, `.meta.json`.
- Meta: map each message/step to a `REQ-ID` when that message implements a requirement.

### 7.3 Class / Domain Model (ERD)
- Purpose: data entities, attributes, relationships derived from system & domain requirements.
- Input: domain requirements and functional requirements that mention data.
- Output: `class_model.puml`, `.png`, `.meta.json`.
- Meta: annotate entity attributes with `REQ-ID` sources (especially domain constraints).

### 7.4 Activity / State Diagrams
- Purpose: complex workflows or object lifecycle.
- Use when a requirement describes states, transitions, or lengthy workflows.

### 7.5 UI Mockups / Wireframes (optional)
- Purpose: if requirements include UI behavior, generate rough wireframes and map UI elements to REQ-IDs.

---

## 8. Machine-friendly outputs and naming conventions (required)
- Requirements file: `requirements.json` (array of requirement objects using the template in Section 5)
- Traceability: `traceability.csv`
- Diagrams: `diagrams/` folder containing `*.puml`, `*.png`, `*.svg`, `*.meta.json`
- Filenames should use lowercase, underscores, and clear prefixes (uc_, seq_, class_, ui_)

Example `requirements.json` entry:
```json
{
  "id": "REQ-001",
  "title": "User login",
  "type": "Functional",
  "priority": "High",
  "source": "ProductOwner",
  "description": "The system shall allow a registered user to log in using an email and password.",
  "acceptance_criteria": ["Successful login with correct credentials","Error message for incorrect password"],
  "diagrams": ["uc_overview","seq_login"],
  "status": "Draft"
}
```

---

## 9. Validation & Verification checklist (for each requirement)
- **Valid?**: Does the product provide the requested functionality?
- **Consistent?**: Any conflicts among requirements?
- **Complete?**: Are inputs, outputs, and behaviors fully specified?
- **Verifiable?**: Can we write at least one test to validate it?
- **Traceable?**: Is the requirement linked to diagrams and tests?

If all checks pass, mark requirement `Verified` in the CSV and the JSON.

---

## 10. Appendix A — Minimum deliverables for the diagramming task
1. `requirements.json` (complete)
2. `traceability.csv`
3. `diagrams/uc_overview.puml`, `uc_overview.png`, `uc_overview.meta.json`
4. `diagrams/seq_login.puml`, `seq_login.png`, `seq_login.meta.json`
5. `diagrams/class_model.puml`, `class_model.png`, `class_model.meta.json`
6. `validation_report.md` (summary of verification results)

---

## 11. Appendix B — Guidance for the AI model (practical rules)
1. Always prefer explicit REQ-ID annotations in diagram labels.
2. When multiple REQs map to the same diagram element, list them in order of priority.
3. For ambiguous natural-language requirements, create a short `assumption` block in the meta JSON explaining how you interpreted the requirement.
4. Provide PlantUML source to make diagrams editable.
5. For each generated diagram, include a one-paragraph explanation of what the diagram shows and which REQs it satisfies.

---

## 12. Quick workflow (step-by-step)
1. Convert original scanned PDF into `requirements.json` by extracting each requirement and assigning a `REQ-ID`.
2. Clean ambiguous items into `assumptions` entries.
3. Draft the traceability matrix linking REQs to diagrams and tests.
4. Generate Use Case diagram from `User` and top-level `Functional` REQs.
5. Generate Sequence diagrams for important flows referenced in acceptance criteria.
6. Generate Class/ER model from domain data elements.
7. Produce `validation_report.md` with acceptance test mapping and verification results.

---

## 13. Final notes
- This document is intentionally prescriptive to make it easy for both humans and automation to act on requirements.
- If you want, I can now: (a) convert the scanned pages into `requirements.json` automatically using OCR and best-effort parsing; or (b) start generating PlantUML use-case and sequence diagrams from a set of requirements you confirm.

*End of rewritten specification.*

