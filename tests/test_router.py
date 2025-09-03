from vrouter.models import Endpoint
from vrouter.router import WeightedEndpointRouter


def test_weighted_pick_and_cooldown():
    endpoints = [
        Endpoint(name="a", base_url="http://a", api_key="x", weight=2, cooldown_seconds=0.01, max_failures=1),
        Endpoint(name="b", base_url="http://b", api_key="x", weight=1, cooldown_seconds=0.01, max_failures=1),
    ]
    router = WeightedEndpointRouter(endpoints)

    picked = [router.pick().name for _ in range(3)]
    assert picked.count("a") >= 2

    router.report_failure("a")
    next_pick = router.pick().name
    assert next_pick == "b"
