"""
Demo UI với Gradio cho hệ gợi ý sản phẩm bằng LLM agent.

Cách chạy:
    PYTHONPATH=. python scripts/demo/run_demo.py --domain Video_Games  # Chế độ thật
"""

from __future__ import annotations

import argparse
import sys
import time
import uuid
from typing import Any

try:
    import gradio as gr
except ImportError:
    print("ERROR: gradio not installed")
    print("Please install with: pip install gradio")
    sys.exit(1)

from package.config import get_data_paths, get_domains, load_config, resolve_dataset_tag
from package.inference import get_inference_limits
from package.demo import (
    DemoProfile,
    DemoRequest,
    LiveBackend,
    format_items,
    format_item_images,
    format_memory,
    format_trace,
    status_badge,
    sample_requests,
)
from package.utils import ensure_utf8_stdout

AGENT_MODE = "planner"  # UI cố định Planner (LLM); Type1 vẫn còn trong backend


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Demo UI for LLM agent recommender system")
    ap.add_argument("--domain", action="append",
                    help="Domain của bundle dữ liệu (lặp lại). Mặc định: tất cả -> 'multi_domain'; "
                         "1 domain -> bundle tên domain; tập con khác bị từ chối.")
    ap.add_argument("--host", default="127.0.0.1", help="Host to run server (default: 127.0.0.1)")
    ap.add_argument("--port", type=int, default=7860, help="Port to run server (default: 7860)")
    args = ap.parse_args()
    # eval_on / corpus flags / inference mode đọc từ configs/agent/demo.yaml + inference.yaml
    demo_cfg = load_config("agent/demo")["demo"]
    args.eval_on = str(demo_cfg["eval_on"])
    args.use_prebuilt = bool(demo_cfg["use_prebuilt_corpus"])
    args.allow_missing_corpus_sources = bool(demo_cfg["allow_missing_corpus_sources"])
    args.inference_mode = get_inference_limits().mode
    return args


def build_ui(
    backend: LiveBackend,
    profiles: list[DemoProfile] | None = None,
    default_inference_mode: str = "llm",
) -> gr.Blocks:
    """Build Gradio UI."""

    # Prepare profile choices
    if profiles is None:
        profiles = []
    profile_choices = [(p.label, p.profile_id) for p in profiles]
    default_profile_id = profiles[0].profile_id if profiles else "blank"

    # --- Main container ---
    with gr.Blocks(title="Demo LLM Agent Recommender System") as demo:
        with gr.Sidebar("Settings", open=True):
            profile_dropdown = gr.Dropdown(
                label="Profile",
                choices=profile_choices,
                value=default_profile_id,
                interactive=True,
            )
            profile_card = gr.HTML()
            memory_toggle = gr.Checkbox(
                label="Memory",
                info="Agent can read profile memory",
                value=False,
            )
            multiturn_toggle = gr.Checkbox(
                label="Multi-turn",
                info="Planner remembers this conversation",
                value=True,
            )
            reflect_toggle = gr.Checkbox(
                label="Reflect",
                info="Fix plan on error",
                value=False,
            )
            inference_radio = gr.Radio(
                choices=[("LLM", "llm"), ("Template", "template")],
                value=default_inference_mode,
                label="Inference",
            )

        with gr.Column():
            gr.Markdown("# Demo LLM Agent Recommender System")

            # --- Input ---
            request_input = gr.Textbox(
                label="Request",
                placeholder="e.g., Recommend 5 products similar to Video_Games::B00...",
                lines=3,
            )
            with gr.Row():
                submit_btn = gr.Button("Submit", variant="primary", scale=4)
                new_conversation_btn = gr.Button("New conversation", scale=1)
            with gr.Accordion("Sample requests", open=False):
                for kind, text in sample_requests("vi").items():
                    gr.Button(
                        f"{kind}",
                        size="sm",
                    ).click(
                        lambda t=text: t,
                        outputs=request_input,
                    )

            # --- Results (tabs) ---
            with gr.Tabs():
                with gr.TabItem("Response"):
                    with gr.Row():
                        status_output = gr.Markdown(label="Status")
                    with gr.Row():
                        text_output = gr.Markdown(label="Response")
                    with gr.Row():
                        items_table = gr.Dataframe(
                            label="Recommended items",
                            headers=["Name", "Domain", "Price", "Rating", "Store"],
                            datatype=["str", "str", "str", "str", "str"],
                        )
                        items_gallery = gr.Gallery(
                            label="Item images",
                            columns=5,
                            height="auto",
                            object_fit="contain",
                        )

                with gr.TabItem("Memory"):
                    memory_output = gr.Markdown(label="Memory")

                with gr.TabItem("Trace"):
                    with gr.Accordion("Execution trace (plan JSON, step logs, usage)", open=True):
                        trace_output = gr.Markdown(label="Trace")

                with gr.TabItem("History"):
                    with gr.Row():
                        clear_history_btn = gr.Button("Clear history", size="sm")
                    turn_history = gr.Dataframe(
                        label="Turn history",
                        headers=["Turn", "Profile", "Memory", "MemoryTool called?", "Tool sequence", "Status", "#Items"],
                        datatype=["number", "str", "str", "str", "str", "str", "number"],
                        row_count=5,
                        column_count=7,
                    )
            turn_history_state = gr.State(value=[])  # Store history as list of dicts
            session_key_state = gr.State(value=uuid.uuid4().hex[:12])  # conversation id for multi-turn

        # --- Event handlers ---
        def _profile_card_md(profile_id: str) -> str:
            get_card = getattr(backend, "get_profile_card", None)
            if get_card is not None:
                try:
                    return get_card(profile_id)
                except Exception:
                    pass
            profile = next((p for p in profiles if p.profile_id == profile_id), None)
            if profile:
                uid = (
                    f'<span title="{profile.user_id}">{profile.user_id[:6]}…{profile.user_id[-4:]}</span>'
                    if profile.user_id and len(profile.user_id) > 14
                    else (profile.user_id or "(none)")
                )
                return (
                    '<div style="font-size:12px;line-height:1.5;">'
                    f'<div style="display:flex;justify-content:space-between;"><span style="opacity:.6;">Segment</span><span>{profile.segment.capitalize()}</span></div>'
                    f'<div style="display:flex;justify-content:space-between;"><span style="opacity:.6;">User ID</span><span>{uid}</span></div>'
                    f'<div style="font-size:11px;opacity:.6;margin-top:4px;">{profile.description}</div>'
                    "</div>"
                )
            return "Profile not found"

        def on_profile_change(profile_id: str) -> str:
            """Chỉ tải profile card (chậm) — spinner giới hạn trong card."""
            return _profile_card_md(profile_id)

        def on_profile_reset(
            history: list,
            session_key: str,
        ) -> tuple[str, str, list, list, str, str, list, str]:
            """Đổi user = context mới: xóa kết quả ngay, tách khỏi bước tải card."""
            return "", "", [], [], "", "No memory data", [], uuid.uuid4().hex[:12]

        def on_clear_history() -> tuple[list, str]:
            """Clear turn history and start a fresh conversation (new session key)."""
            return [], uuid.uuid4().hex[:12]

        def on_submit(
            profile_id: str,
            request_text: str,
            use_memory: bool,
            multiturn: bool,
            reflect: bool,
            inference_mode: str,
            history: list,
            session_key: str,
        ) -> tuple[str, str, list[list[str]], list[tuple[str, str | None]], str, str, list]:
            """Handle submit button click."""
            if not request_text.strip():
                return (
                    "⚠️ Please enter a request.",
                    "",
                    [],
                    [],
                    "",
                    "No memory data",
                    history,
                )

            # Get user_id from profile
            profile = next((p for p in profiles if p.profile_id == profile_id), None)
            user_id = profile.user_id if profile else None

            demo_request = DemoRequest(
                user_id=user_id,
                text=request_text.strip(),
                reflect_rounds=int(reflect),
                use_memory=use_memory,
                mode=AGENT_MODE,
                inference_mode=inference_mode,
                profile_id=profile_id,
                session_key=session_key if multiturn else None,
            )

            result = backend.respond(demo_request)

            # Format status
            status_md = f"### {status_badge(result.status)}"
            if result.error:
                status_md += f"\n\n*{result.error}*"

            # Thêm badge cho inference composer và fallback
            if result.trace and result.trace.inference:
                composer = result.trace.inference.get("composer", "unknown")
                fallback = result.trace.inference.get("fallback_reason")
                status_md += f"\n\n**Inference:** {composer}"
                if fallback:
                    status_md += f" (fallback: {fallback})"
            if result.session_turns is not None:
                status_md += f"\n\n**Conversation turn:** {result.session_turns}"

            # Format items
            items_rows = format_items(result.items)
            items_images = format_item_images(result.items)

            # Format trace
            trace_md = format_trace(result.trace) if result.trace else "No execution trace"

            # Format memory
            memory_md = format_memory(result.memory) if result.memory else "No memory data"

            # Update turn history
            tool_sequence = " → ".join([s.get("tool", "?") for s in result.trace.steps]) if result.trace else ""
            memory_called = "✓" if (result.memory and result.memory.called) else "✗"
            new_row = [
                len(history) + 1,
                profile.label if profile else profile_id,
                "ON" if use_memory else "OFF",
                memory_called,
                tool_sequence,
                result.status,
                len(result.items),
            ]
            updated_history = history + [new_row]

            return status_md, result.text, items_rows, items_images, trace_md, memory_md, updated_history

        profile_dropdown.change(
            fn=on_profile_reset,
            inputs=[turn_history_state, session_key_state],
            outputs=[
                status_output, text_output, items_table, items_gallery,
                trace_output, memory_output, turn_history_state, session_key_state,
            ],
            show_progress="hidden",
        )
        profile_dropdown.change(
            fn=on_profile_change,
            inputs=[profile_dropdown],
            outputs=[profile_card],
            show_progress_on=[profile_card],
        )
        demo.load(
            fn=on_profile_change,
            inputs=[profile_dropdown],
            outputs=[profile_card],
            show_progress_on=[profile_card],
        )

        clear_history_btn.click(
            fn=on_clear_history,
            inputs=[],
            outputs=[turn_history_state, session_key_state],
        )

        new_conversation_btn.click(
            fn=on_clear_history,
            inputs=[],
            outputs=[turn_history_state, session_key_state],
        )

        submit_btn.click(
            fn=on_submit,
            inputs=[profile_dropdown, request_input, memory_toggle, multiturn_toggle, reflect_toggle, inference_radio, turn_history_state, session_key_state],
            outputs=[status_output, text_output, items_table, items_gallery, trace_output, memory_output, turn_history_state],
        )

        # Sync turn_history_state to turn_history display
        turn_history_state.change(
            fn=lambda x: x,
            inputs=[turn_history_state],
            outputs=[turn_history],
        )

    return demo


def main() -> None:
    ensure_utf8_stdout()
    args = parse_args()

    print("=" * 60)
    print("Demo UI cho He Goi Y San Pham LLM Agent")
    print("=" * 60)

    start_time = time.time()

    print("Mode: LIVE (LiveBackend)")
    print(f"Dataset tag: {resolve_dataset_tag(args.domain)}")
    print(f"Domain: {args.domain or '(all)'}")
    print(f"Eval-on: {args.eval_on}")

    print("Initializing LiveBackend...")
    backend = LiveBackend(
        domain=args.domain,
        eval_on=args.eval_on,
        use_prebuilt=args.use_prebuilt,
        allow_missing_corpus_sources=args.allow_missing_corpus_sources,
    )
    try:
        backend.initialize()
    except Exception as exc:
        print("\n" + "=" * 60)
        print("ERROR: LIVEBACKEND INITIALIZATION FAILED")
        print("=" * 60)
        print(f"Reason: {type(exc).__name__}: {exc}")
        print("\nSuggestion:")
        print("  - Check data has been processed (resource/...)")
        print("  - Check tag and domain")
        print("  - Check LLM_API_KEY environment variable")
        sys.exit(1)

    print("Getting profiles...")
    profiles = backend.get_profiles()

    init_elapsed = time.time() - start_time
    print(f"\nStartup time: {init_elapsed:.1f}s")

    print("\nBuilding Gradio UI...")
    demo = build_ui(backend, profiles, default_inference_mode=args.inference_mode)

    print(f"\nStarting server at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop.")
    print("=" * 60)

    demo.launch(
        server_name=args.host,
        server_port=args.port,
        share=False,  # Không share ra Internet
        show_error=True,
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nĐã dừng demo.")
        sys.exit(0)
