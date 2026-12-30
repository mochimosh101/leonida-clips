"""One log line per Claude call with its token counts, so the spend per job can be measured from the workflow logs
(2026-12-29: the credit ran out and the shares had to be estimated from call counts).

    resp = client.messages.parse(...)
    log_usage(resp, "visual_qa")

Prints e.g.  claude-usage what=visual_qa model=claude-opus-5-5 in=812 out=640 cache_read=11210 cache_write=0
Never raises: logging must not be able to break a video."""


def log_usage(resp, what: str) -> None:
    try:
        u = getattr(resp, "usage", None)
        if u is None:
            return
        g = lambda k: int(getattr(u, k, 0) or 0)  # noqa: E731
        print(f"claude-usage what={what} model={getattr(resp, 'model', '?')} in={g('input_tokens')} "
              f"out={g('output_tokens')} cache_read={g('cache_read_input_tokens')} "
              f"cache_write={g('cache_creation_input_tokens')}", flush=True)
    except Exception:  # noqa: BLE001
        pass
