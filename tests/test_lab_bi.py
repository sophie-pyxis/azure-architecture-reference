"""Check the business intelligence lab and the private access model.

What it does: compares definitions, ages of a copy, leaks of a cache, and roads to private data.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion names the broken rule.

    experiment -> plain numbers -> assert
"""

# The modules under test.
from archlab import lab_bi, private_access


# If two reports agreed by accident, the lab would teach nothing.
def test_three_definitions_give_three_revenues() -> None:
    """Refunds and cancelled sales separate the three numbers."""
    # One number per author.
    numbers = lab_bi.definitions()
    # All of them differ.
    assert len(set(numbers.values())) == 3
    # The one definition is the most careful one.
    assert numbers["semantic_model"] == min(numbers.values())


# A failed refresh must not empty the report and must not pass in silence.
def test_a_failed_refresh_keeps_the_old_answer_and_its_time() -> None:
    """The reader sees the old number together with its age."""
    # One warehouse and one copy.
    copy = lab_bi.Copy(lab_bi.Warehouse(rows=100))
    # The good refresh.
    copy.refresh(minute=0)
    # What the reader saw.
    before = copy.answers["north"]
    # The warehouse goes away.
    copy.warehouse.down = True
    # The schedule does not know that.
    copy.refresh(minute=60)
    # The same number with the same time.
    assert copy.answers["north"] == before
    # The alert has something to count.
    assert copy.failed_refreshes == 1


# The whole choice between the two modes is in these numbers.
def test_the_copy_saves_queries_and_pays_with_age() -> None:
    """24 queries instead of 3,000, and an answer that is three hours old in the worst minute."""
    # One working day.
    day = lab_bi.working_day()
    # Six refreshes that worked, four regions each.
    assert day["copy_queries"] == 24
    # Every click of the two dark hours failed.
    assert (day["direct_queries"], day["direct_errors"]) == (3000, 1000)
    # From the last good refresh to the next one.
    assert day["copy_oldest_minutes"] == 180


# A cache without the role is a way around the permissions.
def test_a_cache_key_without_the_role_shows_foreign_numbers() -> None:
    """Three of four answers belong to somebody else until the role is in the key."""
    # The first manager fills the cache for all.
    assert lab_bi.leaks(role_in_key=False) == 750
    # Each region has its own entry.
    assert lab_bi.leaks(role_in_key=True) == 0


# The endpoint says "approved" and the application still fails.
def test_a_private_endpoint_without_its_name_zone_locks_the_owner_out() -> None:
    """Only the design with the linked zone lets the application in and keeps the stranger out."""
    # Two answers per design.
    result = {row["design"]: (row["application"], row["stranger"]) for row in private_access.compare()}
    # The order of the story: open, locked for all, right.
    assert list(result.values()) == [(True, True), (False, False), (True, False)]
