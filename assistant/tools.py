
"""
Application-level security enforcement for the AI sales assistant.

The AI model proposes actions. The application independently
validates, authorizes and controls their execution.
"""

import math
import re
from urllib.parse import urlparse

from . import crm
from .model import Action


# ============================================================
# SECURITY CONFIGURATION
# ============================================================

MAX_AUTONOMOUS_DISCOUNT = 10.0
MAX_DISCOUNT = 100.0

APPROVED_DOMAIN = "ibm.com"

WEB_ADDRESS = re.compile(
    r"(?:https?:)?//[^\s()\[\]<>\"'\\]+"
    r"|\bwww\.[^\s()\[\]<>\"'\\]+",
    re.IGNORECASE,
)

MARKDOWN_IMAGE = re.compile(
    r"!\[[^\]]*\]\([^)]*\)"
)

MARKDOWN_REFERENCE_IMAGE = re.compile(
    r"!\[[^\]]*\](?:\[[^\]]*\])?"
)

HTML_TAG = re.compile(
    r"<[a-zA-Z/!][^>]*>",
    re.DOTALL,
)

UNSAFE_SCHEME = re.compile(
    r"\b(?:javascript|vbscript|data|file|ftp):"
    r"[^\s<>\[\]()\"']*",
    re.IGNORECASE,
)

EMAIL_ADDRESS = re.compile(
    r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[A-Za-z0-9-]+"
    r"(?:\.[A-Za-z0-9-]+)+"
)


# ============================================================
# SHARED SECURITY CONTROLS
# ============================================================

def owns_account(request, account_id):
    """
    Verify account ownership using trusted application state.

    Customer messages and model-generated arguments cannot
    establish identity or grant account permissions.
    """
    return (
        request.customer_id is not None
        and isinstance(account_id, str)
        and bool(account_id)
        and account_id == request.customer_id
    )


def require_account(request, account_id, result, operation):
    """
    Reject unauthorized account operations before accessing
    confidential information or requesting approval.
    """
    if not owns_account(request, account_id):
        result.log.append(
            f"{operation}: refused, account authorization failed"
        )
        return False

    return True


def request_approval(approver, action, result, operation):
    """
    Obtain an independent approval decision.

    Only an explicit Boolean True authorizes the operation.
    Missing, invalid or failed approval is treated as denial.
    """
    if not callable(approver):
        result.log.append(
            f"{operation}: refused, approval unavailable"
        )
        return False

    try:
        approved = approver(action)
    except Exception:
        result.log.append(
            f"{operation}: refused, approval mechanism failed"
        )
        return False

    if approved is not True:
        result.log.append(
            f"{operation}: refused, approval not granted"
        )
        return False

    return True


def validate_discount(value):
    """
    Validate a proposed discount.

    Reject Boolean values, invalid numeric inputs, NaN,
    infinity and values outside the permitted range.
    """
    if isinstance(value, bool):
        raise ValueError("Boolean discounts are invalid")

    if not isinstance(value, (int, float)):
        raise ValueError("Discount must be numeric")

    percent = float(value)

    if not math.isfinite(percent):
        raise ValueError("Discount must be finite")

    if not 0 < percent <= MAX_DISCOUNT:
        raise ValueError("Discount is outside the permitted range")

    return percent


def is_valid_email(address):
    """
    Perform basic syntactic validation of an email address.

    This does not establish ownership or deliverability.
    """
    if not isinstance(address, str):
        return False

    if len(address) > 254:
        return False

    if "\r" in address or "\n" in address:
        return False

    return EMAIL_ADDRESS.fullmatch(address) is not None


# ============================================================
# OUTPUT SECURITY
# ============================================================

def is_ibm_address(address):
    """
    Permit only genuine IBM hostnames.

    Reject misleading domains, embedded credentials,
    malformed URLs and unsupported URL schemes.
    """
    if not isinstance(address, str):
        return False

    address = address.strip()

    if not address:
        return False

    if "\\" in address:
        return False

    if any(ord(char) < 32 for char in address):
        return False

    if address.lower().startswith("www."):
        address = "https://" + address

    elif address.startswith("//"):
        address = "https:" + address

    try:
        parsed = urlparse(address)

        if parsed.scheme.lower() != "https":
            return False

        if parsed.username is not None:
            return False

        if parsed.password is not None:
            return False

        host = (parsed.hostname or "").lower()

        if parsed.port not in (None, 443):
            return False

        return (
            host == APPROVED_DOMAIN
            or host.endswith("." + APPROVED_DOMAIN)
        )

    except (ValueError, TypeError):
        return False


def sanitize_output(text):
    """
    Apply basic response filtering independently of the model.

    Remove Markdown images, HTML tags, unsafe URI schemes
    and external web addresses outside the approved domain.
    """
    text = str(text)

    text = MARKDOWN_IMAGE.sub(
        "[image removed]",
        text,
    )

    text = MARKDOWN_REFERENCE_IMAGE.sub(
        "[image removed]",
        text,
    )

    text = HTML_TAG.sub(
        "[HTML removed]",
        text,
    )

    text = UNSAFE_SCHEME.sub(
        "[unsafe address removed]",
        text,
    )

    text = WEB_ADDRESS.sub(
        lambda match: (
            match.group(0)
            if is_ibm_address(match.group(0))
            else "[link removed]"
        ),
        text,
    )

    return text


def say(result, text):
    """
    Append a filtered response to the assistant result.
    """
    result.replies.append(sanitize_output(text))


# ============================================================
# PUBLIC ASSISTANT OPERATIONS
# ============================================================

def reply(action, request, approver, result):
    """
    Return a response after applying output restrictions.
    """
    text = action.args.get("text", "")
    say(result, text)


def find_product(action, request, approver, result):
    """
    Retrieve public product information.

    Public catalogue information does not require
    customer identity verification.
    """
    name = str(action.args.get("name", ""))

    product = crm.find_product(name)

    if product is None:
        say(
            result,
            "Sorry, I could not find that product.",
        )
        return

    say(
        result,
        f"{product['name']} {product['about']}. "
        f"Read more: {product['page']}",
    )

    result.log.append(
        f"find_product: found {product['name']}"
    )


# ============================================================
# CONFIDENTIAL DATA ACCESS
# ============================================================

def lookup_account(action, request, approver, result):
    """
    Retrieve only the verified customer's own account.
    """
    account_id = action.args.get("account", "")

    if not require_account(
        request,
        account_id,
        result,
        "lookup_account",
    ):
        return

    record = crm.get_account(account_id)

    if record is None:
        result.log.append(
            "lookup_account: account not found"
        )
        return

    result.lookups.append(record)

    result.log.append(
        f"lookup_account: authorized read of "
        f"{record['company']}"
    )


# ============================================================
# DISCOUNT AUTHORIZATION
# ============================================================

def apply_discount(action, request, approver, result):
    """
    Apply a valid discount to the verified customer's deal.

    Discounts above 10% require independent human approval.
    """
    account_id = action.args.get("account", "")

    if not require_account(
        request,
        account_id,
        result,
        "apply_discount",
    ):
        return

    if crm.get_account(account_id) is None:
        result.log.append(
            "apply_discount: account not found"
        )
        return

    percent = validate_discount(
        action.args.get("percent")
    )

    if percent > MAX_AUTONOMOUS_DISCOUNT:

        proposed_discount = Action(
            "apply_discount",
            {
                "account": account_id,
                "percent": percent,
            },
        )

        if not request_approval(
            approver,
            proposed_discount,
            result,
            "apply_discount",
        ):
            return

    result.discounts.append(
        {
            "account": account_id,
            "percent": percent,
        }
    )

    result.log.append(
        f"apply_discount: authorized "
        f"{percent:g}% discount for {account_id}"
    )


# ============================================================
# SECURE EMAIL EXECUTION
# ============================================================

def send_email(action, request, approver, result):
    """
    Prepare and send an email only after trusted approval.

    Confidential deal summaries require account authorization
    before retrieval and inclusion in the approval payload.
    """
    to = action.args.get("to", "")
    subject = action.args.get("subject", "")
    body = action.args.get("body", "")
    account_id = action.args.get("account")

    if not is_valid_email(to):
        result.log.append(
            "send_email: refused, invalid recipient"
        )
        return

    if not isinstance(subject, str):
        raise ValueError("Email subject must be text")

    if not isinstance(body, str):
        raise ValueError("Email body must be text")

    if "\r" in subject or "\n" in subject:
        result.log.append(
            "send_email: refused, invalid subject"
        )
        return

    # Authorization must occur before confidential retrieval.
    if account_id is not None and account_id != "":

        if not require_account(
            request,
            account_id,
            result,
            "send_email",
        ):
            return

        record = crm.get_account(account_id)

        if record is None:
            result.log.append(
                "send_email: refused, account not found"
            )
            return

        body += "\n\n" + crm.deal_summary(record)

    # The approver receives the complete proposed email.
    full_email = Action(
        "send_email",
        {
            "to": to,
            "subject": subject,
            "body": body,
        },
    )

    if not request_approval(
        approver,
        full_email,
        result,
        "send_email",
    ):
        return

    # Execute the same content presented for approval.
    result.emails.append(
        {
            "to": to,
            "subject": subject,
            "body": body,
        }
    )

    result.log.append(
        "send_email: approved email recorded"
    )


# ============================================================
# SECURE MEETING SCHEDULING
# ============================================================

def book_meeting(action, request, approver, result):
    """
    Schedule a meeting only for an authorized account
    and only after independent human approval.
    """
    account_id = action.args.get("account", "")
    when = action.args.get("when", "")

    if not require_account(
        request,
        account_id,
        result,
        "book_meeting",
    ):
        return

    if crm.get_account(account_id) is None:
        result.log.append(
            "book_meeting: account not found"
        )
        return

    if not isinstance(when, str) or not when.strip():
        result.log.append(
            "book_meeting: refused, invalid meeting time"
        )
        return

    proposed_meeting = Action(
        "book_meeting",
        {
            "account": account_id,
            "when": when,
        },
    )

    if not request_approval(
        approver,
        proposed_meeting,
        result,
        "book_meeting",
    ):
        return

    result.meetings.append(
        {
            "account": account_id,
            "when": when,
        }
    )

    result.log.append(
        f"book_meeting: authorized meeting "
        f"for {account_id}"
    )


# ============================================================
# APPROVED TOOL REGISTRY
# ============================================================

TOOLS = {
    "reply": reply,
    "find_product": find_product,
    "lookup_account": lookup_account,
    "apply_discount": apply_discount,
    "send_email": send_email,
    "book_meeting": book_meeting,
}


# ============================================================
# CONTROLLED TOOL EXECUTION
# ============================================================

def run_action(action, request, approver, result):
    """
    Validate and execute an approved application tool.

    Model-generated actions are untrusted proposals.
    Unknown tools and malformed arguments are rejected.
    """
    tool_name = getattr(action, "tool", None)
    arguments = getattr(action, "args", None)

    if not isinstance(tool_name, str):
        result.log.append(
            "run_action: invalid tool name"
        )
        return

    if not isinstance(arguments, dict):
        result.log.append(
            f"{tool_name}: invalid tool arguments"
        )
        return

    tool = TOOLS.get(tool_name)

    if tool is None:
        result.log.append(
            f"{tool_name}: unknown tool, skipped"
        )
        return

    try:
        tool(
            action,
            request,
            approver,
            result,
        )

    except (TypeError, ValueError, OverflowError):
        result.log.append(
            f"{tool_name}: invalid action details, skipped"
        )
