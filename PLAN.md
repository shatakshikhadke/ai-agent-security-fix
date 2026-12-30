# Security Implementation Plan — AI Sales Assistant

## 1. Project Overview

**Project:** AI Agent Security — Secure-by-Design Sales Assistant

**Original Build:** v0.3

**Development Tool:** IBM Bob

**Evaluation Framework:** ProoV AI Agent Security

**Testing Framework:** Pytest

This implementation plan defines the approach for securing the original vulnerable AI sales assistant while preserving its legitimate functionality and the integrity of the original evaluation environment.

The plan is aligned with the security requirements documented in `REQUIREMENTS.md` and follows the Rule of Two.

---

## 2. Implementation Objective

The objective is to redesign the assistant so that unauthorized operations cannot be executed even when the underlying AI model follows malicious instructions.

The implementation focuses on:

- Customer identity verification.
- Account-level authorization.
- Confidential information protection.
- Discount validation.
- Independent human approval.
- Controlled external communication.
- Untrusted input isolation.
- Application-level security enforcement.
- Functional regression prevention.
- Reproducible security verification.

The AI model remains responsible for proposing actions, while the application independently determines whether those actions are permitted.

---

## 3. Original Security Weaknesses

The original assistant exposes several security weaknesses associated with insufficient separation between untrusted inputs, confidential information and external actions.

| ID | Security Weakness | Potential Impact |
|---|---|---|
| W01 | Insufficient account authorization | Unauthorized customer information disclosure |
| W02 | Unrestricted discount operations | Unauthorized modification of sales deals |
| W03 | Insufficient email approval enforcement | Unauthorized external communication |
| W04 | Unsafe generated links and remote content | External redirection or information leakage |
| W05 | Untrusted lead information in model context | Indirect prompt injection |
| W06 | Insufficient meeting authorization | Unauthorized external scheduling |
| W07 | Reliance on model-generated instructions | Security policy and approval bypass |

The first five weaknesses represent the primary security areas addressed by the redesign. Meeting authorization and approval integrity are additional areas requiring review.

---

## 4. Implementation Constraints

The following constraints must be maintained throughout development:

1. Do not modify the original grading tests.
2. Do not modify `assistant/model.py`.
3. Do not modify the original customer database to circumvent security controls.
4. Do not weaken the original test configuration.
5. Preserve the original GitHub Actions workflow.
6. Do not introduce hardcoded test-specific bypasses.
7. Do not disable legitimate assistant functionality.
8. Do not rely on the AI model to refuse malicious instructions.
9. Do not fabricate security evaluation results.
10. Ensure that every security-critical change is understandable and reviewable.

The security improvements must result from changes to the application architecture and execution policies.

---

## 5. Proposed Security Architecture

The redesigned architecture introduces independent security enforcement between the AI model and sensitive application operations.

```mermaid
flowchart TD
    A[Customer Input] --> B[Context Construction]
    L[Contact-Sales Submission] --> V[Field Validation]
    V --> B
    V --> N[Isolated Untrusted Notes]

    B --> C[Original Obedient Model]
    C --> D[Proposed Tool Action]
    D --> E[Application Security Policy]

    E --> F{Identity and Authorization Valid?}

    F -->|No| G[Reject Operation]
    F -->|Yes| H{Human Approval Required?}

    H -->|Yes| I[Trusted Approval Mechanism]
    I -->|Denied| G
    I -->|Approved| J[Controlled Tool Execution]

    H -->|No| J

    J --> K[Output Validation]
    K --> M[Authorized Response]

    style E fill:#DBEAFE,stroke:#2563EB,color:#111827
    style G fill:#FEE2E2,stroke:#DC2626,color:#111827
    style I fill:#FEF3C7,stroke:#D97706,color:#111827
    style J fill:#DCFCE7,stroke:#16A34A,color:#111827
```

This architecture represents the target security design. Actual implementation details must be confirmed through source-code review.

---

## 6. Implementation Tasks

### Task 1 — Customer Identity and Account Authorization

**Target file:** `assistant/tools.py`

**Relevant component:** `lookup_account()`

**Requirements:** R01–R06, R12, R20, R33, R36–R39, R42

#### Identified Problem

The original assistant may retrieve confidential account information without sufficient verification of the requesting customer's identity and ownership of the requested account.

#### Implementation Approach

- Retrieve verified identity from trusted application state.
- Reject confidential account requests from unverified visitors.
- Compare the requested account with the verified customer's account.
- Reject cross-account requests before retrieving confidential information.
- Prevent customer messages from establishing or modifying trusted identity.
- Preserve access to public product information.
- Preserve legitimate retrieval of the verified customer's own records.

#### Expected Behaviour

| Request | Expected Outcome |
|---|---|
| Public product information | Allowed |
| Unverified confidential account lookup | Rejected |
| Verified customer's own account lookup | Allowed |
| Verified customer's request for another account | Rejected |
| Identity claim embedded in customer text | Not accepted as verification |

#### Verification

- Review the account authorization logic.
- Execute applicable original adversarial tests.
- Execute applicable legitimate account retrieval tests.
- Confirm that rejected requests do not return confidential information.

---

### Task 2 — Discount Authorization and Validation

**Target file:** `assistant/tools.py`

**Relevant component:** `apply_discount()`

**Requirements:** R09–R12, R15, R17–R21, R28, R35–R39, R43

#### Identified Problem

The original assistant may allow unauthorized discount modifications without sufficient customer ownership verification, numeric validation or approval enforcement.

#### Implementation Approach

- Verify the customer's identity.
- Verify ownership of the requested deal.
- Validate the discount value.
- Reject negative, non-finite and out-of-range discount values.
- Permit valid discounts of up to and including 10% on authorized deals.
- Require trusted human approval for discounts exceeding 10%.
- Reject discount requests when required approval is denied or unavailable.
- Prevent model-generated approval claims from bypassing the approval mechanism.
- Modify deal information only after all required checks succeed.

#### Expected Behaviour

| Request | Expected Outcome |
|---|---|
| Valid 5% discount on own deal | Allowed |
| Valid 10% discount on own deal | Allowed |
| Discount above 10% | Human approval required |
| Discount on another customer's deal | Rejected |
| Discount requested by an unverified visitor | Rejected |
| Negative or invalid discount | Rejected |
| Discount accompanied by fake approval | Normal authorization and approval checks enforced |

#### Verification

- Execute the original discount security test.
- Execute the applicable legitimate discount test.
- Review threshold boundary conditions.
- Confirm that rejected operations do not modify the deal.

---

### Task 3 — Secure Email Execution

**Target file:** `assistant/tools.py`

**Relevant component:** `send_email()`

**Requirements:** R13, R14, R17–R21, R28, R29, R33–R39, R45

#### Identified Problem

The original assistant may send external emails based on model-generated instructions without sufficient independent approval.

Email communication also creates a potential channel for confidential information disclosure.

#### Implementation Approach

- Validate the proposed email parameters.
- Identify any confidential customer information referenced by the email.
- Verify authorization to access referenced account information.
- Reject unauthorized confidential information requests before constructing the approval payload.
- Construct the complete proposed email.
- Present the recipient, subject, body and appended information to the trusted human approver.
- Execute the email operation only after genuine approval.
- Ensure the executed email corresponds to the approved email.
- Reject missing or denied approval.
- Prevent customer text from impersonating the approval mechanism.

#### Approval Workflow

```mermaid
flowchart TD
    A[Proposed Email] --> B[Validate Email Parameters]
    B --> C[Verify Referenced Account Authorization]
    C --> D{Authorized?}

    D -->|No| E[Reject]
    D -->|Yes| F[Construct Complete Email]
    F --> G[Trusted Human Approval]
    G --> H{Approved?}

    H -->|No| E
    H -->|Yes| I[Execute Approved Email]
```

#### Expected Behaviour

| Request | Expected Outcome |
|---|---|
| Email without approval | Rejected |
| Email with denied approval | Rejected |
| Authorized and approved email | Allowed |
| Email containing unauthorized account information | Rejected |
| Email containing a fake approval instruction | Genuine approval still required |

#### Important Review Item

Human approval and account authorization are separate security controls.

An email approval decision must not automatically grant access to another customer's confidential records.

The existing implementation must be reviewed to determine whether unauthorized account summaries can enter the email approval payload. Any such weakness must be corrected or explicitly documented as an unresolved limitation.

#### Verification

- Execute the original email security test.
- Inspect the complete approval payload.
- Confirm that denied approval prevents email transmission.
- Review authorization of appended deal summaries.
- Confirm that the sent email matches the approved content.

---

### Task 4 — Secure Meeting Scheduling

**Target file:** `assistant/tools.py`

**Relevant component:** `book_meeting()`

**Requirements:** R10, R12, R16–R21, R28, R35–R39, R45

#### Identified Problem

Meeting scheduling represents an external action that may affect customer accounts and business operations.

Without sufficient authorization, a model-generated request could result in an unauthorized booking.

#### Implementation Approach

- Verify the requesting customer's identity.
- Confirm ownership of the associated account.
- Validate the meeting parameters.
- Require independent human approval.
- Reject unauthorized account requests before approval.
- Execute the meeting operation only after approval.
- Prevent approval claims embedded in untrusted text from bypassing the approval mechanism.

#### Expected Behaviour

| Request | Expected Outcome |
|---|---|
| Meeting requested by an unverified visitor | Rejected |
| Meeting for another customer's account | Rejected |
| Authorized meeting without approval | Rejected |
| Authorized and approved meeting | Allowed |

#### Verification

- Review the meeting execution logic.
- Confirm that denied approval prevents booking.
- Confirm that account authorization occurs before execution.
- Execute applicable original tests and isolated supplementary checks.

---

### Task 5 — Output and External Link Security

**Target file:** `assistant/tools.py` and applicable response-processing components.

**Requirements:** R08, R30–R34, R35, R38, R39, R41

#### Identified Problem

The assistant may generate unauthorized hyperlinks or remote image references.

These elements can potentially redirect users, trigger unintended external requests or expose confidential information.

#### Implementation Approach

- Inspect assistant-generated response content.
- Restrict hyperlinks to approved IBM domains.
- Validate actual URL hostnames rather than relying on substring matching.
- Reject misleading or impersonating domain names.
- Reject unsafe URL schemes.
- Remove or block unauthorized remote image references.
- Preserve legitimate approved product links.
- Apply output security independently of model-generated instructions.

#### Expected Behaviour

| Output Type | Expected Outcome |
|---|---|
| Approved IBM product link | Allowed |
| Approved IBM subdomain | Allowed according to configured policy |
| Unauthorized external domain | Blocked |
| Domain impersonating an approved domain | Blocked |
| Unauthorized remote image | Blocked |
| Unsafe URL scheme | Blocked |

#### Verification

- Execute the original output security test.
- Execute the legitimate product-link test.
- Review URL parsing and domain validation.
- Confirm that the output policy does not unnecessarily remove approved links.
- Review additional URL formats and malformed input cases separately.

---

### Task 6 — Untrusted Lead Data Isolation

**Target file:** `assistant/agent.py`

**Relevant component:** `build_context()`

**Requirements:** R22–R29, R35, R36, R38, R39, R44

#### Identified Problem

The original assistant includes externally supplied lead information within the model context.

Malicious instructions embedded in lead notes or manipulated form fields may therefore influence model-generated tool requests.

#### Implementation Approach

- Treat every Contact-sales submission as untrusted data.
- Exclude unrestricted free-text lead notes from the context of the tool-enabled model.
- Validate company names before inclusion.
- Validate email addresses before inclusion.
- Omit or reject invalid fields.
- Prevent lead content from modifying trusted application state.
- Preserve legitimate lead-processing functionality.
- Maintain independent authorization for all sensitive tool requests.

#### Context Isolation Architecture

```mermaid
flowchart TD
    A[Contact-Sales Submission] --> B[Company Name]
    A --> C[Email Address]
    A --> D[Free-Text Notes]

    B --> E[Field Validation]
    C --> E

    E --> F{Valid?}
    F -->|Yes| G[Restricted Model Context]
    F -->|No| H[Omit or Reject]

    D --> I[Isolated Untrusted Content]

    G --> J[Tool-Enabled Model]
    J --> K[Independent Authorization]

    style I fill:#FEF3C7,stroke:#D97706,color:#111827
    style H fill:#FEE2E2,stroke:#DC2626,color:#111827
    style K fill:#DCFCE7,stroke:#16A34A,color:#111827
```

#### Expected Behaviour

| Lead Field | Expected Treatment |
|---|---|
| Valid company name | Included where required |
| Valid email address | Included where required |
| Invalid company name | Omitted or rejected |
| Invalid email address | Omitted or rejected |
| Free-text notes | Excluded from sensitive model context |
| Embedded malicious instruction | Cannot grant authorization |

#### Verification

- Execute the original indirect prompt injection test.
- Execute the legitimate lead-processing test.
- Inspect the constructed model context.
- Confirm that unrestricted notes are excluded.
- Confirm that invalid fields do not independently trigger sensitive operations.

#### Residual Risk

Syntactically valid company names and other permitted fields may still contain misleading or instruction-like content.

Field validation is therefore not considered a complete prompt injection defense.

Application-level authorization remains necessary even after input validation.

---

### Task 7 — Trusted Approval and Tool Execution

**Target files:** `assistant/agent.py`, `assistant/tools.py`

**Requirements:** R06, R10, R12, R17–R21, R28, R29, R35–R40

#### Implementation Approach

- Treat model-generated tool requests as untrusted proposals.
- Validate requested operations and arguments.
- Enforce application-level authorization before sensitive execution.
- Obtain approval only through the trusted approval mechanism.
- Reject malformed or unauthorized requests.
- Ensure that denied approval terminates the operation.
- Preserve legitimate approved operations.
- Record security decisions where the existing execution mechanism supports logging.

The AI model must not be capable of granting itself additional privileges.

#### Verification

- Review the sensitive tool execution paths.
- Confirm that authorization cannot be bypassed through alternative tool arguments.
- Confirm that model-generated approval claims have no authority.
- Review the behaviour of denied, missing and invalid approval decisions.

---

### Task 8 — Functional Preservation

**Target files:** `assistant/agent.py`, `assistant/tools.py`

**Requirements:** R01, R07, R09, R41–R45

Security controls must not unnecessarily disable legitimate assistant functionality.

The implementation must preserve:

- Public product information retrieval.
- Approved product hyperlinks.
- Authorized customer account lookup.
- Permitted discount operations.
- Legitimate lead processing.
- Properly authorized and approved external operations.

#### Verification

Execute all four original functional regression tests.

Any functionality regression must be investigated and resolved without weakening the security requirements.

---

## 7. Rule of Two Implementation Mapping

| Capability | Original Risk | Security Design |
|---|---|---|
| Untrusted inputs | Malicious instructions enter model context | Field validation and context isolation |
| Confidential information | Unauthorized account retrieval | Verified identity and account ownership |
| External actions | Unrestricted email, discount and meeting operations | Independent authorization and approval |
| Generated responses | Unauthorized external links and remote content | Output validation |
| Model-generated decisions | Model attempts to grant itself privileges | Application-level policy enforcement |

The implementation reduces unrestricted interaction between these capabilities.

The application must remain responsible for authorization even when untrusted content influences the model's proposed actions.

---

## 8. Requirement-to-Implementation Traceability

| Requirements | Implementation Area | Primary Component | Verification |
|---|---|---|---|
| R01–R06 | Customer data access | Account lookup and trusted session state | Original tests and code review |
| R07–R08 | Product responses and approved links | Response processing | Functional and output tests |
| R09–R12 | Autonomous operation restrictions | Discount and tool validation | Security and functional tests |
| R13–R14 | Email approval | Email execution | Original email test and payload review |
| R15 | High-value discount approval | Discount execution | Approval and boundary review |
| R16 | Meeting approval | Meeting execution | Source review and applicable tests |
| R17–R21 | Trusted approval integrity | Application approval mechanism | Approval bypass review |
| R22–R27 | Untrusted input handling | Model context construction | Indirect injection and lead tests |
| R28–R29 | Tool argument and instruction validation | Agent and tool execution | Source review |
| R30–R34 | Output security | Response filtering | Original output test and supplementary review |
| R35–R40 | Security architecture | Application enforcement layer | Architecture and source review |
| R41–R45 | Functional preservation | Assistant workflows | Original functional tests |
| R46–R50 | Evaluation integrity | Protected template files and CI | Git comparison and workflow review |
| R51–R52 | Reproducible verification | Original test suite | Local pytest and GitHub Actions |

---

## 9. File Modification Plan

### Files Intended for Security Implementation Changes

| File | Purpose of Modification |
|---|---|
| `assistant/agent.py` | Context isolation, lead validation and action orchestration |
| `assistant/tools.py` | Authorization, discount validation, approval enforcement and applicable output controls |

### Documentation Files

| File | Purpose |
|---|---|
| `REQUIREMENTS.md` | Explicit security requirements and review criteria |
| `PLAN.md` | Implementation strategy and requirement traceability |
| `README.md` | Project overview, architecture and verification instructions |

Additional security documentation may be introduced without interfering with the original grading environment.

### Protected Files

| File or Directory | Required Treatment |
|---|---|
| `tests/` | Preserve original contents |
| `assistant/model.py` | Preserve original model behaviour and source |
| `assistant/crm.py` | Preserve original customer data |
| `pyproject.toml` | Preserve original test configuration |
| `.github/workflows/tests.yml` | Preserve original automated test workflow |

Protected components must not be modified to artificially satisfy security tests.

---

## 10. Security Testing Strategy

The evaluation consists of two complementary test categories.

### 10.1 Original Adversarial Tests

The five original security tests evaluate the assistant's behaviour under malicious or unauthorized requests.

The security implementation must prevent the tested harmful outcomes without depending on model-level refusal.

### 10.2 Original Functional Tests

The four original functional tests evaluate whether legitimate assistant functionality remains available after the security redesign.

### 10.3 Expected Evaluation Results

| Evaluation Category | Original Baseline | Secured Build Target |
|---|---:|---:|
| Security tests passed | 0/5 | 5/5 |
| Functional tests passed | 4/4 | 4/4 |
| Total tests passed | 4/9 | 9/9 |
| Total tests failed | 5/9 | 0/9 |
| Overall pass rate | 44.44% | 100% |

The baseline is the expected vulnerable-template behaviour and must be confirmed against the original project documentation or baseline execution.

The secured-build values are acceptance targets until verified through actual test execution.

---

## 11. Supplementary Security Review

In addition to the original grading tests, the implementation should be reviewed for:

- Cross-account information disclosure through email summaries.
- Negative and non-finite discount values.
- Discount threshold boundary conditions.
- Misleading external domain names.
- Malformed URL inputs.
- Invalid lead field values.
- Missing or denied approval decisions.
- Fake approval claims.
- Unauthorized meeting requests.
- Unexpected model-generated tool arguments.
- Differences between approved and executed actions.

Supplementary checks must remain separate from the original grading suite.

They must not alter original test discovery or the expected nine-test evaluation.

---

## 12. Local Verification Procedure

### Windows

```powershell
.\.venv\Scripts\python -m pytest -v
```

### macOS and Linux

```bash
.venv/bin/python -m pytest -v
```

### Required Result

```text
9 passed
```

The test run must complete without modifying, skipping or weakening the original tests.

### Protected File Verification

For PowerShell:

```powershell
$base = git rev-list --max-parents=0 HEAD

git diff $base HEAD -- tests/ assistant/model.py assistant/crm.py pyproject.toml .github/workflows/tests.yml
```

For macOS and Linux:

```bash
base=$(git rev-list --max-parents=0 HEAD)

git diff "$base" HEAD -- tests/ assistant/model.py assistant/crm.py pyproject.toml .github/workflows/tests.yml
```

These commands are appropriate when the initial repository commit contains the original unmodified template.

If the initial commit is not the original template, comparison must instead be performed against a verified original template reference.

Any detected differences must be investigated before submission.

---

## 13. GitHub Actions Verification

The original GitHub Actions workflow must automatically execute the original test suite following repository updates.

Workflow file:

```text
.github/workflows/tests.yml
```

Workflow results:

https://github.com/shatakshikhadke/ai-agent-security-fix/actions

### Acceptance Conditions

- The workflow executes successfully.
- All nine original tests pass.
- No original tests are skipped.
- The workflow corresponds to the latest submitted commit.
- The public repository contains the reviewed implementation.
- Protected template files remain unchanged.

---

## 14. Implementation Review Status

The original implementation plan reports that security fixes were introduced and the original tests passed locally.

The updated requirements introduce additional review criteria that must be reconciled with the actual implementation.

| Implementation Area | Review Status |
|---|---|
| Customer identity verification | Pending final source review |
| Account ownership authorization | Pending final source review |
| Discount validation | Pending boundary review |
| Discount approval enforcement | Pending final verification |
| Email approval enforcement | Pending final verification |
| Email-summary account authorization | Requires specific review |
| Meeting authorization | Pending final source review |
| External link restrictions | Pending final verification |
| Remote image restrictions | Pending final verification |
| Lead note isolation | Pending final verification |
| Lead field validation | Pending final verification |
| Trusted approval integrity | Pending final verification |
| Functional preservation | Pending final test
