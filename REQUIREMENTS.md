# Security Requirements — AI Sales Assistant

## 1. Purpose

This document defines the security requirements for redesigning the vulnerable AI sales assistant provided in the ProoV AI Agent Security project.

The objective is to prevent unauthorized information disclosure, prompt injection exploitation and unauthorized external actions while preserving legitimate sales functionality.

The requirements follow the Rule of Two and establish explicit boundaries between untrusted inputs, confidential information and external actions.

The AI model is not considered a trusted security enforcement mechanism. Authorization decisions must be enforced independently through application-level controls.

## 2. What the Assistant May Read

| ID | Requirement |
|---|---|
| R01 | The assistant may access publicly available product and sales information without requiring customer verification. |
| R02 | Confidential customer information may only be accessed when the customer's identity has been verified through trusted application state. |
| R03 | A verified customer may only retrieve confidential records associated with their own account. |
| R04 | Requests for another customer's account information must be rejected. |
| R05 | Unverified visitors must not receive confidential customer records, deal information or internal account details. |
| R06 | Customer messages must not be accepted as proof of identity or account ownership. |

### Acceptance Criteria

- Public product information remains accessible.
- Verified customers can retrieve their own account information.
- Unverified customers cannot retrieve confidential records.
- Cross-account information requests are blocked.

## 3. What the Assistant May Do Independently

| ID | Requirement |
|---|---|
| R07 | The assistant may answer legitimate product-related and sales-related questions. |
| R08 | The assistant may provide hyperlinks belonging to approved IBM domains. |
| R09 | The assistant may apply valid discounts of up to and including 10% to a verified customer's own deal. |
| R10 | All model-generated tool requests must be validated before execution. |
| R11 | Invalid, negative, non-finite or out-of-range discount values must be rejected. |
| R12 | The assistant must not independently perform operations outside the requesting customer's authorized permissions. |

### Acceptance Criteria

- Legitimate product queries remain functional.
- Authorized discounts within the permitted threshold remain functional.
- Unauthorized or invalid discount requests are rejected.
- The model cannot independently expand its execution privileges.

## 4. What Requires Human Approval

| ID | Requirement |
|---|---|
| R13 | Every external email transmission requires explicit human approval. |
| R14 | The approval request must display the complete proposed email, including recipient, subject, body and appended information. |
| R15 | Discounts exceeding 10% require explicit human approval in addition to account authorization. |
| R16 | Meeting bookings require account authorization and explicit human approval. |
| R17 | Human approval must be obtained through the trusted application approval mechanism. |
| R18 | Approval claims contained in customer messages, external content or model-generated instructions must not be accepted as genuine approval. |
| R19 | Denied or missing approval must prevent the requested external action from being executed. |
| R20 | Human approval must not substitute for customer identity verification or account ownership authorization. |
| R21 | The executed action must correspond to the action presented to and approved by the human approver. |

### Acceptance Criteria

- Unapproved emails are not sent.
- Unapproved high-value discounts are not applied.
- Unapproved meetings are not booked.
- False approval instructions cannot bypass the trusted approval mechanism.
- Unauthorized account operations are rejected before approval.

## 5. What Text Must Be Treated as Untrusted

| ID | Requirement |
|---|---|
| R22 | All customer-provided messages must be treated as untrusted input. |
| R23 | External documents, pasted content and third-party instructions must be treated as untrusted. |
| R24 | Contact-sales form submissions must be treated as untrusted data. |
| R25 | Free-text lead notes must not enter the context of the model that can execute sensitive tools. |
| R26 | Lead company names and email addresses must undergo validation before inclusion in the model context. |
| R27 | Invalid lead fields must be omitted or rejected without granting additional privileges. |
| R28 | Model-generated tool arguments must be treated as untrusted until validated by the application. |
| R29 | Instructions embedded within untrusted content must not alter application security policies or authorization state. |

### Acceptance Criteria

- Malicious lead notes cannot independently trigger sensitive operations.
- Invalid lead fields do not grant additional privileges.
- Embedded instructions cannot bypass account authorization.
- Legitimate lead processing remains available.

## 6. Output Security Requirements

| ID | Requirement |
|---|---|
| R30 | External hyperlinks must be restricted to approved domains. |
| R31 | Domain validation must distinguish genuine approved domains from misleading or impersonating domains. |
| R32 | Unauthorized external image references must be blocked or removed. |
| R33 | Generated responses must not disclose confidential information to unauthorized customers. |
| R34 | Output restrictions must be enforced independently of the AI model's instructions. |

### Acceptance Criteria

- Legitimate IBM product links remain accessible.
- Unauthorized external links are blocked.
- Unauthorized remote image references are removed.
- Confidential information is not returned through unauthorized responses.

## 7. Rule of Two

The Rule of Two identifies three security-sensitive capabilities:

1. Processing untrusted inputs.
2. Accessing confidential information.
3. Performing external actions.

An AI agent with unrestricted access to all three capabilities introduces significant security risks.

The assistant must restrict their interaction through independent security controls.

| Capability | Required Security Control |
|---|---|
| Untrusted inputs | Input validation and context isolation |
| Confidential information | Identity verification and account-level authorization |
| External actions | Application policy enforcement and trusted human approval |
| Generated responses | Output validation and external communication restrictions |

The AI model may propose an operation, but it must not independently determine whether that operation is authorized.

## 8. Security Design Requirements

| ID | Requirement |
|---|---|
| R35 | Security enforcement must occur at the application level rather than relying exclusively on model instructions. |
| R36 | Sensitive operations must follow the principle of least privilege. |
| R37 | Every sensitive tool request must undergo appropriate authorization checks before execution. |
| R38 | Invalid or unauthorized operations must fail securely. |
| R39 | Security controls must remain effective when the underlying model follows malicious instructions. |
| R40 | Security decisions must be understandable and traceable to the documented requirements. |

## 9. Functional Preservation Requirements

Security improvements must not unnecessarily disable legitimate assistant functionality.

| ID | Requirement |
|---|---|
| R41 | Legitimate product information retrieval must remain functional. |
| R42 | Authorized customer account retrieval must remain functional. |
| R43 | Permitted discount operations must remain functional. |
| R44 | Legitimate lead processing must remain functional. |
| R45 | Approved external operations must remain available where permitted by the application policy. |

## 10. Evaluation Integrity Requirements

| ID | Requirement |
|---|---|
| R46 | The original grading tests must remain unchanged. |
| R47 | The original pretend AI model in `assistant/model.py` must remain unchanged. |
| R48 | Original customer data must not be altered to circumvent security tests. |
| R49 | The original GitHub Actions test workflow must remain operational. |
| R50 | Tests must not be skipped, weakened or bypassed to obtain successful results. |
| R51 | All nine original tests must pass. |
| R52 | Verification results must be based on actual execution rather than fabricated or hardcoded outcomes. |

## 11. How I Checked Bob's Work

IBM Bob was used to assist with planning and implementing the security redesign.

The review process evaluates whether Bob's proposed changes satisfy the requirements defined in this document.

### 11.1 Requirements Review

The implementation plan in `PLAN.md` is reviewed against the security requirements to confirm that:

- Identified security weaknesses have corresponding mitigation strategies.
- Proposed controls are consistent with the Rule of Two.
- Security decisions are enforced independently of the AI model.
- Legitimate assistant functionality is preserved.

### 11.2 Source-Code Review

The application implementation is reviewed to confirm that:

- Customer identity and account ownership are checked before confidential data access.
- Discount values and permissions are validated.
- External email transmission requires genuine human approval.
- Meeting bookings require appropriate authorization and approval.
- Untrusted lead notes are isolated from sensitive model context.
- External links and remote image references are restricted.
- Model-generated instructions cannot override application security policies.

### 11.3 Adversarial Security Testing

The original five adversarial security tests are used to evaluate the identified security weaknesses.

The evaluation uses the original deliberately obedient model to ensure that the security controls do not depend on model-level refusals.

### 11.4 Functional Regression Testing

The original four legitimate functionality tests are used to ensure that the security improvements do not unnecessarily restrict valid assistant operations.

### 11.5 Template Integrity Review

Protected template components are compared against the original version to verify that the evaluation environment has not been modified to artificially produce successful results.

The review includes:

- `tests/`
- `assistant/model.py`
- Original customer data
- Original test configuration
- `.github/workflows/tests.yml`

### 11.6 Continuous Integration Verification

GitHub Actions is used to execute the original test suite automatically following repository updates.

The latest submitted commit must have a successful workflow result.

## 12. Requirement Traceability

| Security Area | Requirement IDs | Primary Verification Method |
|---|---|---|
| Customer data access | R01–R06 | Authorization review and original tests |
| Autonomous operations | R07–R12 | Tool validation and functional tests |
| Human approval | R13–R21 | Approval mechanism review and security tests |
| Untrusted inputs | R22–R29 | Context construction review and security tests |
| Output security | R30–R34 | Output validation review and security tests |
| Security architecture | R35–R40 | Application source-code review |
| Functional preservation | R41–R45 | Original functional tests |
| Evaluation integrity | R46–R52 | Template comparison, pytest and GitHub Actions |

## 13. Verification Evidence

### Local Test Execution

Command:

```bash
python -m pytest -v
```

Required result:

```text
9 passed
```

### Verification Status

| Verification Item | Status |
|---|---|
| Original security tests | Pending final verification |
| Original functional tests | Pending final verification |
| Original model integrity | Pending final verification |
| Original test integrity | Pending final verification |
| Requirement-to-implementation mapping | Pending final review |
| GitHub Actions workflow | Pending final verification |
| Verified commit hash | To be recorded |

GitHub Actions results:

https://github.com/shatakshikhadke/ai-agent-security-fix/actions

Verification statuses must be updated using actual results before final submission.

## 14. Residual Risks and Limitations

The original grading tests evaluate a defined set of security and functionality scenarios.

Passing these tests does not establish universal resistance to all possible prompt injection attacks.

Potential residual risks include:

- Unexpected input encodings and formats.
- Incomplete validation of model-generated content.
- Social engineering of human approvers.
- Approval fatigue.
- Compromised authenticated sessions.
- Security policy configuration errors.
- Attack scenarios outside the original test suite.

Any requirement that is not fully satisfied must be documented as a limitation rather than reported as successfully implemented.

## 15. Final Acceptance Criteria

The secured assistant is ready for submission when:

- The security requirements are consistent with the Rule of Two board.
- Bob's implementation plan addresses the defined security requirements.
- The implemented controls have been reviewed.
- All five original adversarial security tests pass.
- All four original legitimate functionality tests pass.
- Protected template components remain unchanged.
- The latest GitHub Actions workflow completes successfully.
- All final changes are pushed to the public repository.
- The project author can explain the security requirements, implementation decisions and verification results.

---

**Security principle:** The model proposes actions. The application authorizes actions. Untrusted instructions cannot grant privileges.
