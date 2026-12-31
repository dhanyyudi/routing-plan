"""Address and place search: request bodies, the queue and tables."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from routing_plan.core.geocoding import (  # noqa: E402
    BATCH_ROWS, CATEGORIES, MAX_WAITS, Answers, Place, answered_rows, ask_all, find_address,
    geocode_all, guess_address_columns, join_address, read_places, row_result,
)
from routing_plan.core.nusaroad_client import NusaRoadClient  # noqa: E402
from routing_plan.core.place_renderer import kept_fields  # noqa: E402
from routing_plan.core.valhalla_client import (  # noqa: E402
    ValhallaClient, ValhallaError, _classify_error,
)
from routing_plan.i18n.strings import EN, ID  # noqa: E402

RESULT = {
    "source": "overture", "match": "address", "name": None,
    "label": "Jl. Asia Afrika 65, Braga, Bandung", "lat": -6.921, "lon": 107.61,
    "address": {}, "confidence": "high",
}


def error(kind, retry_after=None):
    return ValhallaError(kind, 429, "message", retry_after=retry_after)


@pytest.fixture
def sent(monkeypatch):
    calls = []

    def fake(self, path, payload):
        calls.append((path, payload))
        return {"results": [], "rows": []}

    monkeypatch.setattr(ValhallaClient, "_do_request", fake)
    return calls


class TestRequests:
    """The API refuses unknown fields, so each body has only its own ones."""

    def test_bodies(self, sent):
        client = NusaRoadClient(authcfg="abc1234", vmm={"plate": "odd"})
        client.geocode("Monas")
        client.geocode("Monas", near=(-6.2, 106.8), limit=1)
        client.reverse_geocode(-6.2, 106.8)
        client.nearby(-6.2, 106.8, category="atm")
        client.nearby(-6.2, 106.8, text="indomaret", radius_m=500, limit=5)
        client.geocode_batch(["Monas", "Braga"])
        assert sent == [
            ("/geocode", {"text": "Monas", "limit": 5}),
            ("/geocode", {"text": "Monas", "limit": 1, "near": {"lat": -6.2, "lon": 106.8}}),
            ("/reverse_geocode", {"lat": -6.2, "lon": 106.8, "limit": 1}),
            ("/nearby", {
                "lat": -6.2, "lon": 106.8, "category": "atm", "radius_m": 1000, "limit": 20,
            }),
            ("/nearby", {
                "lat": -6.2, "lon": 106.8, "text": "indomaret", "radius_m": 500, "limit": 5,
            }),
            ("/geocode_batch", {
                "rows": [{"id": 0, "text": "Monas"}, {"id": 1, "text": "Braga"}], "limit": 1,
            }),
        ]

    def test_only_tables_need_a_key(self, sent):
        client = NusaRoadClient()
        client.geocode("Monas")
        with pytest.raises(ValhallaError) as caught:
            client.geocode_batch(["Monas"])
        assert caught.value.kind == "needs_key"
        assert len(sent) == 1

    def test_geocoder_that_is_down(self):
        body = '{"error": {"code": "geocoder_unavailable", "message": "down"}}'
        assert _classify_error(503, body).kind == "unavailable"


class TestPlaces:
    def test_read(self):
        place = read_places({"results": [RESULT]})[0]
        assert (place.name, place.confidence, place.distance_m) == ("", "high", None)
        assert place.short_name() == "Jl. Asia Afrika 65, Braga"
        assert read_places({}) == []

    @pytest.mark.parametrize("name, label, address, short", [
        ("Alfamart", "Alfamart, Jalan Dalem Kaum, Balong Gede, Bandung",
         "Jalan Dalem Kaum, Balong Gede, Bandung", "Jalan Dalem Kaum, Balong Gede"),
        ("", "Jalan Braga 10, Braga, Bandung", "Jalan Braga 10, Braga, Bandung", "Jalan Braga 10, Braga"),
        ("Monas", "Monas", "Monas", "Monas"),
    ])
    def test_address_without_the_name_of_the_place(self, name, label, address, short):
        place = Place(0, 0, name=name, label=label)
        assert (place.address(), place.short_address()) == (address, short)

    def test_map_outside_indonesia_does_not_stop_the_search(self):
        class Client:
            def geocode(self, text, near=None, limit=5):
                if near:
                    raise error("out_of_coverage")
                return {"results": [RESULT]}

        assert len(find_address(Client(), "Braga", near=(1.3, 103.8))) == 1

    def test_every_category_has_a_name(self):
        for value in CATEGORIES:
            assert f"category_{value}" in ID and f"category_{value}" in EN


class Queue:
    """Records the waits of a queue. ``stop_at`` is the wait that stops it."""

    def __init__(self, stop_at=None):
        self.waits, self.progress, self.stop_at = [], [], stop_at

    def wait(self, seconds):
        self.waits.append(seconds)
        return len(self.waits) != self.stop_at

    def on_progress(self, done, seconds):
        self.progress.append((done, seconds))


class TestAskAll:
    def test_same_question_is_sent_once(self):
        queue, asked = Queue(), []
        answers = ask_all(["a", "b", "a"], lambda q: asked.append(q) or q.upper(),
                          queue.wait, queue.on_progress)
        assert asked == ["a", "b"]
        assert answers.found == {"a": "A", "b": "B"}
        assert queue.progress == [(1, 0), (2, 0)]

    def test_waits_for_the_limit_per_minute(self):
        queue, replies = Queue(), [error("rate_limited", 7), error("rate_limited"), "ok"]

        def ask(_):
            reply = replies.pop(0)
            if isinstance(reply, ValhallaError):
                raise reply
            return reply

        answers = ask_all(["a"], ask, queue.wait, queue.on_progress)
        assert answers.found == {"a": "ok"} and answers.error is None
        assert queue.waits == [0, 7, 60]
        assert queue.progress == [(0, 7), (0, 60), (1, 0)]

    def test_does_not_wait_forever(self):
        queue = Queue()

        def ask(_):
            raise error("rate_limited", 1)

        answers = ask_all(["a"], ask, queue.wait, queue.on_progress)
        assert answers.error.kind == "rate_limited"
        assert queue.waits == [0] + [1] * MAX_WAITS

    def test_quota_keeps_the_answers_so_far(self):
        def ask(question):
            if question == "b":
                raise error("quota")
            return question

        queue = Queue()
        answers = ask_all(["a", "b", "c"], ask, queue.wait, queue.on_progress)
        assert answers.found == {"a": "a"}
        assert answers.error.kind == "quota"

    def test_wrong_question_does_not_stop_the_others(self):
        def ask(question):
            if question == "a":
                raise error("invalid")
            return question

        queue = Queue()
        answers = ask_all(["a", "b"], ask, queue.wait, queue.on_progress)
        assert answers.found["a"].kind == "invalid" and answers.found["b"] == "b"
        assert answers.error is None

    @pytest.mark.parametrize("stop_at,found", [(2, 1), (1, 0)])
    def test_stop(self, stop_at, found):
        queue = Queue(stop_at)
        answers = ask_all(["a", "b"], str, queue.wait, queue.on_progress)
        assert len(answers.found) == found and answers.error is None


class Client:
    """Custom API, or with ``batch=False`` the Free plan."""

    def __init__(self, batch=True, quota=1000):
        self.batch, self.quota, self.sizes, self.singles = batch, quota, [], []

    def geocode_batch(self, texts):
        self.sizes.append(len(texts))
        if not self.batch:
            raise error("plan")
        return [
            {"id": i, "error": {"code": "invalid_geocode", "message": "bad text"}}
            if text == "bad" else {"id": i, "results": [{**RESULT, "label": text}]}
            for i, text in enumerate(texts)
        ]

    def geocode(self, text, near=None, limit=5):
        if len(self.singles) == self.quota:
            raise error("quota")
        self.singles.append((text, limit))
        return {"results": [{**RESULT, "label": text}]}


class TestTables:
    def test_custom_api_sends_batches(self):
        client, queue = Client(), Queue()
        texts = [f"Jalan {n}" for n in range(BATCH_ROWS + 20)] + ["", "bad"]
        answers = geocode_all(client, texts, queue.wait, queue.on_progress)
        assert client.sizes == [BATCH_ROWS, 21] and client.singles == []
        assert answers.found["Jalan 119"][0].label == "Jalan 119"
        assert answers.found["bad"].message == "bad text"
        assert queue.progress == [(100, 0), (121, 0)]
        assert answered_rows(texts, answers) == len(texts)

    def test_free_plan_goes_one_by_one(self):
        client, queue = Client(batch=False), Queue()
        answers = geocode_all(client, ["Braga", "Dago", "Braga"], queue.wait, queue.on_progress)
        assert client.sizes == [2]
        assert client.singles == [("Braga", 1), ("Dago", 1)]
        assert set(answers.found) == {"Braga", "Dago"} and answers.error is None

    def test_quota_in_the_middle(self):
        client, queue = Client(batch=False, quota=2), Queue()
        texts = ["Braga", "", "Dago", "Cibiru", "Lembang"]
        answers = geocode_all(client, texts, queue.wait, queue.on_progress)
        assert answers.error.kind == "quota"
        assert answered_rows(texts, answers) == 3

    def test_stop_in_the_middle(self):
        client, queue = Client(batch=False), Queue(stop_at=3)
        answers = geocode_all(client, ["Braga", "Dago"], queue.wait, queue.on_progress)
        assert list(answers.found) == ["Braga"] and answers.error is None

    def test_row_results(self):
        place = Place(-6.9, 107.6)
        answers = Answers({"Braga": [place], "Xyz": [], "Bad": error("invalid")})
        assert row_result("Braga", answers) == (place, "found")
        assert row_result("Xyz", answers) == (None, "not_found")
        assert row_result("", answers) == (None, "no_address")
        assert row_result("Bad", answers) == (None, "error: message")

    @pytest.mark.parametrize("cells,suffix,expected", [
        (["Jl. Braga ", 12.0, None, " Bandung"], "", "Jl. Braga, 12, Bandung"),
        (["Jl.  Braga,"], "Bandung,", "Jl. Braga, Bandung"),
        ([None, " "], "Bandung", ""),
    ])
    def test_join_address(self, cells, suffix, expected):
        assert join_address(cells, suffix) == expected

    @pytest.mark.parametrize("names,expected", [
        (["id", "Alamat", "Kota"], ["Alamat", "Kota"]),
        (["Alamat Lengkap", "Kota"], ["Alamat Lengkap"]),
        (["a", "b"], []),
    ])
    def test_guess_columns(self, names, expected):
        assert guess_address_columns(names) == expected

    def test_second_run_replaces_the_result_columns(self):
        assert kept_fields(["id", "alamat", "geo_label", "GEO_STATUS"]) == [0, 1]
