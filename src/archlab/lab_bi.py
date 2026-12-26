"""Lab 4, business intelligence: one definition of revenue, and a copy that tells its age.

What it does: answers clicks on a report directly from a warehouse, or from a copy made on a schedule.
Who calls it: demo.py and tests/test_lab_bi.py; the warehouse is SQLite, which comes with Python.
What it returns: one function per experiment, each with plain counts.

    click -> direct: warehouse (always fresh, fails with the warehouse)
        +--> copy:   refresh every hour -> answer + "as of" (survives, but ages)
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# A real SQL engine, so the definitions of revenue are real queries.
import sqlite3

# An answer has several parts that belong together.
from dataclasses import dataclass, field

# The generator gets a fixed seed, so each run gives the same sales.
from random import Random

# The regions double as the limits of what each person may see.
REGIONS = ("north", "south", "east", "west")
# The one definition: money kept, in cents. Refunds are sales with a negative amount.
REVENUE = "SELECT COALESCE(SUM(amount), 0) FROM sales WHERE region = ? AND status <> 'cancelled'"


# Without the time, an old number and a new one look the same.
@dataclass(frozen=True)
class Answer:
    """A number together with the moment it was made."""

    # Money in whole cents, because binary decimals do not add up exactly.
    revenue: int
    # The minute in which the number was calculated.
    as_of: int


# The warehouse counts its own queries, because queries are what we pay for.
class Warehouse:
    """A SQL warehouse with a switch to break it."""

    # The rows are invented here, so no real sale is in the repository.
    def __init__(self, rows: int = 10_000) -> None:
        """Create the table with cancelled sales and refunds in it."""
        # A database in memory disappears with the program.
        self.sql = sqlite3.connect(":memory:")
        # Amounts are whole cents.
        self.sql.execute("CREATE TABLE sales (region TEXT, amount INTEGER, status TEXT)")
        # The same seed gives the same rows on every computer.
        random = Random(11)
        # One row per sale.
        for _ in range(rows):
            # One draw decides the kind of row.
            kind = random.random()
            # Between 5 and 200 units of money, in cents.
            amount = 500 + int(random.random() * 19_500)
            # Four in a hundred are refunds and three are cancelled.
            status = "refund" if kind < 0.04 else "cancelled" if kind < 0.07 else "paid"
            # A refund is stored as negative money, so that a plain sum is right.
            values = (REGIONS[int(random.random() * 4)], -amount if status == "refund" else amount, status)
            # Question marks keep data apart from SQL.
            self.sql.execute("INSERT INTO sales VALUES (?, ?, ?)", values)
        # Every query costs capacity.
        self.queries = 0
        # The switch that the experiment uses.
        self.down = False

    # All designs come through here, so the count is fair.
    def ask(self, sql: str, *values: str) -> int:
        """Run a query that returns one number."""
        # A warehouse that is down answers nobody.
        if self.down:
            # The caller decides whether an old answer is good enough.
            raise ConnectionError("warehouse")
        # Counted only when it runs.
        self.queries += 1
        # Every definition here gives one row with one number.
        return int(self.sql.execute(sql, values).fetchone()[0])


# Experiment 1: three honest people write the same metric.
def definitions() -> dict[str, int]:
    """Return the revenue of the north, in whole units, by three definitions."""
    # All three read the same table.
    warehouse = Warehouse()
    # Each report was right for the question of its author.
    reports = {
        # Sales counts what was sold and forgets what came back.
        "report_sales": "SELECT SUM(amount) FROM sales WHERE region = ? AND status = 'paid'",
        # Finance adds up everything, and so keeps the cancelled ones.
        "report_finance": "SELECT SUM(amount) FROM sales WHERE region = ?",
        # The semantic model is the only place where the rule is written.
        "semantic_model": REVENUE,
    }
    # Whole units are easier to compare than cents.
    return {name: warehouse.ask(sql, "north") // 100 for name, sql in reports.items()}


# Import mode of Power BI, or SPICE in Quick Sight: a copy that is made on a schedule.
@dataclass
class Copy:
    """A copy of the metric for all regions, with the minute it was made."""

    # The source of the copy.
    warehouse: Warehouse
    # Empty until the first refresh.
    answers: dict[str, Answer] = field(default_factory=dict)
    # A failed refresh must be visible, or an old number passes for a new one.
    failed_refreshes: int = 0

    # The schedule calls this, not the reader.
    def refresh(self, minute: int) -> None:
        """Replace the copy; keep the old one when the warehouse is down."""
        # A failure must not empty the report.
        try:
            # Build the new copy completely before it replaces the old one.
            fresh = {region: Answer(self.warehouse.ask(REVENUE, region), minute) for region in REGIONS}
        # The warehouse is down.
        except ConnectionError:
            # The count feeds an alert; the reader still gets the old number with its age.
            self.failed_refreshes += 1
        # Nothing went wrong.
        else:
            # One assignment, so no reader sees half of a refresh.
            self.answers = fresh


# Experiment 2: a working day of eight hours, with the warehouse down for two of them.
def working_day(clicks_per_hour: int = 500) -> dict[str, int]:
    """Return queries, errors and age for a direct report and for a copy."""
    # Separate warehouses, so each design pays for its own queries.
    direct, source = Warehouse(), Warehouse()
    # The copy reads from the second one.
    copy = Copy(source)
    # The results to collect.
    errors, oldest = 0, 0
    # Minute by minute, because age is measured in minutes.
    for minute in range(8 * 60):
        # Down from the start of the third hour to the end of the fourth.
        direct.down = source.down = 120 <= minute < 240
        # One refresh per hour gives eight in the day, the limit of shared capacity in Power BI.
        if minute % 60 == 0:
            # The schedule runs also while the warehouse is down.
            copy.refresh(minute)
        # Clicks are spread evenly over the hour.
        for click in range(clicks_per_hour * minute // 60, clicks_per_hour * (minute + 1) // 60):
            # Each reader looks at a region.
            region = REGIONS[click % 4]
            # The direct design asks the warehouse every time.
            try:
                # Always fresh, when it works.
                direct.ask(REVENUE, region)
            # The reader sees an error page.
            except ConnectionError:
                # One more person without a number.
                errors += 1
            # The copy always answers, and says how old the answer is.
            oldest = max(oldest, minute + 1 - copy.answers[region].as_of)
    # Six numbers for the choice between the two designs.
    return {
        # The same for both designs.
        "clicks": 8 * clicks_per_hour,
        # One query for each click that worked.
        "direct_queries": direct.queries,
        # Four regions in each refresh that worked.
        "copy_queries": source.queries,
        # Two hours of errors.
        "direct_errors": errors,
        # The age that the copy must show to its reader.
        "copy_oldest_minutes": oldest,
        # The number that should raise an alert.
        "copy_failed_refreshes": copy.failed_refreshes,
    }


# Experiment 3: the cache forgets who asked.
def leaks(role_in_key: bool, clicks: int = 1000) -> int:
    """Count answers that show a person the revenue of a region that is not theirs."""
    # Row-level security: each person may see one region only.
    warehouse = Warehouse()
    # Results kept from earlier clicks, with the region they belong to.
    cache: dict[str, tuple[str, int]] = {}
    # The results to collect.
    wrong = 0
    # Four managers take turns on the same visual.
    for click in range(clicks):
        # The region of this manager.
        region = REGIONS[click % 4]
        # The visual is the same for all; the permission is not.
        key = f"revenue/{region}" if role_in_key else "revenue"
        # The first click pays for the query.
        if key not in cache:
            # The warehouse applies the right filter, so the query itself is correct.
            cache[key] = (region, warehouse.ask(REVENUE, region))
        # The leak is in the cache, where nobody checks permissions.
        wrong += cache[key][0] != region
    # Zero is the only acceptable answer.
    return wrong
