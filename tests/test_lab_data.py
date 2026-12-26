"""Check the data platform lab: complete days, no lost commit, and a deletion that really deletes.

What it does: runs small cases that the experiments do not cover, in memory.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion names the broken rule.

    append / commit / forget / clean -> rows and files -> assert
"""

# The test runner.
import pytest

# The module under test.
from archlab import lab_data

# The fast store.
from archlab.standins import MemoryStore


# The numbers of the README come from here.
def test_a_store_without_the_condition_loses_seven_commits() -> None:
    """Without the conditional write the last of eight writers wins and nobody sees an error."""
    # Only one entry is left, and all eight writers were told "done".
    assert lab_data.writers(lab_data.BlindStore(MemoryStore())) == 1


# A deletion request ends in the storage, not in the report.
def test_a_deleted_customer_stays_in_old_files_until_the_clean_up() -> None:
    """Zero visible rows is not yet zero stored rows."""
    # Twenty before, none visible, twenty stored, none stored.
    assert list(lab_data.deletion(MemoryStore()).values()) == [20, 0, 20, 0]


# Reading the past is the gain that the clean-up destroys.
def test_an_old_version_can_be_read_until_the_clean_up() -> None:
    """Time travel works before clean() and fails after it."""
    # One day of sales.
    table = lab_data.Table(MemoryStore(), "t")
    # This becomes version 0.
    table.append(lab_data.sales(0, 100), "monday")
    # This becomes version 1.
    table.forget(7, "request")
    # The past is complete.
    assert len(table.rows(version=0)) == 100
    # The present has two rows less.
    assert len(table.rows()) == 98
    # The files of version 0 leave.
    table.clean()
    # The past is gone.
    with pytest.raises(KeyError):
        # The log still names the files, but they are not there.
        table.rows(version=0)


# A rewrite made from old rows would bring back or lose data.
def test_a_rewrite_that_lost_the_race_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """A deletion fails loudly when somebody wrote after it read."""
    # One empty table.
    table = lab_data.Table(MemoryStore(), "t")
    # This becomes version 0.
    table.append(lab_data.sales(0, 100), "monday")
    # The real function, kept for the call inside the trap.
    real = lab_data.write_parts

    # Another writer arrives while the deletion writes its files.
    def interrupted(store: MemoryStore, folder: str, rows: list[lab_data.Row]) -> list[str]:
        """Commit a day of somebody else, then go on."""
        # Only once, or the inner append would call this again.
        monkeypatch.setattr(lab_data, "write_parts", real)
        # Version 1 belongs to the other writer.
        table.append(lab_data.sales(100, 100), "tuesday")
        # The deletion continues with old knowledge.
        return real(store, folder, rows)

    # Set the trap.
    monkeypatch.setattr(lab_data, "write_parts", interrupted)
    # A clear error, so that the caller starts again.
    with pytest.raises(lab_data.Conflict):
        # Reads version 0, commits too late.
        table.forget(7, "request")
    # The day of the other writer is complete.
    assert len(table.rows()) == 200


# Two schedulers may start the same job at the same time.
def test_the_same_job_twice_at_the_same_time_counts_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """A lost race against the same job ends without a second copy."""
    # One table, used by two machines.
    table = lab_data.Table(MemoryStore(), "t")
    # Machine A has written its files and is about to commit.
    plan = table.prepare(lab_data.sales(0, 100), "monday")
    # The real method, for the call inside the trap.
    real = table.commit

    # Machine A commits at the moment when machine B tries to.
    def beaten(other: lab_data.Plan) -> bool:
        """Let the other machine win first."""
        # Only once, or the loop would never end.
        monkeypatch.setattr(table, "commit", real)
        # A is first.
        real(plan)
        # B asks for the same version and gets the honest answer.
        return real(other)

    # Set the trap.
    monkeypatch.setattr(table, "commit", beaten)
    # B loses one race and notices that the winner did the same work.
    assert table.append(lab_data.sales(0, 100), "monday") == 1
    # One hundred rows, not two hundred.
    assert len(table.rows()) == 100
