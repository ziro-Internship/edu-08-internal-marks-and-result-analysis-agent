from app.graph import (
    build_graph,
    get_thread_memory_summary,
    retrieve_project_docs,
    run,
    validate_send_args,
    validate_user_input,
)


def test_input_and_send_guardrails():
    ok, _ = validate_user_input("   ")
    assert not ok

    ok_send, _ = validate_send_args({"to": "", "text": "hello"})
    assert not ok_send

    ok_valid, _ = validate_send_args({"to": "Asha", "text": "meeting at 5"})
    assert ok_valid


def test_thread_memory_persists_across_turns():
    graph = build_graph()
    run(graph, "mem_guard_1", "hello")
    summary = get_thread_memory_summary(graph, "mem_guard_1")
    assert summary["thread_id"] == "mem_guard_1"
    assert summary["message_count"] >= 2


def test_retrieve_project_docs_handles_missing_files_gracefully():
    results = retrieve_project_docs("normalized_marks at_risk_flags")
    assert isinstance(results, list)
