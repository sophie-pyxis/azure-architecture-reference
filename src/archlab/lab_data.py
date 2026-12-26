"""Lab 1, data platform: a table on plain files that is never half written.

What it does: keeps a small lakehouse table (data files plus a numbered log) on any object store.
Who calls it: demo.py and tests/test_lab_data.py; on Azure this is Delta Lake on ADLS Gen2.
What it returns: `Table` for the design we want, `Folder` for the design it replaces.

    append -> write data files -> put_if_absent(log/3.json) -> visible at once
                    |                      |
                 crash: nobody sees     taken: read again, try log/4.json
"""

# Keeps the type hints as text, so they cost nothing when the program starts.
from __future__ import annotations

# One JSON text per line is easy to read in a lab; real tables use Parquet.
import json

# A plan must not change between the reading of a version and the commit.
from dataclasses import dataclass

# The lab knows the port, never the cloud behind it.
from archlab.ports import ObjectStore

# A row is a small dictionary, for example {"sale": 7, "customer": 3}.
type Row = dict[str, int]


# The experiment raises this in the middle of a job, as a lost machine would.
class Crash(RuntimeError):
    """The machine that ran the job disappeared."""


# A rewrite that lost the race must read the new rows before it tries again.
class Conflict(RuntimeError):
    """Another writer changed the table after this plan was made."""


# Everything that a commit needs, prepared before anybody can see it.
@dataclass(frozen=True)
class Plan:
    """Data files that are written but not yet part of the table."""

    # The job is the identity of the work: the same job twice must count once.
    job: str
    # The version that the job read; the commit asks for the next number.
    read: int
    # Files that become visible with the commit.
    add: tuple[str, ...]
    # Files that leave the current version with the commit.
    remove: tuple[str, ...] = ()


# Both table designs write the same files, so only the visibility differs.
def write_parts(store: ObjectStore, folder: str, rows: list[Row], crash_after: int | None = None) -> list[str]:
    """Write rows as four files; `crash_after` stops after that many files."""
    # Four files stand for four machines that write in parallel.
    parts = [rows[index::4] for index in range(4)]
    # The names go back to the caller, who decides when they count.
    names: list[str] = []
    # Files are written one after the other, so a crash can fall between two.
    for index, part in enumerate(parts):
        # The experiment chooses the moment of the loss.
        if index == crash_after:
            # Files written until here stay in the storage.
            raise Crash(folder)
        # A fixed name lets a repeated job replace its own old files.
        name = f"{folder}/part-{index}.json"
        # One write per file is atomic; several files together are not.
        store.put(name, "\n".join(json.dumps(row) for row in part).encode())
        # Remember it for the commit.
        names.append(name)
    # All four files exist now.
    return names


# Readers of both designs open files in the same way.
def read_rows(store: ObjectStore, names: list[str]) -> list[Row]:
    """Read the rows of some files."""
    # splitlines skips an empty file, which has no rows.
    return [json.loads(line) for name in names for line in store.get(name).splitlines()]


# The design refused: whatever is in the folder is the table.
class Folder:
    """A folder of files with no log, as many first data lakes are."""

    # The name separates several tables in one store.
    def __init__(self, store: ObjectStore, name: str) -> None:
        """Point to a folder."""
        # The store is passed in, so the same experiment runs on any cloud.
        self.store = store
        # Every key of this table starts with the name.
        self.name = name

    # The attempt is part of the name, because engines give each attempt new file names.
    def append(self, rows: list[Row], attempt: str, crash_after: int | None = None) -> None:
        """Add files to the folder; readers see each one at once."""
        # There is no commit: the first file is public before the last one exists.
        write_parts(self.store, f"{self.name}/{attempt}", rows, crash_after)

    # The reader cannot know that a job is still running or has died.
    def rows(self) -> list[Row]:
        """Read everything that lies in the folder."""
        # Files of a dead job look exactly like good files.
        return read_rows(self.store, self.store.keys(f"{self.name}/"))


# The design chosen: files count only when the log names them.
class Table:
    """A table whose log says which files belong to each version."""

    # The name separates several tables in one store.
    def __init__(self, store: ObjectStore, name: str) -> None:
        """Point to a table; version 0 exists after the first commit."""
        # The store is passed in, so the same code runs on S3, Blob Storage or memory.
        self.store = store
        # Every key of this table starts with the name.
        self.name = name

    # Twenty digits keep the order of the names equal to the order of the numbers.
    def _entry(self, version: int) -> str:
        """Return the key of one log entry."""
        # Delta Lake uses the same width for its log.
        return f"{self.name}/log/{version:020d}.json"

    # The log is the only truth about the table.
    def history(self) -> list[dict[str, list[str] | str]]:
        """Read all commits, oldest first."""
        # The store lists names in order, so no sorting is needed here.
        return [json.loads(self.store.get(key)) for key in self.store.keys(f"{self.name}/log/")]

    # An older version is the same calculation, stopped earlier.
    def files(self, version: int | None = None) -> list[str]:
        """List the data files of a version; None means the newest."""
        # A dictionary keeps the order of the files, which a set would lose.
        live: dict[str, None] = {}
        # Slicing with None keeps the whole history.
        for commit in self.history()[: None if version is None else version + 1]:
            # New files join.
            live.update(dict.fromkeys(commit["add"]))
            # Replaced files leave this version, but not the storage.
            for name in commit["remove"]:
                # A file can be removed only once.
                live.pop(name, None)
        # The reader opens exactly these files.
        return list(live)

    # Readers never look at the folder, only at the log.
    def rows(self, version: int | None = None) -> list[Row]:
        """Read the rows of a version; None means the newest."""
        # Files of a dead job are not in the log, so they are not read.
        return read_rows(self.store, self.files(version))

    # The slow part happens here, while nobody can see it.
    def prepare(self, rows: list[Row], job: str, crash_after: int | None = None) -> Plan:
        """Write the data files of a job without making them visible."""
        # The version must be read before the files are written, never after.
        read = len(self.history()) - 1
        # A crash in here leaves files that no log entry names.
        names = write_parts(self.store, f"{self.name}/data/{job}", rows, crash_after)
        # The plan is all that the commit needs.
        return Plan(job, read, tuple(names))

    # One conditional write decides: this is the whole transaction.
    def commit(self, plan: Plan) -> bool:
        """Try to publish a plan as the next version; False means that somebody was first."""
        # The entry names files, so its size does not depend on the number of rows.
        entry = {"job": plan.job, "add": plan.add, "remove": plan.remove}
        # Two writers ask for the same number and only one of them gets it.
        return self.store.put_if_absent(self._entry(plan.read + 1), json.dumps(entry).encode())

    # A scheduler repeats a job when the answer was lost, even if the work was done.
    def _done(self, job: str) -> bool:
        """Say whether a job is in the log already."""
        # The log is read again each time, because another machine may have finished the job.
        return any(commit["job"] == job for commit in self.history())

    # Appends do not depend on the rows of others, so a lost race is easy to repeat.
    def append(self, rows: list[Row], job: str, crash_after: int | None = None) -> int:
        """Add rows once per job and return the number of lost races."""
        # Already there: a second copy would double the sales of the day.
        if self._done(job):
            # No race was lost, because there was no race.
            return 0
        # Write the files before asking for a version.
        plan = self.prepare(rows, job, crash_after)
        # Lost races are worth counting: many of them mean too many writers.
        lost = 0
        # Every round means that another writer succeeded, so the loop makes progress.
        while not self.commit(plan):
            # One more race lost.
            lost += 1
            # The winner may be a second run of this same job.
            if self._done(job):
                # Its files have the same names and rows, so nothing is missing.
                break
            # The files stay the same; only the version number moves.
            plan = Plan(job, len(self.history()) - 1, plan.add)
        # Zero is the usual answer with one writer.
        return lost

    # A deletion depends on the rows it read, so a lost race cannot simply be repeated.
    def forget(self, customer: int, job: str) -> int:
        """Rewrite the files that hold a customer and return how many there were."""
        # The version comes first, so a change made meanwhile makes the commit fail.
        read = len(self.history()) - 1
        # Only files with this customer are touched; the others stay as they are.
        held = [name for name in self.files(read) if customer in {row["customer"] for row in self._one(name)}]
        # The rows of all other customers must survive.
        kept = [row for name in held for row in self._one(name) if row["customer"] != customer]
        # The new files replace the old ones in one commit.
        plan = Plan(job, read, tuple(write_parts(self.store, f"{self.name}/data/{job}", kept)), tuple(held))
        # Somebody else wrote after we read.
        if not self.commit(plan):
            # The caller must start again from the new version.
            raise Conflict(job)
        # Old versions still hold the customer until clean() runs.
        return len(held)

    # Reading a single file is needed only by the deletion.
    def _one(self, name: str) -> list[Row]:
        """Read the rows of one file."""
        # The shared reader expects a list.
        return read_rows(self.store, [name])

    # VACUUM in Delta Lake; there it waits seven days unless told otherwise.
    def clean(self) -> int:
        """Delete data files that the newest version does not use; old versions stop working."""
        # Files of dead jobs are found too, because they are in no version.
        unused = set(self.store.keys(f"{self.name}/data/")) - set(self.files())
        # Each deletion is final: nobody can travel back after this.
        for name in unused:
            # A repeated clean-up does no harm.
            self.store.delete(name)
        # The number goes into the evidence of the request.
        return len(unused)

    # An auditor asks about the storage, not about the newest version.
    def traces(self, customer: int) -> int:
        """Count the stored rows of a customer, in any version."""
        # Every data file counts, named by the log or not.
        rows = read_rows(self.store, self.store.keys(f"{self.name}/data/"))
        # Zero is the only answer that ends a deletion request.
        return sum(row["customer"] == customer for row in rows)


# The same table on a storage that cannot say "only if absent", as S3 was until August 2024.
class BlindStore:
    """An object store whose conditional write is not conditional."""

    # All other calls go to the good store.
    def __init__(self, store: ObjectStore) -> None:
        """Wrap a store."""
        # The files really exist, so the damage can be counted.
        self.store = store
        # These methods are right already, so they are passed on without change.
        self.put, self.get, self.keys, self.delete = store.put, store.get, store.keys, store.delete

    # The fault: it says yes to everybody.
    def put_if_absent(self, key: str, data: bytes) -> bool:
        """Write in any case and claim success."""
        # The entry of the first writer disappears here, without an error.
        self.store.put(key, data)
        # Both writers now believe that their commit counts.
        return True


# Sales with a customer, enough to count duplicates and to delete a person.
def sales(first: int, count: int) -> list[Row]:
    """Return invented sales with numbers from `first`."""
    # Fifty customers take turns, so each one appears in many rows.
    return [{"sale": number, "customer": number % 50} for number in range(first, first + count)]


# Experiment 1: the job dies after two of its four files, then runs again.
def crash_and_retry(store: ObjectStore) -> dict[str, int]:
    """Return what a reader sees during the failure and after the retry, in both designs."""
    # Both designs live in one store and share no name.
    folder, table = Folder(store, "folder"), Table(store, "table")
    # Yesterday was loaded without problems.
    folder.append(sales(0, 1000), "monday")
    # The same rows for the table.
    table.append(sales(0, 1000), "monday")
    # The new day must arrive completely or not at all.
    today = sales(1000, 1000)
    # The folder job loses its machine.
    try:
        # The first attempt writes two files of four.
        folder.append(today, "tuesday-attempt-1", crash_after=2)
    # The scheduler notices only that the job failed.
    except Crash:
        # What a report would show at this moment.
        folder_during = len(folder.rows())
    # The table job loses its machine at the same point.
    try:
        # The same two files are written, but no log entry.
        table.append(today, "tuesday", crash_after=2)
    # The same news for the scheduler.
    except Crash:
        # The table still shows the last complete version.
        table_during = len(table.rows())
    # The scheduler starts both jobs again.
    folder.append(today, "tuesday-attempt-2")
    # The table job has the same name, because it is the same work.
    table.append(today, "tuesday")
    # A nervous person presses the button once more.
    table.append(today, "tuesday")
    # 2,000 is the right number after the retry.
    return {
        # Half of a day looks like a bad day for sales.
        "folder_rows_during_failure": folder_during,
        # The files of the dead attempt are counted again.
        "folder_rows_after_retry": len(folder.rows()),
        # Yesterday, complete and alone.
        "table_rows_during_failure": table_during,
        # Exactly two days.
        "table_rows_after_retry": len(table.rows()),
    }


# Experiment 2: eight writers read the same version before any of them commits.
def writers(store: ObjectStore, count: int = 8) -> int:
    """Return how many of the parallel commits are still in the table at the end."""
    # One table that everybody appends to.
    table = Table(store, "shared")
    # All plans start from the same version: the worst moment, on purpose.
    plans = [table.prepare(sales(number * 10, 10), f"writer-{number}") for number in range(count)]
    # They commit one after the other.
    for first in plans:
        # The plan changes after each lost race.
        plan = first
        # The loser reads the new version number and asks for the next one.
        while not table.commit(plan):
            # Same files, next number.
            plan = Plan(plan.job, len(table.history()) - 1, plan.add)
    # Each job that is missing here is lost work without an error message.
    return len(table.history())


# Experiment 3: a customer asks to be deleted.
def deletion(store: ObjectStore) -> dict[str, int]:
    """Return the rows of a customer that remain after each step of a deletion."""
    # One table with one day of sales.
    table = Table(store, "personal")
    # Twenty of these rows belong to customer 7.
    table.append(sales(0, 1000), "monday")
    # The number to bring down to zero.
    before = table.traces(7)
    # The step that is easy to remember.
    table.forget(7, "request-1")
    # A report no longer shows the customer.
    visible = sum(row["customer"] == 7 for row in table.rows())
    # The storage still does, in the old version.
    stored = table.traces(7)
    # The step that is easy to forget.
    table.clean()
    # Four numbers tell the whole story.
    return {
        # The starting point.
        "rows_before": before,
        # What the application sees after the deletion.
        "rows_visible_after_delete": visible,
        # What an auditor finds after the deletion.
        "rows_stored_after_delete": stored,
        # What an auditor finds after the clean-up.
        "rows_stored_after_clean": table.traces(7),
    }
