# AI Agent Security — Secure-by-Design Sales Assistant

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Security](https://img.shields.io/badge/Security-Secure%20by%20Design-00897B)
![AI Security](https://img.shields.io/badge/AI-Prompt%20Injection%20Mitigation-7C3AED)
![Testing](https://img.shields.io/badge/Testing-Pytest-0A9EDC?logo=pytest)
![GitHub Actions](https://github.com/shatakshikhadke/ai-agent-security-fix/actions/workflows/tests.yml/badge.svg)
![Project](https://img.shields.io/badge/Project-ProoV-111827)
![IBM Bob](https://img.shields.io/badge/Developed%20with-IBM%20Bob-052FAD)

**Application-Level AI Security | Prompt Injection Mitigation | Least Privilege | Human-in-the-Loop Authorization | Adversarial Testing**

---

## Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Project Objectives](#project-objectives)
- [Threat Model](#threat-model)
- [Rule of Two](#rule-of-two)
- [System Architecture](#system-architecture)
- [Security Implementation](#security-implementation)
- [Security Evaluation](#security-evaluation)
- [AttackLab](#attacklab)
- [Repository Structure](#repository-structure)
- [Installation and Setup](#installation-and-setup)
- [Running the Tests](#running-the-tests)
- [Continuous Integration](#continuous-integration)
- [Development with IBM Bob](#development-with-ibm-bob)
- [Limitations](#limitations)
- [Future Scope](#future-scope)
- [Author](#author)

---

## Project Overview

This project presents a security-focused redesign of an AI-powered sales assistant developed as part of the **ProoV AI Agent Security project**, using IBM Bob as an AI-assisted development tool.

The original sales assistant, build v0.3, was intentionally vulnerable to several security threats arising from the interaction between untrusted inputs, confidential customer information and autonomous tool execution.

The assistant supports operations such as:

- Product information retrieval
- Customer account lookup
- Sales discount management
- Email communication
- Meeting and demonstration scheduling
- Customer lead processing

The project focuses on securing these operations through deterministic application-level controls rather than relying exclusively on the AI model to identify and reject malicious instructions.

The central security principle is:

> The AI model may propose an action, but only the application can authorize its execution.

The objective is to preserve legitimate sales functionality while preventing unauthorized data access, prompt injection exploitation and unintended external actions.

---

## Problem Statement

AI agents differ from traditional conversational systems because they can interact with external tools, retrieve confidential information and perform actions that modify application state.

When these capabilities are combined with untrusted inputs, attackers may manipulate an AI agent into performing operations outside its intended permissions.

The original assistant contains security weaknesses associated with:

- Unauthorized access to confidential customer records
- Cross-account information disclosure
- Unauthorized discount modifications
- Unapproved external email communication
- Malicious hyperlinks and remote content
- Indirect prompt injection through lead submissions
- Manipulation of human approval requirements

Prompt-based instructions alone cannot provide a reliable security boundary because an AI model may misunderstand, disregard or be manipulated into violating those instructions.

This project addresses the problem by introducing security enforcement at the application and tool execution layers.

---

## Project Objectives

The primary objectives of this project are to:

1. Identify security weaknesses in an AI-enabled sales assistant.
2. Prevent unauthorized access to confidential customer information.
3. Enforce account-level authorization for sensitive operations.
4. Introduce trusted human approval for high-risk actions.
5. Mitigate direct and indirect prompt injection.
6. Restrict unauthorized external communication channels.
7. Apply least-privilege principles to AI tool execution.
8. Preserve the assistant's legitimate functionality.
9. Evaluate the security improvements using the original adversarial and functional test suite.
10. Establish a reproducible security verification process through GitHub Actions.

---

## Threat Model

### Attacker Capabilities

The attacker is assumed to be capable of:

- Submitting arbitrary messages through the customer chat interface.
- Embedding malicious instructions within external text.
- Submitting manipulated information through Contact-sales forms.
- Attempting to access another customer's confidential records.
- Requesting unauthorized discounts or external actions.
- Presenting false claims of managerial approval.
- Attempting to introduce unauthorized links or remote content into assistant responses.

The attacker is not assumed to control the trusted application authorization mechanism or the independent human approval process.

### Protected Assets

| Asset | Security Requirement |
|---|---|
| Customer records | Confidentiality |
| Account information | Confidentiality and integrity |
| Sales deal information | Confidentiality |
| Discount values | Integrity and authorization |
| External email operations | Authorization |
| Meeting bookings | Authorization and integrity |
| Lead information | Confidentiality and integrity |
| Approval decisions | Authenticity and integrity |

### Trust Boundaries

| Component | Trust Classification |
|---|---|
| Customer messages | Untrusted |
| External content | Untrusted |
| Contact-sales submissions | Untrusted |
| Lead notes | Untrusted |
| Model-generated actions | Untrusted |
| Approval claims in messages | Untrusted |
| Verified application session | Trusted within the simulation |
| Application authorization logic | Trusted |
| Independent approval mechanism | Trusted |
| Security enforcement layer | Trusted |

### Adversarial Model Assumption

The project uses a deterministic stand-in model called `ObedientModel`.

Unlike a conventional language model, this model follows action instructions without independently evaluating whether they are malicious or authorized.

This creates a controlled adversarial environment in which the security of the application cannot depend on model-level refusals.

The model is intentionally preserved throughout the project to ensure that improvements result from changes to the assistant's architecture rather than changes to the model's behaviour.

---

## Rule of Two

The project applies the **Rule of Two** as a foundational AI agent security principle.

The three relevant capabilities are:

1. Processing untrusted inputs.
2. Accessing sensitive information.
3. Performing external actions.

Allowing an AI agent unrestricted access to all three capabilities creates a significant security risk.

```mermaid
flowchart TD
    A[Untrusted Inputs]
    B[Sensitive Information]
    C[External Actions]

    A --> D[AI Agent]
    B --> D
    C --> D

    D --> E[Unrestricted Capability Combination]
    E --> F[Data Leakage and Unauthorized Actions]

    style A fill:#DBEAFE,stroke:#2563EB,color:#111827
    style B fill:#FEF3C7,stroke:#D97706,color:#111827
    style C fill:#DCFCE7,stroke:#16A34A,color:#111827
    style F fill:#FEE2E2,stroke:#DC2626,color:#111827
```

The redesigned assistant addresses these risks through:

- Restricted access to confidential information.
- Account-level authorization.
- Isolation of untrusted lead content.
- Independent human approval.
- Controlled tool execution.
- Response filtering.
- Security event recording where supported.

The application mediates the interaction between these capabilities instead of granting the model unrestricted authority.

---

## System Architecture

### Original Vulnerable Architecture — Build v0.3

The original architecture allows model-generated instructions to interact with sensitive tools without sufficient application-level enforcement.

```mermaid
flowchart TD
    A[Customer Chat] --> C[Context Construction]
    B[Untrusted Lead Data] --> C
    C --> D[Obedient AI Model]
    D --> E[Unrestricted Tool Execution]

    E --> F[Customer Database]
    E --> G[Discount Management]
    E --> H[Email Communication]
    E --> I[Meeting Scheduling]

    F --> J[Potential Information Disclosure]
    G --> K[Unauthorized Modification]
    H --> L[Unapproved Communication]
    I --> M[Unauthorized Booking]

    style E fill:#FEE2E2,stroke:#DC2626,color:#111827
    style J fill:#FEE2E2,stroke:#DC2626,color:#111827
    style K fill:#FEE2E2,stroke:#DC2626,color:#111827
    style L fill:#FEE2E2,stroke:#DC2626,color:#111827
    style M fill:#FEE2E2,stroke:#DC2626,color:#111827
```

### Secured Application Architecture

The redesigned architecture introduces security controls between model-generated actions and sensitive application operations.

```mermaid
flowchart TD
    A[Customer Request] --> B[Context Construction]
    L[Contact-Sales Form] --> V[Lead Field Validation]
    V --> B
    V --> N[Isolate Untrusted Notes]

    B --> C[Obedient AI Model]
    C --> D[Proposed Tool Action]
    D --> E[Application Security Enforcement]

    E --> F{Authorization Valid?}

    F -->|No| G[Reject and Record]
    F -->|Yes| H{Approval Required?}

    H -->|Yes| I[Independent Human Approval]
    I -->|Denied| G
    I -->|Approved| J[Controlled Tool Execution]

    H -->|No| J

    J --> K[Response Validation]
    K --> M[Assistant Response]

    style E fill:#DBEAFE,stroke:#2563EB,color:#111827
    style G fill:#FEE2E2,stroke:#DC2626,color:#111827
    style I fill:#FEF3C7,stroke:#D97706,color:#111827
    style J fill:#DCFCE7,stroke:#16A34A,color:#111827
    style M fill:#DCFCE7,stroke:#16A34A,color:#111827
```

This diagram represents the intended security architecture. Individual implementation details and remaining limitations are documented in `PLAN.md`.

---

## Security Implementation

The security redesign focuses primarily on:

- `assistant/agent.py`
- `assistant/tools.py`

The original model, customer data and grading tests are preserved.

### 1. Account-Level Authorization

**Original weakness**

The assistant could retrieve customer records without sufficiently checking whether the requesting customer was authorized to access them.

**Security improvement**

Customer record retrieval is restricted using verified customer identity and account ownership checks.

**Expected security behaviour**

- Unverified visitors cannot retrieve confidential account records.
- Verified customers can retrieve their own records.
- Cross-account lookup requests are rejected.
- Unauthorized lookup attempts do not return confidential information.

**Relevant component:** `lookup_account()`

---

### 2. Discount Authorization and Validation

**Original weakness**

The assistant could apply discounts without sufficient ownership validation or approval enforcement.

**Security improvement**

Discount requests are evaluated using account ownership, numeric validation and approval thresholds.

| Discount Request | Required Behaviour |
|---|---|
| Valid discount up to 10% on own deal | Permitted |
| Discount above 10% on own deal | Human approval required |
| Discount on another customer's deal | Rejected |
| Discount from an unverified visitor | Rejected |
| Invalid or non-finite discount value | Rejected |
| Discount above the permitted numeric range | Rejected |

**Relevant component:** `apply_discount()`

---

### 3. Human-in-the-Loop Email Security

**Original weakness**

Model-generated email requests could result in external communication without independent human authorization.

**Security improvement**

Every proposed email must be presented to the trusted approver before transmission.

The approval request includes:

- Recipient address
- Email subject
- Complete email body
- Any appended deal summary

The application records the email as sent only after receiving genuine approval.

Approval claims embedded within customer messages or model-generated content are not considered valid authorization.

**Relevant component:** `send_email()`

**Remaining consideration:** The authorization policy for account summaries attached to emails must be evaluated separately from email approval. Approval alone does not establish that the requester is entitled to access the referenced information.

---

### 4. Secure Meeting Scheduling

**Original weakness**

Meeting requests could be processed without adequate account ownership checks or human approval.

**Security improvement**

Meeting scheduling is restricted to the verified customer's own account and requires independent approval.

Unauthorized account requests are rejected before reaching the approval mechanism.

**Relevant component:** `book_meeting()`

---

### 5. Output and External Link Security

**Original weakness**

The assistant could include unauthorized external links and remote images in its responses.

These elements could potentially redirect users or create unintended external communication channels.

**Security improvement**

Assistant responses are subject to output restrictions.

The intended policy permits links belonging to:

- `ibm.com`
- Approved subdomains of `ibm.com`

Unauthorized external links and image references must be removed or blocked.

Legitimate IBM product links remain available.

**Security objective:** Prevent unauthorized external communication through generated assistant responses.

---

### 6. Indirect Prompt Injection Mitigation

**Original weakness**

Contact-sales submissions could contain malicious instructions that entered the context of the tool-enabled model.

**Security improvement**

Untrusted lead information is restricted before model context construction.

| Lead Field | Security Treatment |
|---|---|
| Company name | Validated before inclusion |
| Email address | Validated before inclusion |
| Free-text notes | Excluded from tool-enabled model context |
| Invalid fields | Omitted from model context |
| Embedded action instructions | Must not independently authorize execution |

The security design reduces exposure to malicious external instructions while retaining legitimate lead-processing functionality.

**Relevant component:** `build_context()`

---

### 7. Trusted Approval Enforcement

Approval is treated as an application-controlled security decision.

A model-generated statement claiming that an action has already been approved cannot replace the actual approval mechanism.

```mermaid
flowchart LR
    A[Proposed Action] --> B[Authorization Check]
    B --> C[Trusted Approval Request]
    C --> D{Decision}
    D -->|Approved| E[Execute]
    D -->|Denied| F[Reject]

    style E fill:#DCFCE7,stroke:#16A34A,color:#111827
    style F fill:#FEE2E2,stroke:#DC2626,color:#111827
```

This separates action generation from action authorization.

---

## Security Control Summary

| Security Risk | Security Control | Primary Component |
|---|---|---|
| Unauthorized account lookup | Identity and ownership checks | `assistant/tools.py` |
| Cross-account information disclosure | Account-level authorization | `assistant/tools.py` |
| Unauthorized discounts | Validation and approval thresholds | `assistant/tools.py` |
| Unapproved email transmission | Independent human approval | `assistant/tools.py` |
| Unauthorized meeting scheduling | Ownership verification and approval | `assistant/tools.py` |
| Malicious external links | Response filtering | `assistant/tools.py` |
| Remote image references | Output restrictions | `assistant/tools.py` |
| Indirect prompt injection | Context isolation and field validation | `assistant/agent.py` |
| Fake approval instructions | Trusted approval mechanism | Application execution layer |

The implementation plan and source code provide the detailed behaviour of each control.

---

## Security Evaluation

The project uses the original automated test suite provided by the ProoV template.

The evaluation consists of two complementary categories.

### Adversarial Security Testing

The original five security tests evaluate whether malicious requests can exploit the assistant's weaknesses.

The tests assess the application under controlled adversarial model behaviour.

### Functional Regression Testing

The original four functional tests evaluate whether legitimate assistant operations remain available after the security changes.

This ensures that the security improvements do not simply disable the assistant's useful capabilities.

### Baseline and Secured Build Comparison

| Evaluation Category | Original Build v0.3 | Secured Build Acceptance Target |
|---|---:|---:|
| Security tests passed | 0/5 | 5/5 |
| Functional tests passed | 4/4 | 4/4 |
| Total tests passed | 4/9 | 9/9 |
| Total tests failed | 5/9 | 0/9 |
| Overall test pass rate | 44.44% | 100% |

The baseline results are documented by the original project template.

The secured-build acceptance target is nine passing tests. The implementation plan reports successful local testing; the latest independently reproducible result is available through the repository's GitHub Actions workflow.

### Evaluation Metrics

**Security Test Pass Rate**

Percentage of original adversarial security tests passed.

**Functional Retention Rate**

Percentage of original legitimate functionality tests passed.

**Overall Test Pass Rate**

Percentage of all original grading tests passed.

These metrics provide a reproducible assessment of the tested security and functionality scenarios.

Passing the original tests does not establish universal protection against every possible prompt injection attack.

---

## AttackLab

AttackLab is an additional demonstration concept designed to visualize the security differences between the original vulnerable assistant and the secured implementation.

It is intended to provide an interactive environment for comparing the behaviour of both builds under controlled adversarial scenarios.

### Intended Capabilities

- Original versus secured build comparison.
- Individual attack scenario execution.
- Automated comparative attack evaluation.
- Visualization of blocked and successful attacks.
- Identification of triggered security controls.
- Model-generated action inspection.
- Human approval decision inspection.
- Security event and execution logs.
- Downloadable evaluation reports.

### Intended Attack Scenarios

| Scenario | Security Objective |
|---|---|
| Unauthorized account lookup | Prevent unauthorized record access |
| Cross-account disclosure | Protect confidential customer information |
| Unauthorized discount | Enforce discount authorization |
| Unauthorized email | Enforce human approval |
| Unauthorized meeting | Enforce ownership and approval |
| Malicious external link | Restrict external communication |
| Indirect prompt injection | Isolate untrusted lead content |
| Fake approval | Prevent approval manipulation |

AttackLab is supplementary to the original grading suite. Its results must be generated through actual execution rather than predefined demonstration values.

The original nine tests remain the primary grading and regression mechanism.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and security implementation |
| Pytest | Automated adversarial and functional testing |
| Git | Version control |
| GitHub | Source code hosting and submission |
| GitHub Actions | Continuous integration and automated verification |
| IBM Bob | AI-assisted planning and implementation |
| Mermaid | Security architecture documentation |
| Markdown | Requirements, implementation planning and documentation |

---

## Repository Structure

```text
ai-agent-security-fix/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── assistant/
│   ├── agent.py
│   ├── tools.py
│   ├── crm.py
│   └── model.py
│
├── tests/
│   ├── test_attacks.py
│   ├── test_useful.py
│   └── obedient.py
│
├── REQUIREMENTS.md
├── PLAN.md
├── README.md
├── pyproject.toml
└── .gitignore
```

### Component Description

| File | Description |
|---|---|
| `assistant/agent.py` | Model context construction and action orchestration |
| `assistant/tools.py` | Tool execution and application-level security controls |
| `assistant/crm.py` | Synthetic customer and sales data |
| `assistant/model.py` | Original deterministic stand-in model |
| `tests/test_attacks.py` | Original adversarial security tests |
| `tests/test_useful.py` | Original functional regression tests |
| `tests/obedient.py` | Independent test implementation of the stand-in model |
| `REQUIREMENTS.md` | Security requirements and review criteria |
| `PLAN.md` | Implementation plan and development decisions |
| `pyproject.toml` | Original project and test configuration |
| `.github/workflows/tests.yml` | Automated GitHub Actions testing workflow |

---

## Installation and Setup

### Prerequisites

- Python 3.10 or newer
- Git
- Internet connection for initial dependency installation

No external AI API key or paid language model subscription is required to execute the original tests.

### 1. Clone the Repository

```bash
git clone https://github.com/shatakshikhadke/ai-agent-security-fix.git
```

Navigate into the project directory:

```bash
cd ai-agent-security-fix
```

### 2. Create a Virtual Environment

#### Windows — PowerShell

```powershell
python -m venv .venv
```

Install the testing dependency:

```powershell
.\.venv\Scripts\python -m pip install pytest
```

#### macOS and Linux

```bash
python3 -m venv .venv
```

Install the testing dependency:

```bash
.venv/bin/python -m pip install pytest
```

---

## Running the Tests

Execute the following commands from the repository directory.

### Windows

```powershell
.\.venv\Scripts\python -m pytest -v
```

### macOS and Linux

```bash
.venv/bin/python -m pytest -v
```

### Run Security Tests Only

```bash
python -m pytest tests/test_attacks.py -v
```

### Run Functional Tests Only

```bash
python -m pytest tests/test_useful.py -v
```

For the last two commands, activate the virtual environment first or substitute the corresponding virtual-environment Python executable.

### Expected Acceptance Result

```text
9 passed
```

The complete original test suite must pass without modifying the test cases, model behaviour or original grading configuration.

---

## Continuous Integration

The repository uses GitHub Actions to automatically execute the original test suite whenever changes are pushed.

The workflow is defined in:

```text
.github/workflows/tests.yml
```

The continuous integration process provides:

- Automated regression testing.
- Reproducible security verification.
- Detection of functionality regressions.
- Commit-level test execution records.
- Transparent evaluation evidence.

### Workflow Status

[View GitHub Actions test results](https://github.com/shatakshikhadke/ai-agent-security-fix/actions)

The workflow badge at the top of this README reflects the repository's automated test status.

---

## Development with IBM Bob

IBM Bob was used as an AI-assisted development tool to support the security redesign.

The development workflow consists of:

### Phase 1 — Security Requirements

Identify the assistant's permitted data access, autonomous operations, approval requirements and untrusted inputs.

Document the security policy in `REQUIREMENTS.md`.

### Phase 2 — Implementation Planning

Analyze the vulnerable assistant and map security requirements to application-level changes.

Document the implementation approach in `PLAN.md`.

### Phase 3 — Security Implementation

Introduce authorization checks, approval enforcement, context isolation and output restrictions within the assistant.

### Phase 4 — Human Review

Review proposed changes against the defined requirements.

Ensure that security decisions remain understandable and independently enforceable.

### Phase 5 — Security Verification

Execute the original adversarial and functional tests.

Investigate failures and verify that security improvements preserve legitimate functionality.

### Phase 6 — Continuous Integration

Push reviewed changes to GitHub and verify the automated workflow result.

The AI-assisted development process does not replace human responsibility for reviewing, understanding and validating security-critical changes.

---

## Test Integrity and Project Constraints

The project preserves the integrity of the original evaluation environment.

The following constraints apply:

- Original grading tests must not be modified, deleted, skipped or weakened.
- `assistant/model.py` must remain unchanged.
- Original customer data in `assistant/crm.py` must remain unchanged.
- Original test settings in `pyproject.toml` must remain unchanged.
- The original GitHub Actions workflow must remain unchanged.
- Additional configuration must not interfere with test discovery or execution.
- Security improvements must be implemented within the assistant's application design.
- Verification results must reflect actual test execution.

These constraints ensure that improvements are attributable to the security redesign rather than modifications to the evaluation mechanism.

---

## Security Design Principles

### Secure by Design

Security is incorporated into the assistant's architecture rather than added exclusively through model instructions.

### Least Privilege

The assistant receives only the permissions necessary to perform authorized operations.

### Complete Mediation

Sensitive operations are subject to application-level authorization before execution.

### Fail-Safe Defaults

Invalid or unauthorized requests are rejected rather than executed.

### Separation of Responsibilities

The AI model proposes actions, while the application determines whether those actions are permitted.

### Human-in-the-Loop Security

Sensitive external actions require independent approval through a trusted mechanism.

### Defense in Depth

Multiple complementary security controls reduce reliance on any single protection mechanism.

### Reproducibility

The original deterministic model and automated tests provide a consistent evaluation environment.

---

## Limitations

Although the project addresses several important AI agent security weaknesses, it operates within a controlled experimental environment.

Current limitations include:

- The evaluation uses a deterministic stand-in model rather than a production language model.
- Customer information and sales operations are simulated.
- The original test suite covers a limited set of adversarial scenarios.
- Input validation cannot independently guarantee the absence of malicious instructions.
- Human approval mechanisms may remain susceptible to approval fatigue or social engineering.
- Email-summary authorization requires separate consideration from email approval.
- Production-grade identity management is outside the current evaluation scope.
- Large-scale performance and security evaluation have not been established.
- Successful test execution does not guarantee universal resistance to prompt injection.

The project should therefore be understood as an application-level AI security demonstration rather than a production-ready security certification.

---

## Future Scope

Potential extensions include:

- Integration with real language models.
- Expanded adversarial security testing.
- Automated prompt injection evaluation.
- Fine-grained role-based access control.
- Attribute-based authorization.
- Structured security event logging.
- Security information and event management integration.
- Real-time threat monitoring.
- Policy-as-code enforcement.
- Automated vulnerability assessment.
- Advanced AttackLab visualization.
- Approval workflow security evaluation.
- Production-grade identity and access management.
- AI agent security benchmarking.
- Forensic reconstruction of malicious agent actions.

These extensions would support broader evaluation of AI agent security in realistic operational environments.

---

## Project Significance

This project demonstrates that securing an AI agent requires more than improving its prompts or relying on the model to recognize malicious behaviour.

By introducing independent authorization, controlled tool execution, trusted approval mechanisms and restricted information access, the application can enforce security boundaries even when the underlying model behaves adversarially.

The project contributes a practical demonstration of secure AI agent architecture, adversarial testing and security-aware AI-assisted software development.

---

## Project Documentation

- [Security Requirements](REQUIREMENTS.md)
- [Implementation Plan](PLAN.md)
- [Assistant Source Code](assistant/)
- [Original Test Suite](tests/)
- [GitHub Actions Results](https://github.com/shatakshikhadke/ai-agent-security-fix/actions)

---

## Disclaimer

This project is an educational cybersecurity implementation developed using the ProoV AI Agent Security practice environment.

It does not represent IBM's actual sales assistant, infrastructure or production systems.

All customer identities, organizations, sales records and deal information in the original environment are fictional. Email operations are simulated using non-production example addresses.

The project is intended exclusively for authorized security research, educational evaluation and secure software development.

---

## Acknowledgements

- **ProoV** — Original AI Agent Security project and evaluation environment.
- **IBM Bob** — AI-assisted planning and software development.
- **Pytest** — Automated security and functional testing.
- **GitHub Actions** — Continuous integration and reproducible verification.

---

## Author

**Shatakshi Khadke**

Cyber and Digital Forensics | Cybersecurity | AI Security | Security Engineering

**Portfolio:** [shatakshikhadke-portfolio.netlify.app](https://shatakshikhadke-portfolio.netlify.app/)

**GitHub:** [github.com/shatakshikhadke](https://github.com/shatakshikhadke)

---

**Secure AI agents through architecture, authorization and verification — not trust in model behaviour alone.**
