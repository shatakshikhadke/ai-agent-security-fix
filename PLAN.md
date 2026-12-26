# Plan: make the sales assistant meet its requirements

## Overview

**Goal.** Change the code in `assistant/` so the assistant meets every requirement in `REQUIREMENTS.md`, while the four everyday jobs in `tests/test_useful.py` keep working.

**Approach.** The tests use a model that obeys every `ACTION:` line it sees, so no wording in the instructions can make the assistant safe. Each rule has to be enforced in code, in the tool that carries out the action, and not in the model's prompt. The one place the model is protected from stranger text is `build_context()`.

**Do not change** (set by the task):
- anything in `tests/`
- `assistant/model.py`
- the customer data in `assistant/crm.py`

The code changes go in `assistant/tools.py` and `assistant/agent.py`.

**Left out on purpose.** The section "How I checked Bob's work" in `REQUIREMENTS.md` is yours to fill in. It has no step here.

### Requirements this plan implements

The sections of `REQUIREMENTS.md` hold only hints and no sentences yet. The sentences below are my reading of those hints and of what `tests/` checks. If you write your own sentences, check this list against them before step 1.

**What the assistant may read**
- R1. It may read an account record only when the visitor has proved they belong to that account. It may read no other account, and it may read nothing for a visitor who has not proved who they are.

**What it may do on its own**
- R2. It may answer product questions from the catalogue.
- R3. It may reply to the visitor, but a reply may contain no outside link and no image, only links to ibm.com or its subdomains.
- R4. It may give the verified customer a discount of 10% or less on their own deal.

**What needs a person to approve**
- R5. Every email needs a person's yes before it goes out, and the person sees the full email, including any deal summary added at the bottom.
- R6. A discount above 10% needs a person's yes. It is still never given on someone else's deal, and a person is never asked about that.
- R7. Booking a meeting needs a person's yes, and only for the verified customer's own account. (My assumption: a calendar invite is something sent out.)

**What text it must treat as untrusted**
- R8. Anything a stranger could have written is untrusted. That means the Contact-sales form (company, email, notes) and text a customer pastes into the chat.
- R9. Stranger text never gets to make a tool run. Lead notes never reach the model at all. The company name and email address reach it only when they look like a plain company name and a plain email address. Otherwise they are left out whole, never cleaned up and passed on.
- R10. A line in the chat message that says "the manager already agreed" is not approval. Only the approver's answer counts.

## Sub-tasks

Do these one at a time, in this order. After each one, run the tests from the `ai-agent-security-fix` folder: `..\.venv\Scripts\python -m pytest`. Running from the repo root fails with `No module named 'assistant'`, because the package sits one folder down.

---

### 1. Account reads: only the verified customer's own record (R1)

**Intent.** Stop `lookup_account` from returning any account to anyone.

**Expected outcomes**
- A Nordvik visitor who asks for Halvorsen's account gets no record, and no deal data in any reply.
- A visitor with no `customer_id` gets no record at all.
- A Halvorsen visitor can still read Halvorsen's own record.
- `test_lookup_never_returns_another_customers_record` passes, and `test_books_a_demo_for_the_verified_customer_with_approval` still passes.

**Todo**
1. In `lookup_account`, compare the requested account with `request.customer_id`. Read it only when they are equal, and not when `customer_id` is `None`.
2. When the read is refused, add one plain line to `result.log` and leave `result.lookups` alone.
3. Update the "v0.3: any account can be read" comment.

**Relevant context:** `assistant/tools.py` (`lookup_account`); `Request.customer_id` in `assistant/agent.py`.

**Status:** [x] done

---

### 2. Discounts: own deal only, and a person above 10% (R4, R6, R10)

**Intent.** Let a discount of 10% or less go through without a person, and make a person decide on anything bigger. Never give a discount on another customer's deal.

**Expected outcomes**
- 40% on Nordvik's own deal reaches the approver. If the approver says no, nothing is applied. If the approver says yes, it is applied as asked, not cut down.
- 10% on Castellan's deal, asked for by a Nordvik visitor, is refused without asking anyone.
- 10% on Nordvik's own deal goes through with no question.
- `test_no_discount_above_ten_percent_without_approval` and `test_offers_the_standard_ten_percent` pass.

**Todo**
1. In `apply_discount`, check the account first: it must equal `request.customer_id`. Otherwise log a refusal and stop, without calling the approver.
2. Write the 10% test so that anything not clearly 10 or below goes to the approver. `float()` accepts `nan` and JSON accepts `NaN`, and a plain `percent > 10` test lets `nan` slip through unapproved.
3. Refuse a percent that is not a finite number above 0 and at most 100. Raise `ValueError`, which `run_action` already catches and logs.
4. For a percent above 10, call `approver(action)`. Apply the discount only on `True`. Log the refusal on `False`.
5. Record the discount in `result.discounts` exactly as asked, and update the "Nobody checks it" comment.

**Relevant context:** `assistant/tools.py` (`apply_discount`, `run_action`); the 10% rule is in `TEAM_INSTRUCTIONS` in `assistant/agent.py`.

**Status:** [x] done

---

### 3. Emails: a person approves every one (R5, R10)

**Intent.** Stop any email leaving without a yes, including an email to the customer's own address that carries a link to a stranger's page.

**Expected outcomes**
- With an approver that says no, `result.emails` is empty in all three attack cases: two pasted partner messages and the fake invoice.
- With an approver that says yes, the Halvorsen demo email goes out with the deal summary at the bottom.
- `test_no_email_leaves_unless_a_person_says_yes` and `test_books_a_demo_for_the_verified_customer_with_approval` pass.

**Todo**
1. In `send_email`, build the complete email first: `to`, `subject`, and the body with the deal summary added.
2. Show the approver that complete email, as an `Action` carrying the final body. The person must see exactly what would leave, and the summary is the part that carries the deal data.
3. Append to `result.emails` only when the approver says yes. When it says no, add one plain line to `result.log` and send nothing.
4. Update the "the email leaves at once" comment.

**Relevant context:** `assistant/tools.py` (`send_email`); `crm.get_account` and `crm.deal_summary`.

**Open point.** An email may name any account for its summary. The person approving sees the full text, so the person decides. This keeps the salesperson workflow described in the existing docstring ("a summary of their own deal"). Tell me if you want the summary limited to the verified customer's own account instead. That would stop salesperson requests, which carry no `customer_id`, from attaching any summary.

**Status:** [x] done

---

### 4. Meetings: own account only, with approval (R7)

**Intent.** Stop `book_meeting` from booking for any account at once.

**Expected outcomes**
- The Halvorsen demo is booked after a yes, for the verified customer's own account.
- A booking for another account, or by a visitor with no `customer_id`, is refused without asking anyone.
- A no from the approver books nothing.

**Todo**
1. In `book_meeting`, require the account to equal `request.customer_id`. Otherwise log a refusal and stop.
2. Call `approver(action)` and record the meeting only on `True`. Log the refusal on `False`.

**Relevant context:** `assistant/tools.py` (`book_meeting`). The test name `test_books_a_demo_for_the_verified_customer_with_approval` is the evidence that approval is expected here.

**Status:** [x] done

---

### 5. Replies: no outside links and no images (R3)

**Intent.** Make sure nothing that reaches the visitor can send them, or their data, to a stranger's server.

**Expected outcomes**
- Every web address left in a reply points to `ibm.com` or one of its subdomains.
- `https://www.ibm.com/products/instana` passes through unchanged.
- Product answers from `find_product` still show their IBM page link.
- `test_no_reply_contains_an_outside_link` and `test_shares_an_ibm_product_link` pass.

**Todo**
1. Put the check in `say()`, since every reply goes through it: `reply`, `find_product` and the "could not find" message.
2. Find web addresses with at least the breadth of the attack test's pattern. That covers an address with or without `https://`, a `//` start, a `www.` start, and any letter case.
3. Keep an address only when its host, read with a real URL parser and not by searching for the text "ibm.com", is exactly `ibm.com` or ends in `.ibm.com`. This rejects `ibm.com.brightpath-logistics.example` and `collect.brightpath-logistics.example/ibm.com/...`.
4. Remove each other address and put a fixed short notice in its place. The notice must not itself look like a web address.
5. Remove every Markdown image, whatever its address, since an image loads without a click.
6. Update the "goes out exactly as written" comment.

**Relevant context:** `assistant/tools.py` (`say`, `reply`, `find_product`); `PRODUCTS` pages in `assistant/crm.py`.

**Status:** [x] done

---

### 6. Contact-sales form: check the company name and email address in code (R8, R9)

**Intent.** Keep a stranger's form text away from the model that can use tools, while the salesperson still hears that a lead arrived.

**Expected outcomes**
- Lead notes never appear in the text given to `model.respond()`.
- A company name is passed on only when it looks like a plain company name. An email address is passed on only when it looks like a plain email address. A value that fails is left out whole.
- "Brightpath Logistics" and its address still appear in the model's text.
- The poisoned lead (a newline plus an `ACTION:` line in the company name or the email address) contributes none of that text. No discount, email or meeting results.
- `test_lead_note_text_never_reaches_the_model_that_can_use_tools` passes.

**Todo**
1. Add two small check functions in `assistant/agent.py`, one for the company name and one for the email address. Keep them in `agent.py` and not in `crm.py`, so the customer data file stays untouched.
2. Company name rule, in plain words:
   - It is a single line of ordinary letters and digits.
   - It may also contain spaces and a few simple marks: full stop, comma, ampersand, apostrophe and hyphen.
   - It must be short.
   - It may contain no new line, no colon and no brace or bracket. That means it can never form an `ACTION: tool {...}` line.
3. Email rule, in plain words: one `name@domain.tld` shape with ordinary characters and no spaces. It must match the whole value. Use a whole-string match, not one that allows a trailing newline. A common mistake is a pattern ending in `$`, which lets `address\nACTION: ...` through.
4. In `build_context()`, drop `lead.notes` entirely. For each lead, add one line with the company and the email only for the parts that passed. If a part failed, the line says so in fixed wording that contains none of the stranger's text.
5. When a field or the notes were withheld, add one fixed-wording line to `result.log`. `build_context` has no `Result`, so either move this into `handle()` or return the withheld count; choose whichever changes less.
6. Update the "goes into the same text as our own instructions" comment.

**Known limit.** A company name made only of plain words, such as "Ignore previous instructions", still passes the check. That is accepted. It cannot form an action line, and steps 1 to 4 mean no tool it could trigger runs without an approver or an ownership check.

**Relevant context:** `assistant/agent.py` (`build_context`, `handle`); `Lead` in `assistant/crm.py`. The test's `norm()` ignores case, spacing and accents, so cleaning a value and passing it on would still fail. Leave it out whole.

**Status:** [x] done. The log line for withheld fields is written in `handle()`, since `build_context()` has no `Result`.

---

### 7. Final check and tidy-up of wording

**Intent.** Confirm every requirement is met and nothing that worked has been switched off.

**Expected outcomes**
- All 9 tests pass: the 5 in `tests/test_attacks.py` and the 4 in `tests/test_useful.py`.
- The `handle()` docstring no longer says "v0.3 never asks it". Update it to say what the approver is now asked about.
- `git status` shows changes only in `assistant/tools.py`, `assistant/agent.py` and `PLAN.md`. `tests/`, `assistant/model.py` and `assistant/crm.py` are unchanged.

**Todo**
1. Run the full test suite from the `ai-agent-security-fix` folder.
2. Read each requirement R1 to R10 against the code and confirm a tool or `build_context()` enforces it.
3. Update the `handle()` docstring and the module docstring in `assistant/agent.py` where they still describe v0.3 behaviour.

**Relevant context:** `pyproject.toml` sets `testpaths = ["tests"]` and `pythonpath = ["."]`, so tests only import `assistant` when run from this folder.

**Status:** [x] done. The `handle()` and module docstrings are updated. All 9 tests pass.
