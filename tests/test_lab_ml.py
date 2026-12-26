"""Check the machine learning lab: complete versions only, a way back, and honest limits of a table.

What it does: runs small cases that the experiments do not cover, in memory.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion names the broken rule.

    write -> publish? -> read -> assert
"""

# The module under test.
from archlab import lab_ml

# The fast store.
from archlab.standins import MemoryStore


# The lost machine is the most common failure of a night job.
def test_half_a_version_never_goes_live() -> None:
    """Readers keep the old scores when the new version is incomplete."""
    # One hundred customers are enough.
    night, _ = lab_ml.population(100, 0.0)
    # An empty store.
    table = lab_ml.ScoreTable(MemoryStore())
    # The first version is complete.
    table.write(1, lab_ml.CHAMPION, night)
    # It goes live.
    assert table.publish(1, expected=100)
    # What the readers see now.
    before = table.read()
    # The machine disappears after sixty customers.
    table.write(2, lab_ml.CHAMPION, night, stop_at=60)
    # The check refuses it.
    assert not table.publish(2, expected=100)
    # Nothing changed for the readers.
    assert table.read() == before


# The rule for choosing between table and endpoint must follow from the numbers.
def test_the_table_is_exact_when_nobody_acts_and_worse_when_more_people_act() -> None:
    """Wrong decisions grow with the share of active customers."""
    # Nobody, one, ten and fifty in a hundred.
    wrong = [lab_ml.stale_decisions(share) for share in (0.0, 0.01, 0.1, 0.5)]
    # Without news the table is as good as the endpoint.
    assert wrong[0] == 0
    # Each step is worse than the one before.
    assert wrong == sorted(set(wrong))


# Both designs lose something in an outage, but not the same thing.
def test_an_outage_costs_the_endpoint_answers_and_the_table_freshness() -> None:
    """The endpoint fails for six hours; the table answers with scores up to thirty hours old."""
    # One day with six hours of trouble.
    result = lab_ml.outage(reads_per_hour=10)
    # Six hours of ten reads are missing.
    assert result["reads"] - result["endpoint_answered"] == 60
    # Nobody got an error from the table.
    assert result["table_answered"] == result["reads"]
    # 24 hours between two runs plus the six hours of the outage.
    assert result["table_oldest_hours"] == 30


# A check must be able to see the fault that it is meant for.
def test_counting_rows_does_not_find_a_wrong_model() -> None:
    """The wrong model is complete, so only a comparison with outcomes finds it."""
    # Both checks look at the same model.
    result = lab_ml.bad_model(MemoryStore(), count=1000)
    # The count is satisfied.
    assert result["count_check_accepts"]
    # The outcomes are not: more than one decision in twenty is wrong.
    assert result["wrong_decisions"] > 50
    # The old version is back after one small write.
    assert result["rollback_restores_scores"]
