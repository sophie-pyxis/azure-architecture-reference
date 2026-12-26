"""Prove that the documents say what the code does, in both languages.

What it does: measures again, draws again, reads the documents, and compares them.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion means a stale number, figure, link or fact.

    demo.collect() == docs/results.json == README tables
    build_docs     == docs/img, docs/index.html, docs/pt/index.html
    documents      -> facts, links, sources -> assert
"""

# Lets annotations name types that are defined later.
from __future__ import annotations

# The results are plain JSON.
import json

# Patterns find links, sizes and table rows.
import re

# The tools are scripts, so their folder is added by hand.
import sys

# Paths work the same on all systems.
from pathlib import Path

# The test runner.
import pytest

# Every path starts at the repository.
ROOT = Path(__file__).resolve().parents[1]
# The builder and the dictionary live in this folder.
sys.path.insert(0, str(ROOT / "tools"))
# The documents in English.
DOCS = ROOT / "docs"
# The page in the default language.
README = (ROOT / "README.md").read_text(encoding="utf-8")


# Most facts live in one document each.
def read(name: str) -> str:
    """Return a document as one line, so that a wrapped sentence is still found."""
    # Any white space becomes one space.
    return " ".join((DOCS / name).read_text(encoding="utf-8").split())


# A number that nobody can repeat is only a claim.
def test_the_results_can_be_measured_again() -> None:
    """A new run gives the committed numbers, also over the AWS protocol."""
    # Imported here, so that the tests of facts also run on a copy without the labs.
    from archlab import demo

    # The committed file.
    saved = json.loads((DOCS / "results.json").read_text(encoding="utf-8"))
    # The whole demo takes about two seconds.
    assert demo.collect() == saved


# The README is read more often than the results file.
def test_the_readmes_show_the_measured_numbers() -> None:
    """Every row of both tables stands in both README files."""
    # The same functions that build the page.
    import build_docs

    # The dictionary with the current language.
    import words

    # Each language has its own file.
    for code, name in (("en-GB", "README.md"), ("pt-BR", "README.pt-BR.md")):
        # The file as the reader gets it.
        text = (ROOT / name).read_text(encoding="utf-8")
        # Words and separators of this language.
        with words.language(code):
            # The comparison and the reach of the failures.
            for row in [*build_docs.comparison(), *build_docs.reach()]:
                # The form of a table row in Markdown.
                assert f"| {' | '.join(words.say(cell) for cell in row)} |" in text, (name, row)


# A figure from last month may show a rule that no longer exists.
@pytest.mark.parametrize("code", ["en-GB", "pt-BR"])
# One run per language.
def test_figures_and_page_are_up_to_date(code: str) -> None:
    """Drawing again gives the committed files, and every text has a translation."""
    # The builder of figures and page.
    import build_docs

    # The dictionary with the current language.
    import words

    # The committed files, read before the build writes the figures again.
    before = {file: file.read_text(encoding="utf-8") for file in [*DOCS.rglob("*.svg"), *DOCS.rglob("*.html")]}
    # Everything inside the block uses this language.
    with words.language(code):
        # Every figure and the page, compared as text.
        for file, text in build_docs.build().items():
            # The name helps to find the stale one.
            assert before[file] == text, file.name
    # A half-translated page would confuse more than an English one.
    assert words.missing == []


# A page that needs a server elsewhere stops working when that server does.
def test_the_pages_load_nothing_from_outside() -> None:
    """Links may leave a page; scripts, styles, pictures and fonts may not."""
    # The published pages and the page of the local lab.
    files = [*DOCS.rglob("*.html"), *DOCS.rglob("*.svg"), *(ROOT / "src" / "archlab" / "web").iterdir()]
    # Ways in which a browser loads something.
    loading = re.compile(r"""(?:\ssrc=["']|<link[^>]*href=["']|url\(["']?|@import\s+["'])https?:""")
    # The list names the guilty files.
    assert not [file.name for file in files if loading.search(file.read_text(encoding="utf-8"))]


# A broken link in a study guide ends the study.
def test_links_between_documents_work() -> None:
    """Every relative link leads to a file."""
    # Both README files and all documents.
    for document in [*ROOT.glob("*.md"), *DOCS.rglob("*.md")]:
        # The part in round brackets, without an anchor.
        for target in re.findall(r"\]\(([^)#]+)\)", document.read_text(encoding="utf-8")):
            # Addresses on the web are not checked here, because tests run without a network.
            if not target.startswith("http"):
                # The link starts at the folder of the document.
                assert (document.parent / target).exists(), f"{document.name}: {target}"


# Two languages are a promise for every document, not for the first one only.
def test_every_document_has_a_portuguese_twin() -> None:
    """The first line of both versions leads to the other one."""
    # The pairs start with the README files.
    pairs = [(ROOT / "README.md", ROOT / "README.pt-BR.md")]
    # The folder with the translations.
    twins = DOCS / "pt-BR"
    # Every other document keeps its name and its folder.
    pairs += [(one, twins / one.relative_to(DOCS)) for one in DOCS.rglob("*.md") if twins not in one.parents]
    # At least the README, eight documents and eight records.
    assert len(pairs) >= 17
    # The first line is the switch.
    for english, portuguese in pairs:
        # In the English version the other language is a link.
        assert english.read_text(encoding="utf-8").startswith("**English** | [Português]("), english.name
        # And the other way round.
        assert portuguese.read_text(encoding="utf-8").startswith("[English]("), portuguese.name


# The original said that upgrades are always your work, which two services made wrong.
def test_the_kubernetes_row_names_the_automatic_modes() -> None:
    """AKS Automatic and EKS Auto Mode change who does the upgrades."""
    # The table of service names.
    text = read("aws-azure.md")
    # Both services must be named.
    assert "AKS Automatic" in text and "EKS Auto Mode" in text
    # The old claim is gone.
    assert "Upgrades are still your work on both" not in text


# The original gave one date for a service with two.
def test_the_redis_row_has_both_retirement_dates() -> None:
    """The Enterprise tiers end eighteen months before the others."""
    # Enterprise and Enterprise Flash.
    assert "31 March 2027" in README
    # Basic, Standard and Premium.
    assert "30 September 2028" in README


# The original said "no longer sold", which is not true for everybody.
def test_the_premium_row_names_the_exception() -> None:
    """An active Enterprise Agreement may still renew P capacity."""
    # The one word that a customer with a contract looks for.
    assert "Enterprise Agreement" in README


# The original named the queue services and not the difference that loses messages.
def test_the_queue_row_says_who_creates_the_dead_letters() -> None:
    """Service Bus has them built in; on SQS you create and link them."""
    # The name used by both clouds, in any case.
    assert "dead-letter" in read("aws-azure.md").lower()


# The original asked for private access and did not say how it usually fails.
def test_the_baseline_names_the_private_dns_trap() -> None:
    """A private endpoint without its linked zone answers 403."""
    # The document about the rules for all four.
    text = read("00-baseline.md")
    # The cause and the symptom.
    assert "linked" in text and "403" in text


# The original asked how to delete a customer and never mentioned old versions.
def test_the_data_platform_names_the_retention_of_old_files() -> None:
    """Deleted rows stay in the storage until VACUUM removes the old files."""
    # The first architecture.
    text = read("01-data-platform.md")
    # The command and its default.
    assert "VACUUM" in text and "7 days" in text


# The original asked what happens to the payment and gave no answer.
def test_the_web_application_names_the_key_and_the_outbox() -> None:
    """The two rules that make a repeated message harmless."""
    # The third architecture.
    text = read("03-web-application.md").lower()
    # Both words must be there.
    assert "idempotency key" in text and "outbox" in text


# The original named a tracing service whose libraries are in maintenance mode.
def test_the_observability_row_points_to_opentelemetry() -> None:
    """New code should use OpenTelemetry instead of the X-Ray SDK."""
    # The row about logs and traces.
    assert "OpenTelemetry" in read("aws-azure.md")


# A reader on a phone cannot read twelve pixels.
def test_no_figure_has_text_below_thirteen_pixels() -> None:
    """The smallest text in every figure has at least 13 pixels."""
    # All figures of both languages.
    for figure in (DOCS / "img").rglob("*.svg"):
        # Sizes appear as attributes or in a style.
        sizes = re.findall(r"font-size[=:]\s*[\"']?([\d.]+)", figure.read_text(encoding="utf-8"))
        # A figure without text has nothing to check.
        assert min(map(float, sizes), default=13) >= 13, figure.name


# A source that nobody can open supports nothing.
def test_every_source_has_a_link_a_type_and_no_wiki() -> None:
    """Each row of the references leads to an address outside of any wiki."""
    # The table of sources.
    text = (DOCS / "references.md").read_text(encoding="utf-8")
    # Rows with a source; headers are not sources.
    rows = [line for line in text.splitlines() if line.startswith("| ") and not line.startswith("| Source |")]
    # A document without sources would pass by accident.
    assert len(rows) >= 15
    # Every row has an address.
    assert not [row for row in rows if "](https://" not in row]
    # The rule holds for all documents, in both languages.
    for document in [*ROOT.glob("*.md"), *DOCS.rglob("*.md")]:
        # Any kind of wiki, in any language.
        assert "wiki" not in document.read_text(encoding="utf-8").lower(), document.name
    # Five kinds of source make a real mix.
    for kind in ("Paper", "PhD thesis", "Standard", "Official documentation", "Book"):
        # The word stands in the column of the type.
        assert f"| {kind} |" in text, kind
