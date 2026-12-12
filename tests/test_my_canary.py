from lab.canary import StickyRouter


def test_ramp_only_changes_new_sessions():
    router = StickyRouter()
    existing = next(f"ticket-{n}" for n in range(1000) if 5 <= router.bucket(f"ticket-{n}") < 25)
    incoming = next(f"new-{n}" for n in range(1000) if router.bucket(f"new-{n}") < 25)
    router.set_percent(5)
    assert router.assign(existing) == "stable"
    router.set_percent(25)
    assert router.assign(existing) == "stable"
    assert router.assign(incoming) == "canary"
    router.set_percent(50)
    assert router.assign(existing) == "stable"
    router.end_session(existing)
    assert router.assign(existing) == "canary"


def test_abort_drains_existing_canaries_and_keeps_new_sessions_stable():
    router = StickyRouter()
    router.set_percent(100)
    assert router.assign("z") == router.assign("a") == "canary"
    assert router.abort() == ["a", "z"]
    assert router.canary_percent == 0
    router.set_percent(100)
    assert router.assign("new") == "stable"
    assert router.assign("a") == "canary"
    router.end_session("a")
    assert router.assign("a") == "stable"
    assert router.abort() == ["z"]
