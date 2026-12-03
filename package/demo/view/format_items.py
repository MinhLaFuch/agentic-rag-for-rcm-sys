"""Format danh sách DemoItem thành bảng cho UI."""

from __future__ import annotations

from ._dataclass import DemoItem


def format_items(items: list[DemoItem]) -> list[list[str]]:
    """Format danh sách item thành bảng (cột: tên, domain, giá, rating, store)."""
    rows = []
    for item in items:
        price_str = f"${item.price:.2f}" if item.price is not None else "—"
        rating_str = f"{item.average_rating:.1f}" if item.average_rating is not None else "—"
        rows.append([
            item.title,
            item.domain,
            price_str,
            rating_str,
            item.store or "—",
        ])
    return rows


def format_item_images(items: list[DemoItem]) -> list[tuple[str, str | None]]:
    """Format items thành list (image_url, caption) cho gr.Gallery.

    Items không có image_url bị bỏ qua; caption là tiêu đề item.
    Thứ tự giữ nguyên thứ tự items đầu vào (gallery chỉ hiển thị phần có ảnh).
    """
    gallery = []
    for item in items:
        if item.image_url:
            gallery.append((item.image_url, item.title or item.item_id))
    return gallery
