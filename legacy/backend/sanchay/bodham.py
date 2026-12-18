"""Ask Bodham: plain-language Q&A over records, with linked record refs.

Uses the Anthropic API when ANTHROPIC_API_KEY is set; otherwise a
deterministic template answerer, so the app works with no key at all.
"""

from __future__ import annotations

import re

from sqlalchemy.orm import Session

from sanchay.api.schemas import BodhamAskOut
from sanchay.config import settings
from sanchay.models import Exception_, Forecast, Item, Policy, Proposal


def _find_item(db: Session, question: str) -> Item | None:
    match = re.search(r"PL-?\d+", question, re.IGNORECASE)
    if match:
        item = db.query(Item).filter(Item.pl_number.ilike(f"%{match.group(0)}%")).first()
        if item:
            return item
    words = [w for w in re.split(r"\W+", question.lower()) if len(w) > 3]
    for word in words:
        item = db.query(Item).filter(Item.description.ilike(f"%{word}%")).first()
        if item:
            return item
    return None


def _item_route(item: Item, depot_code: str | None) -> str | None:
    return f"/items/{item.pl_number}/{depot_code}" if depot_code else None


def _template_answer(db: Session, question: str) -> BodhamAskOut:
    item = _find_item(db, question)
    if not item:
        return BodhamAskOut(
            answer="I couldn't match that to an item. Try including a PL number or item description.",
            record_refs=[],
        )

    exceptions = db.query(Exception_).filter_by(item_id=item.id, status="open").all()
    proposals = db.query(Proposal).filter_by(item_id=item.id, status="pending").all()
    # .asc() for the nearest upcoming month — Round 4 R7 stores 12 per item-depot.
    forecasts = db.query(Forecast).filter_by(item_id=item.id).order_by(Forecast.month.asc()).limit(1).all()
    policies = db.query(Policy).filter_by(item_id=item.id).all()

    parts = [f"{item.pl_number} ({item.description}, {item.criticality})."]
    if forecasts:
        f = forecasts[0]
        parts.append(f"Forecast: {f.p50:,.0f}/month (range {f.p10:,.0f}-{f.p90:,.0f}), model {f.model}.")
    if policies:
        p = policies[0]
        parts.append(f"Proposed AAC {p.proposed_aac:,.0f}; reorder point {p.reorder_point:,.0f}.")
    if exceptions:
        parts.append(f"{len(exceptions)} open exception(s), worst {min(e.days_left for e in exceptions):.0f} days of cover.")
    if proposals:
        parts.append(f"{len(proposals)} pending proposal(s): " + ", ".join(f"{p.type} {p.qty:,.0f}" for p in proposals))

    # Every ref routes to the item-detail page for its own item/depot pair, which is
    # where exceptions/proposals/forecasts for that pair are shown.
    default_depot_code = next((r.depot.code for r in (*exceptions, *proposals, *policies, *forecasts)), None)
    refs = [{"type": "item", "id": item.id, "pl_number": item.pl_number, "route": _item_route(item, default_depot_code)}]
    refs += [{"type": "exception", "id": e.id, "route": _item_route(item, e.depot.code)} for e in exceptions]
    refs += [{"type": "proposal", "id": p.id, "route": _item_route(item, p.depot.code)} for p in proposals]
    refs += [{"type": "forecast", "id": f.id, "route": _item_route(item, f.depot.code)} for f in forecasts]

    return BodhamAskOut(answer=" ".join(parts), record_refs=refs)


def answer(db: Session, question: str) -> BodhamAskOut:
    if not settings.anthropic_api_key:
        return _template_answer(db, question)

    try:
        import anthropic

        template = _template_answer(db, question)
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        message = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=300,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Question: {question}\n\nRelevant records (illustrative data): {template.answer}\n\n"
                        "Answer the question in plain language using only these records."
                    ),
                }
            ],
        )
        text = "".join(block.text for block in message.content if hasattr(block, "text"))
        return BodhamAskOut(answer=text or template.answer, record_refs=template.record_refs)
    except Exception:
        return _template_answer(db, question)
