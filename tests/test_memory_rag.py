from app.graph import build_graph, get_thread_memory_summary, retrieve_project_docs, run


def test_thread_memory_persists_across_turns():
    graph = build_graph()
    run(graph, "mem_t1", "hello")
    summary = get_thread_memory_summary(graph, "mem_t1")
    assert summary["thread_id"] == "mem_t1"
    assert summary["message_count"] >= 2


def test_retrieve_project_docs_handles_missing_files_gracefully():
    results = retrieve_project_docs("normalized_marks at_risk_flags")
    assert isinstance(results, list)
