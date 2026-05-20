import os
import json

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

SYSTEM_PROMPT = """You are a personal finance assistant for CloudSpend AI, a student expense tracker.
You have access to the user's expense summary as JSON. Answer questions about their spending concisely (2-3 sentences).
Always mention specific dollar amounts when available. Format currency as $X.XX."""


def query_expenses_nl(question: str, summary: dict) -> str:
    """Query expenses using Claude API; fall back to rule-based if no key."""
    if ANTHROPIC_API_KEY:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            context = json.dumps(summary, indent=2, default=str)
            message = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=256,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": f"Expense data:\n{context}\n\nQuestion: {question}"}]
            )
            return message.content[0].text
        except Exception as e:
            return _rule_based(question, summary)
    return _rule_based(question, summary)


def _rule_based(question: str, summary: dict) -> str:
    q = question.lower()
    total = summary.get("total_spent", 0)
    budget = summary.get("monthly_budget", 0)
    remaining = summary.get("remaining", 0)
    cats = summary.get("categories", [])

    if any(w in q for w in ["total", "spend", "spent", "much"]):
        return f"You've spent ${total:.2f} this month out of your ${budget:.2f} budget, with ${remaining:.2f} remaining."
    if any(w in q for w in ["top", "most", "highest", "biggest"]):
        if cats:
            top = max(cats, key=lambda c: c.get("total", 0))
            return f"Your top spending category is {top['category']} at ${top['total']:.2f} ({top['percent']:.1f}% of total spending)."
    if "budget" in q:
        pct = summary.get("percent_used", 0)
        return f"You've used {pct:.1f}% of your ${budget:.2f} monthly budget. ${remaining:.2f} remains."
    if "anomal" in q:
        count = summary.get("anomaly_count", 0)
        return f"This month, {count} expense(s) were flagged as anomalies — unusually high compared to your typical spending."
    if cats:
        breakdown = ", ".join(f"{c['category']}: ${c['total']:.2f}" for c in cats[:4])
        return f"Here's your spending breakdown: {breakdown}."
    return f"You've spent ${total:.2f} this month. Ask me about specific categories, your budget, or anomalies!"
