"""Address and place search with NusaRoad.

The requests are in ``core/nusaroad_client.py``. This module reads the
answers, and sends many questions one after the other within the limits of
the plan.
"""

from dataclasses import dataclass, field

from .valhalla_client import ValhallaError

# The API refuses a text outside these lengths.
MIN_TEXT = 3
MAX_TEXT = 200
BATCH_ROWS = 100
# Without a Retry-After header, wait for the next minute.
DEFAULT_WAIT_S = 60
MAX_WAITS = 5

CONFIDENCES = ("high", "medium", "low")

# Names of columns, in lower case with "_" for a space.
WHOLE_ADDRESS = {"alamat_lengkap", "full_address", "complete_address"}
ADDRESS_PARTS = {
    "alamat", "address", "jalan", "street", "nama_jalan", "nomor_rumah", "house_number",
    "kelurahan", "desa", "kecamatan", "kabupaten", "kota", "kab_kota", "city", "district",
    "provinsi", "province", "kode_pos", "postcode", "postal_code",
}

# The types of place that ``/nearby`` knows, in the order of the window.
CATEGORIES = (
    "minimarket", "supermarket", "market", "mall", "laundry",
    "restaurant", "cafe", "kos", "hotel",
    "school", "university", "hospital", "clinic", "pharmacy",
    "bank", "atm", "mosque", "church",
    "fuel", "parking", "bus_stop", "station", "police", "park",
)

ATTRIBUTION = (
    "© OpenStreetMap contributors (ODbL), https://www.openstreetmap.org/copyright",
    "Overture Maps Foundation, https://docs.overturemaps.org/attribution/",
)

# An error of one question. Any other error stops the whole queue, because the
# next question would get the same one.
ROW_ERRORS = frozenset({"invalid", "out_of_coverage"})


@dataclass
class Place:
    lat: float
    lon: float
    name: str = ""
    label: str = ""
    match: str = ""
    confidence: str = ""
    distance_m: int | None = None
    source: str = ""

    def short_name(self):
        """The name of the place, or the start of its address."""
        return self.name or self.short_address()

    def address(self):
        """The label without the name of the place, when there is more than the name."""
        start = f"{self.name}, "
        return self.label[len(start):] if self.name and self.label.startswith(start) else self.label

    def short_address(self):
        """The start of the address, also for a place with a name. A point next
        to a shop is not that shop, but it is in that street."""
        return ", ".join(self.address().split(", ")[:2])


@dataclass
class Answers:
    """``found`` has the answer to each question: a list of places, or the
    ``ValhallaError`` of that question. A question without an entry was not
    sent. ``error`` tells why the queue stopped early, when it was an error."""

    found: dict = field(default_factory=dict)
    error: ValhallaError | None = None


def read_places(response):
    return [
        Place(
            lat=item["lat"], lon=item["lon"], name=item.get("name") or "",
            label=item.get("label") or "", match=item.get("match") or "",
            confidence=item.get("confidence") or "", distance_m=item.get("distance_m"),
            source=item.get("source") or "",
        )
        for item in response.get("results") or []
    ]


def find_address(client, text, near=None, limit=5):
    """Places for ``text``, the best first. ``near`` is ``(lat, lon)``."""
    try:
        return read_places(client.geocode(text, near=near, limit=limit))
    except ValhallaError as error:
        # The map can show a place outside Indonesia. The address itself can still be in it.
        if near is None or error.kind != "out_of_coverage":
            raise
    return read_places(client.geocode(text, limit=limit))


def address_at(client, point):
    """Places at ``(lat, lon)``, the closest first."""
    return read_places(client.reverse_geocode(*point))


def is_valid_text(text):
    return MIN_TEXT <= len(text) <= MAX_TEXT


def guess_address_columns(names):
    """The columns that together make the address, in the order of the table."""
    clean = {name: name.strip().lower().replace(" ", "_") for name in names}
    whole = [name for name in names if clean[name] in WHOLE_ADDRESS]
    return whole[:1] or [name for name in names if clean[name] in ADDRESS_PARTS]


def join_address(parts, suffix=""):
    """One address from the cells of a row. ``suffix``, such as a city, comes
    after each address. It is not an address by itself."""
    texts = [" ".join(_cell_text(part).split()).strip(" ,") for part in parts]
    if not any(texts):
        return ""
    return ", ".join(filter(None, (*texts, suffix.strip(" ,"))))


def _cell_text(value):
    # A spreadsheet gives the house number 12 as 12.0.
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return "" if value is None else str(value)


def ask_all(questions, ask, wait, on_progress):
    """Send ``ask(question)`` for each different question.

    ``wait(seconds)`` returns False when the user stops the work.
    ``on_progress(done, seconds)`` gets the number of answers, and how long the
    queue now waits for the limit per minute (0 when it does not wait).
    """
    answers = Answers()
    for question in dict.fromkeys(questions):
        if not _ask_one(question, ask, wait, on_progress, answers):
            break
        on_progress(len(answers.found), 0)
    return answers


def _ask_one(question, ask, wait, on_progress, answers):
    """Return False when the queue must stop."""
    if not wait(0):
        return False
    waits = 0
    while True:
        try:
            answers.found[question] = ask(question)
            return True
        except ValhallaError as error:
            if error.kind in ROW_ERRORS:
                answers.found[question] = error
                return True
            if error.kind != "rate_limited" or waits == MAX_WAITS:
                answers.error = error
                return False
            seconds = error.retry_after or DEFAULT_WAIT_S
        waits += 1
        on_progress(len(answers.found), seconds)
        if not wait(seconds):
            return False


def geocode_all(client, texts, wait, on_progress):
    """Find each address of a table.

    Custom API takes 100 addresses in one request. The Free plan refuses such
    a request without using quota, and then the addresses go one by one.
    """
    texts = list(dict.fromkeys(text for text in texts if is_valid_text(text)))
    done = Answers()
    chunks = [tuple(texts[i:i + BATCH_ROWS]) for i in range(0, len(texts), BATCH_ROWS)]
    if len(texts) > 1:
        batch = ask_all(
            chunks, client.geocode_batch, wait,
            lambda n, seconds: on_progress(min(n * BATCH_ROWS, len(texts)), seconds),
        )
        for chunk, rows in batch.found.items():
            # A request that the server refused as a whole has no rows. Its
            # addresses go one by one below.
            if not isinstance(rows, ValhallaError):
                done.found.update(zip(chunk, (_read_row(row) for row in rows)))
        if batch.error and batch.error.kind != "plan":
            done.error = batch.error
            return done
    left = [text for text in texts if text not in done.found]
    before = len(done.found)
    single = ask_all(
        left, lambda text: read_places(client.geocode(text, limit=1)), wait,
        lambda n, seconds: on_progress(before + n, seconds),
    )
    done.found.update(single.found)
    done.error = single.error
    return done


def _read_row(row):
    error = row.get("error")
    if error:
        return ValhallaError("invalid", error.get("code"), error.get("message", ""))
    return read_places(row)


def row_result(text, answers):
    """``(place or None, status)`` for one row of the table."""
    if not is_valid_text(text):
        return None, "no_address"
    found = answers.found[text]
    if isinstance(found, ValhallaError):
        return None, f"error: {found.message}"
    return (found[0], "found") if found else (None, "not_found")


def answered_rows(texts, answers):
    """How many rows from the start have an answer. A row without a usable
    address needs none."""
    for index, text in enumerate(texts):
        if is_valid_text(text) and text not in answers.found:
            return index
    return len(texts)
