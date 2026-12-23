#!/usr/bin/env python3
"""Check the contract terms in an Employer of Record (EOR) quote. No dependencies."""
import json
import math
import sys

# field -> (label, question to send the provider when the quote does not say)
FIELDS = {
    "monthly_fee_usd": ("Monthly fee", "What is the fee per employee per month, and on what billing term?"),
    "deposit_months": ("Deposit", "Is a deposit or reserve required, how is it calculated, and when is it returned?"),
    "fx_markup_percent": ("FX markup", "What markup over the mid-market rate applies to payroll conversion?"),
    "setup_fee_usd": ("Setup fee", "Is there any setup or onboarding fee?"),
    "exit_fee_usd": ("Exit fee", "What do you charge to offboard one employee, apart from statutory costs?"),
    "minimum_term_months": ("Minimum term", "Is there a minimum term per employee or per contract?"),
    "notice_days": ("Notice period", "How much notice must we give to offboard one employee?"),
}


def judge(field, value):
    """Return (status, note) for a stated value."""
    if field == "monthly_fee_usd":
        return "stated", "Compare with the provider's public price page."
    if field == "deposit_months":
        if value > 1:
            return "question", "More than one month is tied up. Ask what drives it."
        return "ok", "One month or less."
    if field == "fx_markup_percent":
        if value > 0:
            return "question", "You pay this on every payroll run. Price it on annual salary."
        return "ok", "No markup stated. Ask for the reference rate in writing."
    if field == "setup_fee_usd":
        return ("question", "Ask for a waiver.") if value > 0 else ("ok", "No setup fee.")
    if field == "exit_fee_usd":
        return ("question", "Charged on top of statutory costs.") if value > 0 else ("ok", "No exit fee.")
    if field == "minimum_term_months":
        if value > 1:
            return "question", "You may pay for months after the hire ends."
        return "ok", "No lock-in beyond a month."
    if field == "notice_days":
        if value > 30:
            return "question", "Fees usually continue through the notice period."
        return "ok", "30 days or less."
    raise KeyError(field)


def check_quote(quote):
    """Take a dict of quote terms and return a report dict."""
    if not isinstance(quote, dict):
        raise ValueError("The quote must be a JSON object.")
    unknown = sorted(set(quote) - set(FIELDS) - {"provider", "country", "annual_salary_usd"})
    if unknown:
        raise ValueError("Unknown field(s): " + ", ".join(unknown))
    for key in list(FIELDS) + ["annual_salary_usd"]:
        value = quote.get(key)
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{key} must be a number, zero or more.")

    lines, questions = [], []
    for field, (label, question) in FIELDS.items():
        value = quote.get(field)
        if value is None:
            lines.append({"term": label, "status": "missing", "note": "Not in the quote."})
            questions.append(question)
            continue
        status, note = judge(field, value)
        lines.append({"term": label, "status": status, "value": value, "note": note})
        if status == "question":
            questions.append(question)

    report = {
        "provider": quote.get("provider"),
        "country": quote.get("country"),
        "terms": lines,
        "questions_to_send": questions,
        "missing": sum(line["status"] == "missing" for line in lines),
    }
    salary, fx = quote.get("annual_salary_usd"), quote.get("fx_markup_percent")
    if salary is not None and fx is not None:
        report["annual_fx_cost_usd"] = round(salary * fx / 100, 2)
    return report


def to_text(report):
    out = [f"{report['provider'] or 'Provider'} | {report['country'] or 'Country not given'}", ""]
    out += [f"[{line['status'].upper():8}] {line['term']}: {line['note']}" for line in report["terms"]]
    if "annual_fx_cost_usd" in report:
        out += ["", f"FX markup on salary per year: ${report['annual_fx_cost_usd']:,.2f}"]
    if report["questions_to_send"]:
        out += ["", "Questions to send:"] + [f"- {q}" for q in report["questions_to_send"]]
    return "\n".join(out)


def main(argv):
    if len(argv) != 2:
        print("Usage: python quote_checker.py quote.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as handle:
            report = check_quote(json.load(handle))
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(to_text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
