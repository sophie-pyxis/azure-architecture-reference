"""Draw every figure and write the interactive page, in English and in Portuguese.

What it does: reads docs/results.json, draws docs/img/, then writes docs/index.html and docs/pt/index.html.
Who calls it: a person, through `python tasks.py docs`; tests call build() to see that nothing is stale.
What it returns: build() returns a dictionary from path to text; main() writes it for both languages.

    docs/results.json -> drawings + tables -+-> say() -> en-GB: docs/index.html,    docs/img/
    maps.json + docs/site/ -> simulator ----+         -> pt-BR: docs/pt/index.html, docs/img/pt/
"""

# Lets annotations name types that are defined later.
from __future__ import annotations

# The results and the map are JSON files.
import json

# Path accepts Windows and Unix paths.
from pathlib import Path

# The language of figures and page.
import words

# All figures of the repository.
from drawings import draw_all, n

# The page template, shared by all repositories of the series.
from page import Page, render

# Every path starts at the repository.
ROOT = Path(__file__).resolve().parents[1]
# The page links back to the code.
REPOSITORY = "https://github.com/sophie-pyxis/azure-architecture-reference"
# The decision records open on GitHub, where Markdown is rendered.
RECORDS = f"{REPOSITORY}/blob/main/docs/adr"
# The article that explains deployment diagrams, in Portuguese.
ARTICLE = "https://dev.to/sophie-pyxis/c4-de-implantacao-desenhe-o-alcance-de-uma-falha-e-a-ordem-da-recuperacao-3k5d"
# Measured by the demo; no number is typed by hand below.
RESULTS = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))

# One row of a table, as text.
type Row = list[str]


# The README and the page show the same table, so it is made in one place.
def comparison() -> list[Row]:
    """Return one row per experiment: architecture, question, refused design, chosen design."""
    # Short names for the four parts of the results.
    data, ml, web, bi = (RESULTS[name] for name in ("data", "ml", "web", "bi"))
    # The crash has four numbers of its own.
    crash = data["crash_and_retry"]
    # The two ways to take the queue away.
    direct, outbox = web["queue_down_direct"], web["queue_down_outbox"]
    # In the order of the documents.
    return [
        # The right answer is part of the question, so that a reader can judge alone.
        ["Data", "Rows after a crash and a retry (right: 2,000)", n(crash["folder_rows_after_retry"]), n(crash["table_rows_after_retry"])],
        # Eight writers start from the same version.
        ["Data", "Commits kept, of 8 at the same moment", n(data["commits_kept_of_8_blind"]), n(data["commits_kept_of_8"])],
        # A person asked to be deleted.
        ["Data", "Stored rows of a deleted customer", n(data["deletion"]["rows_stored_after_delete"]), n(data["deletion"]["rows_stored_after_clean"])],
        # Six hours without scoring.
        ["Models", "Reads answered in a day with a 6 hour outage, of 24,000", n(ml["outage"]["endpoint_answered"]), n(ml["outage"]["table_answered"])],
        # Twenty workers die after the charge.
        ["Web", "Charges for 200 orders when 20 workers die", n(web["crash_new_key"]["charges"]), n(web["crash_same_key"]["charges"])],
        # One order can never be paid.
        ["Web", "Orders paid of 100, one of them poison", n(web["poison_no_limit"]["paid"]), n(web["poison_limit_10"]["paid"])],
        # The queue is away for 60 of 200 orders.
        ["Web", "Orders never paid after a queue outage", n(direct["never_paid"]), n(outbox["never_paid"])],
        # Three zones on both sides; only the database differs.
        ["Web", "Failed requests when a zone is lost, of 6,000", n(web["zones"][1]["failed_zone_1"]), n(web["zones"][2]["failed_zone_1"])],
        # Eight hours with 4,000 clicks.
        ["Reports", "Warehouse queries for 4,000 clicks", n(bi["working_day"]["direct_queries"]), n(bi["working_day"]["copy_queries"])],
        # A cache that ignores the permission.
        ["Reports", "Answers of 1,000 that show another region", n(bi["leaks_of_1000_shared_key"]), n(bi["leaks_of_1000_role_in_key"])],
    ]


# The table behind the simulator.
def reach() -> list[Row]:
    """Return one row per architecture: parts, lost zone, wrong release, wasted starts."""
    # The columns in the order of the header.
    columns = ("parts", "pinned_to_one_zone", "reached_by_zone", "reached_by_wrong_release", "wasted_starts_from_the_top")
    # The name first, then the numbers.
    return [[row["architecture"], *(n(row[column]) for column in columns)] for row in RESULTS["reach"]]


# The table that a reader needs when they change clouds.
def services() -> list[Row]:
    """Return every part of the four maps with its service on three clouds, without repetitions."""
    # The same file that the simulator uses.
    maps = json.loads((ROOT / "src" / "archlab" / "maps.json").read_text(encoding="utf-8"))
    # Identity, names and lake appear in several maps, but once in the table.
    rows = {part["name"] + part["azure"]: part for one in maps.values() for part in one["parts"]}
    # A part that is "any application" has no service to compare.
    return [[p["name"], p["azure"], p["aws"], p["gcp"]] for p in rows.values() if p["azure"] != "any application"]


# The page is mostly content, so the content is one object.
def content() -> Page:
    """Return the texts, numbers and choices of the page, in English."""
    # Short names for the numbers of the first view.
    web, day = RESULTS["web"], RESULTS["bi"]["working_day"]
    # The template puts everything in its place.
    return Page(
        # The name of the repository, in words.
        title="Four architectures that you can break",
        # The problem and the answer.
        lead="A diagram says where the boxes are. It does not say what stops when one goes dark, nor what must come back first. These four labs do: switch a part off, count the damage, repair it in the right order.",
        # The link at the top.
        repo=REPOSITORY,
        # The four islands.
        hero="hero",
        # Four numbers, one per architecture that surprises most.
        numbers=[
            # The most expensive misunderstanding comes first.
            ("0", "requests saved by running the application in three zones while the database stays in one", "zones.py, zone 1 lost for five minutes"),
            # The promise to the customer.
            (f"{web['crash_same_key']['charges']} / 200", f"charges and orders when 20 workers die after charging; a new key per attempt gives {web['crash_new_key']['charges']}", "lab_web.py"),
            # The promise to the report.
            (n(RESULTS["data"]["crash_and_retry"]["table_rows_after_retry"]), f"rows after a crash and a retry, which is right; a plain folder shows {n(RESULTS['data']['crash_and_retry']['folder_rows_after_retry'])}", "lab_data.py, also over the S3 protocol"),
            # The price list of a report.
            (n(day["copy_queries"]), f"warehouse queries for {n(day['clicks'])} clicks, with answers up to {day['copy_oldest_minutes'] // 60} hours old", "lab_bi.py"),
        ],
        # From the whole to the details, one architecture after the other.
        figures=[
            # Where everything runs.
            ("context", "The labs need one computer. Real cloud accounts are refused by code and by a test."),
            # Why the results are believable.
            ("containers", "The same rules run in memory, over the S3 and SQS protocols, and over the Azure Storage protocols."),
            # The first decision.
            ("choose", "Start from the need, not from the service."),
            # The baseline of all four.
            ("00-baseline", "All four architectures use private access. The usual incident is a missing link in the name system."),
            # Architecture 1, the data platform.
            ("01-data-platform", "Data platform: files count only when the log names them."),
            # Architecture 2, machine learning.
            ("02-machine-learning", "Machine learning: publish a table first, and pay for an endpoint when the answer depends on today."),
            # When to change the decision.
            ("stale", "How to know that the table is no longer enough: count the decisions that would change."),
            # Architecture 3, the web application.
            ("03-web-application", "Web application: the order and its message are saved together, and the charge has a key."),
            # The tables of the shop.
            ("outbox", "The outbox is an ordinary table in the same database."),
            # The queue of the shop.
            ("message", "A message that fails too often must leave the queue, or it blocks the others."),
            # The zones of the shop.
            ("zones", "Count the zones of the slowest part to replace, not the zones of the diagram."),
            # Architecture 4, business intelligence.
            ("04-business-intelligence", "Business intelligence: one definition, and a copy that shows its age."),
            # The way back.
            ("repair", "Recovery is an order, not a list."),
        ],
        # Two short files that carry the ideas of the page; the others are explained in the same way.
        code=["src/archlab/zones.py", "src/archlab/topology.py"],
        # Three tables, from results to names.
        results=[
            # The main table, the same as in the README.
            ("Refused design against chosen design, same load and same failure", ["Lab", "Question", "Refused", "Chosen"], comparison()),
            # The numbers behind the simulator.
            ("Reach of a failure: parts that stop, grow old or show a wrong result", ["Architecture", "Parts", "In one zone", "Reached by a lost zone", "Wrong after a bad release", "Wasted starts from the top"], reach()),
            # The names on three clouds.
            ("The same part on three clouds, names checked on 25 and 26 December 2026", ["Part", "Azure", "AWS", "Google Cloud"], services()),
        ],
        # What a reader must not conclude.
        limits=[
            # The largest limit first.
            "Nothing here was deployed. The labs prove rules, not the behaviour of a cloud service.",
            # What an emulator cannot say.
            "Emulators do not show permissions, quotas, latency, throttling or cost. Moto and Azurite document their own differences.",
            # The clock is a model.
            "The zone lab is a model with documented typical times: 30 seconds to stop using a zone, 90 seconds to promote a standby. Your service must be measured.",
            # Service Bus has no emulator that fits the promise.
            "The Service Bus emulator needs Docker, so its rules run only on the stand-in and on SQS and Queue Storage.",
            # The third cloud.
            "Google Cloud appears in the maps only. The pip emulator of Cloud Storage that we tried accepted a write that the real service refuses, so a green test there would prove nothing.",
            # The simulator is a model as well.
            "The simulator has four states and no capacity. A real zone loss also overloads the zones that are left.",
        ],
        # Each decision with its reason and its record.
        decisions=[
            # The form of the repository.
            ("0001", "Labs instead of diagrams.", "A claim that nobody can break is only an opinion.", f"{RECORDS}/0001-labs-instead-of-diagrams.md"),
            # The boundary to the clouds.
            ("0002", "Two ports and local emulators.", "The rules stay the same, and no account is in reach.", f"{RECORDS}/0002-ports-and-local-emulators.md"),
            # Architecture 1, the data platform.
            ("0003", "A table log with a conditional write.", "One small write decides, on every cloud.", f"{RECORDS}/0003-table-log-with-conditional-write.md"),
            # Architecture 2, machine learning.
            ("0004", "Score in batch first.", "A table answers during an outage; an endpoint does not.", f"{RECORDS}/0004-score-in-batch-first.md"),
            # Architecture 3, the web application.
            ("0005", "Outbox, key and limit of deliveries.", "Three small rules replace a transaction across services.", f"{RECORDS}/0005-outbox-key-and-delivery-limit.md"),
            # The zones of architecture 3.
            ("0006", "The standby comes before more zones for the application.", "The part that is slowest to replace sets the length of the outage.", f"{RECORDS}/0006-standby-before-more-zones.md"),
            # Architecture 4, business intelligence.
            ("0007", "One definition and a copy with its age.", "Readers trust an old number when they can see that it is old.", f"{RECORDS}/0007-one-definition-and-a-dated-copy.md"),
            # The third cloud.
            ("0008", "Google Cloud in the maps, not in the tests.", "An emulator that accepts everything gives false evidence.", f"{RECORDS}/0008-google-cloud-in-the-maps-only.md"),
        ],
        # An invitation, not a label.
        simulator_title="Switch a part off",
        # One figure from the article, because it shows the trap of this page.
        pictures=[
            # The words in the picture are Portuguese.
            ("img/dev/deployment.png", "Deployment diagram from the article: two healthy regions receive their configuration from one shared publisher, so one mistake reaches both. The words in the picture are in Portuguese.", ARTICLE)
        ],
    )


# The simulator needs the map and the words of the current language.
def simulator_data() -> str:
    """Return the map and the visible names as compact JSON."""
    # The same file that Python reads.
    maps = json.loads((ROOT / "src" / "archlab" / "maps.json").read_text(encoding="utf-8"))
    # Every part of every architecture.
    parts = [part for one in maps.values() for part in one["parts"]]
    # Names of architectures and parts, roles, and the services that are ordinary words.
    texts = [*maps, *(part[field] for part in parts for field in ("name", "role", "azure", "aws", "gcp"))]
    # A service name is a proper name, so only the ordinary words go through the dictionary.
    proper = {part[cloud] for part in parts for cloud in ("azure", "aws", "gcp")} - {"any application"}
    # English to the current language.
    labels = {text: text if text in proper else words.say(text) for text in texts}
    # Compact JSON keeps the page small.
    return json.dumps({"maps": maps, "labels": labels}, separators=(",", ":"), ensure_ascii=False)


# Called once per language.
def build() -> dict[Path, str]:
    """Return the text of every figure and page in the current language."""
    # Drawing also checks: a crossing stops the build, in both languages.
    files = {words.figures_folder() / f"{name}.svg": text for name, text in draw_all(RESULTS).items()}
    # The page includes the figures from the disk, so they are written first.
    for file, text in files.items():
        # The folder of the second language may be new.
        file.parent.mkdir(parents=True, exist_ok=True)
        # The same line ends on every system.
        file.write_text(text, encoding="utf-8", newline="\n")
    # The mark is in simulator.html.
    page = render(content()).replace("@MAPS@", simulator_data())
    # The page belongs to the same set of files.
    return files | {words.page_file(): page}


# Writes the files; the result is committed, so GitHub can show it.
def main() -> None:
    """Write figures and page in both languages, and list what has no translation."""
    # English first, because its page opens first.
    for code in words.LANGUAGES:
        # Everything inside the block uses this language.
        with words.language(code):
            # Figures were written already; the page is new here.
            for file, text in build().items():
                # The folder of the Portuguese page may be new.
                file.parent.mkdir(parents=True, exist_ok=True)
                # The same line ends on every system.
                file.write_text(text, encoding="utf-8", newline="\n")
    # An empty dictionary means that both languages are complete.
    print(json.dumps(dict.fromkeys(words.missing, ""), indent=2, ensure_ascii=False))


# Runs only as a script, never on import.
if __name__ == "__main__":
    # The only statement with an effect.
    main()
