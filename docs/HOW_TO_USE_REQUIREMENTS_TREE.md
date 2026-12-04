# Working Group Guide: Authoring & Using the Requirements Tree

Welcome to the **NMFTA Vehicle Cybersecurity Requirements (VCR)** specification repository! This repository uses [StrictDoc](https://github.com/strictdoc-project/strictdoc) to manage structured cybersecurity requirements for heavy-duty commercial vehicle Electronic Control Units (ECUs) and subsystems.

This guide provides technical contributors and working group members with the information needed to navigate the repository, understand how vehicle classes are structured, author and edit requirements, and test changes locally before submitting Pull Requests (PRs).

---

## 1. Architecture & ECU Classification

Commercial truck architectures partition ECUs into distinct device classes based on network connectivity, gateway capabilities, and risk profile:

| Class | Name | Scope & Examples |
| :--- | :--- | :--- |
| **Class 0** | **Telematics** | WAN-connected devices, ELDs, Fleet Management Information Systems (FMIS), cloud, connectivity, and vehicle bus interfaces. |
| **Class 1** | **Multi-Segment with Wireless** | Units with at least one wireless link (Bluetooth, Wi-Fi, TPMS RF) and vehicle buses (e.g., ABS, Tire Pressure Monitoring, Navigation/Infotainment). |
| **Class 2** | **Vehicle Gateway** | Dedicated network routing and isolation controllers (Central Gateway / CGW, Telematics Interface Gateway). |
| **Class 3** | **Multi-Segment with Untrusted Wired** | Multi-segment controllers connected to untrusted physical lines (OBD/RP1226 ports, trailer bridges) such as MCM, CPC, TCM, SAM CAB. |
| **Class 4** | **Multi-Segment** | Multi-segment controllers where all connected buses are internal and trusted (e.g., Steering Controller FAS, Chassis Controller #2). |
| **Class 5** | **Single-Segment High Risk** | Single-segment controllers identified as high operational risk (e.g., DPF/ACM emission controller, PTO switches, retarders). |
| **Class 6** | **Single-Segment Medium Risk** | Single-segment controllers identified as medium fleet risk (e.g., Suspension ECS/ECAS, Automated Driving FLR/FLC, Key-Lock body controller). |
| **Class 7** | **Single-Segment Low Risk** | Single-segment controllers identified as low fleet risk (e.g., Door Controllers, HVAC, Cab Display, DEF sensors). |

---

## 2. Directory Layout & Modular Architecture

The repository employs a DRY (Don't Repeat Yourself) modular architecture:
- **Canonical requirements** are defined under `requirements/all_common/` by capability domain (baseline ECU controls, gateway controls).
- **Terminal category requirements** are maintained in dedicated category directories:
  - `requirements/cloud/` (`cloud.sdoc`): Cloud services, server APIs, and backend infrastructure.
  - `requirements/mobile/` (`mobile_app.sdoc`): Mobile applications, handheld devices, and PC-based diagnostic software.
- **Class specifications** under `requirements/class_N/` are lightweight compositions that refine and scope the common and category requirements for that specific ECU class using StrictDoc relations (`RELATIONS: - TYPE: Parent ... ROLE: Refines`).
- **Overarching front matter** (preface, disclaimer of liability, glossary) is maintained once in `docs/overview.sdoc`.

```text
nmfta-vehicle_cybersecurity_requirements/
├── buildme.ps1                      # Windows PowerShell build script (clean export & asset copy)
├── strictdoc_config.py              # Root StrictDoc configuration
├── .github/workflows/publish.yml    # CI workflow for pull requests and main builds
├── scripts/
│   ├── export_questionnaires.py     # Exports supplier Excel questionnaires
│   └── validate_cascaded_requirements.py # Validates requirement fidelity against baseline
├── requirements/
│   ├── shared/
│   │   └── grammar.sgra             # Standardized StrictDoc grammar definition
│   ├── all_common/                  # Canonical, modular requirement domains
│   │   ├── baseline_ecu.sdoc        # Baseline ECU security requirements (AA, AC, CR, etc.)
│   │   └── vehicle_gateway_controls.sdoc # Architectural and central gateway filtering
│   ├── cloud/                       # Terminal category: Cloud services and APIs
│   │   └── cloud.sdoc               # Cloud and server infrastructure requirements
│   ├── mobile/                      # Terminal category: Mobile applications and PC software
│   │   └── mobile_app.sdoc          # Mobile application security requirements
│   ├── class_0_telematics/
│   │   └── class_0_telematics.sdoc  # Composes Baseline + Wireless Connectivity
│   ├── class_1_wireless_multiseg/
│   │   └── class_1_wireless_multiseg.sdoc # Composes Baseline
│   ├── class_2_gateway/
│   │   └── class_2_gateway.sdoc     # Composes Baseline + Gateway Controls
│   ├── class_3_multiseg_untrusted/
│   │   └── class_3_multiseg_untrusted.sdoc # Composes Baseline
│   ├── class_4_multiseg/
│   │   └── class_4_multiseg.sdoc    # Composes Baseline ECU controls
│   ├── class_5_single_seg_high_risk/
│   │   └── class_5_single_seg_high_risk.sdoc # Composes Baseline ECU controls
│   ├── class_6_single_seg_med_risk/
│   │   └── class_6_single_seg_med_risk.sdoc # Composes Baseline ECU controls
│   └── class_7_single_seg_low_risk/
│       └── class_7_single_seg_low_risk.sdoc # Composes Baseline ECU controls
├── docs/
│   ├── overview.sdoc                # Overarching preface, disclaimer, and glossary
│   └── HOW_TO_USE_REQUIREMENTS_TREE.md # This guide
└── media/                           # Diagrams and image assets
```

---

## 3. StrictDoc Syntax Cheat Sheet

Each `.sdoc` file adheres to StrictDoc v0.30+ grammar.

### Grammar Import

All document files import the standardized shared grammar at the top of the file:

```sdoc
[DOCUMENT]
TITLE: Class X ... Security Requirements

[GRAMMAR]
IMPORT_FROM_FILE: @vcr_grammar
```

### Free Text / Preamble

Introductory text, rationale, or context sections use `[TEXT]` blocks:

```sdoc
[TEXT]
STATEMENT: >>>
Context and informative descriptions go here using reStructuredText or plain text syntax.
<<<
```

### Sections

Sections must use double brackets (`[[SECTION]]` ... `[[/SECTION]]`):

```sdoc
[[SECTION]]
TITLE: Network Security Controls

[TEXT]
STATEMENT: >>>
This section details ingress and egress network controls.
<<<

...
[[/SECTION]]
```

### Requirement Elements

Requirements are defined with the `[REQUIREMENT]` block:

```sdoc
[REQUIREMENT]
UID: C2-AGW-S-001
TITLE: Conditionally Prevents OTA
CATEGORY: Access Control
CRITICALITY: High
STATEMENT: >>>
The device SHALL prevent Over The Air updates (OTA) (including parameter flash)
from UND to TND, unless explicitly authorized and authenticated.
<<<
COMMENT: >>>
Vendor devices must verify cryptographic signatures prior to staging firmware.
<<<
PUB_REFS: >>>
SAE J3061: Appendix F - VEHICLE LEVEL CONSIDERATIONS, Security Mechanisms, b.
<<<
VERIFICATION: >>>
Bench test attempting unauthorized OTA broadcast on UND and verifying rejection.
<<<
```

### Requirement Relations & Class Scoping (Approach A)

In the modular architecture, class documents (`requirements/class_N/`) refine canonical requirements from `requirements/all_common/`. A class node links to its canonical parent via `RELATIONS`:

```sdoc
[REQUIREMENT]
UID: C0-AA-010
TITLE: Apply Baseline Application Authentication to Class 0
STATEMENT: >>>
Class 0 telematics ECUs SHALL implement application authentication per Baseline ECU controls.
<<<
RELATIONS:
- TYPE: Parent
  VALUE: AA-010
  ROLE: Refines
```

When authoring refined requirements or class-specific specializations:
1. **Canonical & Category Requirements (`requirements/all_common/`, `requirements/cloud/`, `requirements/mobile/`)**: Contain the authoritative definition, default criticality, publication references, and verification guidance.
2. **Class Refinements (`requirements/class_N/`)**: Scope or specialize the requirement for that vehicle class, inheriting or tailoring parent statements. The questionnaire exporter automatically walks parent relations to resolve full statements, verification criteria, and criticalities into the exported supplier spreadsheets.
3. **Multi-level Refinement**: A specifically-allocated requirement (e.g. `CLOUD-AA-010`) may itself refine a baseline requirement (`AA-010`). The tooling resolves ancestors at any depth.


---

## 4. Local Build & Verification Workflow

Before submitting a Pull Request, verify your changes locally:

### Step 1: Install Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install strictdoc xlsxwriter
```

### Step 2: Regenerate the Allocation Matrix

```bash
python scripts/generate_allocation_matrix.py .
```

The generator reads the StrictDoc traceability graph and writes
`docs/requirement_allocation_matrix.sdoc`. Because that document is listed in
`strictdoc_config.py`, it appears under **docs/** in the interactive project
landing tree and is exported with the rest of the requirements.

Use `python scripts/generate_allocation_matrix.py . --check` to verify that
the committed matrix matches the current allocation graph. This check runs in
the publishing workflow before the HTML export.

### Step 3: Build Documentation (HTML & ReqIF)

On Linux/macOS:
```bash
strictdoc export . --formats=html,reqif-sdoc --output-dir docs/
```

On Windows (PowerShell):
```powershell
strictdoc export . --formats="html,reqif-sdoc" --output-dir docs/
```

- HTML documentation will be generated in `docs/html/index.html`.
- ReqIF interchange format will be generated in `docs/reqif/output.reqif`.

### Step 4: Generate Supplier Questionnaires

```bash
python scripts/export_questionnaires.py . --output-dir docs/html/
```

- Excel workbook `docs/html/vcr_questionnaires.xlsx` will contain separate worksheets sorted by criticality:
  - **Class 0 (Telematics)**: Generates a dedicated worksheet for telematics connectivity (`Class 0 - Connectivity`).
  - **Classes 1 through 7**: Generates dedicated worksheets for each physical controller class.
  - **Terminal Categories**:
    - `CLOUD - Cloud/Back-end` (cloud hosting, server APIs, and fleet management portals)
    - `MOBILE - PC Software` (driver interfaces, cab displays, and PC-based OEM diagnostic software)

### Step 5: Validate Cascaded Requirements & Text Fidelity

To verify that the cascaded requirement statements, criticalities, and verification criteria match reference baselines, run the validator script:

```bash
# Hermetic mode (uses committed tests/reference_baselines.json - run automatically in CI):
python scripts/validate_cascaded_requirements.py

# Live multi-repo mode (validates directly against live clones):
python scripts/validate_cascaded_requirements.py \
    --vcr-dir . \
    --tsrm-dir /path/to/nmfta-telematics_security_requirements \
    --vcr-exp-dir /path/to/vcr-experiment
```

This verification step is integrated into GitHub Actions CI (`.github/workflows/publish.yml`) to ensure zero unintended text drift across telematics components and vehicle gateway controls on Pull Requests.

### Reviewing pull request HTML

Successful pull request builds publish their `html-pages` content directly to:

```text
https://nmfta-repo.github.io/nmfta-vehicle_cybersecurity_requirements/previews/pr-<number>/
```

The build updates an existing bot comment, when present, with that live GitHub
Pages link and the exact source commit SHA. Same-repository pull requests
deploy during the build. The trusted `workflow_run` follow-up deploys artifacts
from other pull request contexts so the workflow never executes untrusted
deployment code. The preview is removed when a same-repository pull request
closes.

The `html-pages` artifact remains available as a fallback. Main-branch
publication replaces only the production site files and preserves all active
`previews/` directories.



---

## 5. Working Group Contribution Guidelines

1. **UID Discipline**:
   - Every requirement must have a globally unique `UID`.
   - Prefix class-specific requirements with the class identifier (e.g., `C0-*`, `C1-*`, `C2-*`).
2. **Review Status & Lifecycle Tags**:
   - Requirements that represent new class-level scoping or draft allocations are marked:
     ```sdoc
     STATUS: Draft
     TAGS: NEEDS_WORKING_GROUP_REVIEW
     ```
   - Requirements preserved directly from authoritative reference repositories (all 230 TSRM Telematics controls and 34 Gateway controls from `vcr-experiment`) are accepted as canonical baselines and do not carry draft review tags.
   - When a working group subgroup reviews and approves a class requirement, remove the `STATUS: Draft` / `TAGS: NEEDS_WORKING_GROUP_REVIEW` annotations (or transition `STATUS` to `Approved`).
3. **Normative Language**:
   - Use standard RFC 2119 keywords (`SHALL`, `SHALL NOT`, `SHOULD`, `MAY`) in the `STATEMENT` field.
4. **Actionable Verification**:
   - Include a concrete, testable procedure in the `VERIFICATION` field so that fleets and test labs can evaluate conformity.
5. **Pull Request Validation**:
   - All PRs trigger the automated GitHub Actions CI workflow (`.github/workflows/publish.yml`), which validates that StrictDoc parsing, HTML generation, ReqIF export, questionnaire creation, and cascaded requirements text fidelity succeed with zero errors.
