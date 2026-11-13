"""Rush mode: one film on several model servers (one per card) through llm.Router."""
import threading
import time

import pytest

from gapcaster import llm
from gapcaster.config import Settings
from test_canary import CLEAN, FakeServer


@pytest.fixture
def two():
    a, b = FakeServer(), FakeServer()
    yield a, b
    a.srv.shutdown()
    b.srv.shutdown()


def router(*servers, bench=0.3, urls=None):
    backs = [llm.OpenAIBackend(u, "qwen", poll=0.02, backoff=0.01, recover_timeout=5.0, log=lambda m: None)
             for u in (urls or [s.url for s in servers])]
    return llm.Router(backs, bench_seconds=bench, log=lambda m: None)


def many(r, n=32, workers=8):
    out = [None] * n

    def go(i):
        out[i] = r.chat(f"line {i}", max_tokens=40)
    ths = [threading.Thread(target=go, args=(i,)) for i in range(n)]
    for k in range(0, n, workers):
        for t in ths[k:k + workers]:
            t.start()
        for t in ths[k:k + workers]:
            t.join()
    return out


def test_calls_are_spread_over_both_servers(two):
    a, b = two
    r = router(a, b)
    assert all(x == CLEAN for x in many(r))
    assert a.requests > 4 and b.requests > 4 and a.requests + b.requests == 32
    d = r.stats.as_dict()
    assert d["calls"] == 32 and [s["calls"] for s in d["servers"]] == [a.requests, b.requests] and d["moved_to_another_server"] == 0


def test_a_broken_server_is_benched_and_its_calls_move(two):
    a, b = two
    a.mode = "bang"
    r = router(a, b, bench=60)
    t = time.time()
    assert all(x == CLEAN for x in many(r))
    assert time.time() - t < 3                      # no waiting for a restart
    d = r.stats.as_dict()
    assert d["servers"][0]["benched"] == 1 and d["moved_to_another_server"] >= 1 and d["server_recoveries"] == 0
    assert a.restarts == 0


def test_an_unreachable_server_is_left_out(two):
    a, b = two
    r = router(urls=["http://127.0.0.1:9/v1", b.url])
    assert all(x == CLEAN for x in many(r, 16))
    assert b.requests == 16


def test_a_server_that_comes_back_gets_a_trial_call_then_its_share(two):
    a, b = two
    a.mode = "bang"
    r = router(a, b, bench=0.3)
    many(r, 8)
    a.mode = "ok"
    time.sleep(0.4)
    before = a.requests
    assert all(x == CLEAN for x in many(r, 24))
    assert a.requests - before > 4                  # back in rotation after one good trial call


def test_when_every_server_is_broken_a_call_waits_for_a_recovery(two):
    a, b = two
    a.mode = b.mode = "bang"
    b.later(0.8, mode="ok")
    r = router(a, b, bench=0.2)
    assert r.chat("line", max_tokens=40) == CLEAN
    assert b.requests >= 1 and r.stats.as_dict()["servers"][1]["calls"] == 1


def test_when_every_server_stays_broken_the_run_stops(two):
    a, b = two
    a.mode = b.mode = "bang"
    backs = [llm.OpenAIBackend(s.url, "qwen", poll=0.02, backoff=0.01, recover_timeout=0.5, log=lambda m: None) for s in (a, b)]
    r = llm.Router(backs, bench_seconds=0.1, log=lambda m: None)
    t = time.time()
    with pytest.raises(llm.LLMServerError):
        r.chat("line", max_tokens=40)
    assert time.time() - t < 3


def test_a_bad_request_is_raised_not_moved(two):
    a, b = two
    r = router(a, b)
    with pytest.raises(Exception):
        r.chat("BAD REQUEST")
    assert r.stats.as_dict()["moved_to_another_server"] == 0


def test_comma_separated_urls_make_a_router(two):
    a, b = two
    m = llm.make(Settings(llm_backend="openai", llm_base_url=f"{a.url},{b.url}"))
    assert isinstance(m, llm.Router) and len(m.backends) == 2 and all(x.failover for x in m.backends)
    assert isinstance(llm.make(Settings(llm_backend="openai", llm_base_url=a.url)), llm.OpenAIBackend)


def test_pinned_router_uses_its_own_server_and_falls_back_while_it_is_broken(two):
    a, b = two
    backs = [llm.OpenAIBackend(s.url, "qwen", poll=0.02, backoff=0.01, recover_timeout=5.0, log=lambda m: None) for s in (a, b)]
    r = llm.Router(backs, bench_seconds=0.3, log=lambda m: None, prefer=0)
    assert all(x == CLEAN for x in many(r, 16))
    assert a.requests == 16 and b.requests == 0            # strictly its own server while healthy
    a.mode = "refuse"                                       # taken offline mid-queue
    assert all(x == CLEAN for x in many(r, 16))
    assert b.requests >= 15
    a.mode = "ok"
    time.sleep(0.4)
    assert all(x == CLEAN for x in many(r, 8))              # one trial call goes home; the rest of that batch waits on b
    before_b = b.requests
    assert all(x == CLEAN for x in many(r, 16))
    assert b.requests == before_b                            # after the trial: strictly home again
