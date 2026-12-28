"""Format DemoProfile + memory snapshot thành HTML card cho Profile Card."""

from __future__ import annotations

import html
from typing import Any

from ._dataclass import DemoProfile

_MAX_RECENT_ITEMS = 30


def _esc(s: Any) -> str:
    return html.escape(str(s), quote=True)


def _short_id(user_id: str) -> str:
    return f"{user_id[:6]}…{user_id[-4:]}" if len(user_id) > 14 else user_id


def _row(label: str, value_html: str) -> str:
    return (
        '<div style="display:flex;justify-content:space-between;gap:8px;'
        'padding:2px 0;font-size:12px;">'
        f'<span style="opacity:.6;">{_esc(label)}</span>'
        f'<span style="text-align:right;">{value_html}</span></div>'
    )


def format_profile_card(
    profile: DemoProfile,
    snapshot: dict[str, Any] | None = None,
    item_titles: dict[str, str] | None = None,
) -> str:
    """Profile card HTML: Segment / Interactions / User ID + Lịch sử mua.

    snapshot=None (blank profile hoặc backend không có memory) -> chỉ phần identity.
    item_titles: map item_id -> title cho mục lịch sử (thiếu -> hiện item_id).
    """
    titles = item_titles or {}
    known = bool(snapshot and snapshot.get("known"))
    n = snapshot.get("n_interactions", 0) if known else 0

    rows = [
        _row("Segment", _esc(profile.segment.capitalize())),
        _row("Interactions", _esc(n)),
    ]
    if profile.user_id:
        rows.append(
            _row(
                "User ID",
                f'<span title="{_esc(profile.user_id)}">{_esc(_short_id(profile.user_id))}</span>',
            )
        )
    else:
        rows.append(_row("User ID", '<span style="opacity:.6;">(none)</span>'))

    parts = ['<div style="font-size:12px;line-height:1.5;">']
    parts.extend(rows)
    parts.append('<hr style="border:none;border-top:1px solid rgba(128,128,128,.35);margin:6px 0;">')

    if not known:
        parts.append('<div style="font-size:12px;opacity:.75;">Lịch sử mua: chưa có (cold start)</div>')
    else:
        parts.append('<div style="font-size:12px;font-weight:600;margin-bottom:2px;">Lịch sử mua</div>')
        recent = (snapshot or {}).get("recent_items") or []
        if recent:
            items_html = []
            for item_id in recent[:_MAX_RECENT_ITEMS]:
                title = titles.get(item_id) or item_id
                items_html.append(
                    '<div style="font-size:12px;padding:1px 0;white-space:nowrap;'
                    'overflow:hidden;text-overflow:ellipsis;" '
                    f'title="{_esc(item_id)}">• {_esc(title)}</div>'
                )
            parts.append(
                '<div style="max-height:140px;overflow-y:auto;">' + "".join(items_html) + "</div>"
            )
            if len(recent) > _MAX_RECENT_ITEMS:
                parts.append(
                    f'<div style="font-size:11px;opacity:.6;">… và {len(recent) - _MAX_RECENT_ITEMS} mục khác</div>'
                )
        else:
            parts.append('<div style="font-size:12px;opacity:.75;">Chưa có mục nào</div>')

        top_cats = (snapshot or {}).get("top_categories") or []
        love = (snapshot or {}).get("love_categories") or []
        hate = (snapshot or {}).get("hate_categories") or []
        pref_bits = []
        if top_cats:
            pref_bits.append("Top: " + ", ".join(top_cats[:5]))
        if love:
            pref_bits.append("Likes: " + ", ".join(love[:5]))
        if hate:
            pref_bits.append("Dislikes: " + ", ".join(hate[:5]))
        if pref_bits:
            parts.append(
                '<div style="font-size:11px;opacity:.65;margin-top:4px;">'
                + _esc(" · ".join(pref_bits))
                + "</div>"
            )

    parts.append("</div>")
    return "".join(parts)
