"""Draw every figure of the README, the documents and the page.

What it does: turns docs/results.json into figures; each title states a finding with its number.
Who calls it: tools/build_docs.py, and tests/test_docs.py to compare with the committed files.
What it returns: a dictionary from the name of a figure to its SVG text.

    results -> hero, context, containers, choose, 00..04, outbox, message, zones, stale, repair -> SVG
"""

# Lets annotations name types that are defined later.
from __future__ import annotations

# One value type for the results.
from typing import Any

# The engine that refuses crossings, overlaps and small text.
from figures import Figure, sequence

# The opening scene has its own file.
from scene import scene

# The numbers of all experiments.
type Results = dict[str, Any]


# Thousands with a comma are easier to read.
def n(value: float) -> str:
    """Return a whole number with separators."""
    # British style: 3,000.
    return f"{value:,.0f}"


# Every figure starts with the same six facts.
def start(name: str, height: float, title: str, kind: str, how: str, alt: str) -> Figure:
    """Return an empty figure; the texts come last, because they are long."""
    # The engine asks for the height by name.
    return Figure(name, title, kind, how, alt, height=height)


# The first thing that a reader sees.
def hero(results: Results) -> Figure:
    """Four islands, one of which goes dark and comes back."""
    # The row of the web application.
    row = results["reach"][2]
    # The title carries the finding, because the scene has no words.
    title = f"One lost zone reaches {row['reached_by_zone']} of {row['parts']} parts of the web application, and the order of repair matters"
    # The key names the islands.
    how = "Each island is one architecture: data platform, machine learning, web application, business intelligence."
    # For readers who cannot see the scene.
    alt = "Four floating islands at night, joined by bridges of light; the harbour island goes dark and comes back"
    # The scene gives the height.
    figure = start("hero", 470, title, "Scene", how, alt)
    # Written by hand, so the engine does not check its layout.
    figure.raw(scene())
    # Ready to be saved.
    return figure


# Level 1 of the C4 model: people and systems, no technology.
def context(results: Results) -> Figure:
    """Who uses the labs and what stays outside."""
    # The figure answers the first question of a careful reader.
    title = "Everything runs on one computer: 0 cloud accounts, 0 secrets"
    # The dashed line is the point of the figure.
    how = "Boxes are people and systems. Arrows show who asks whom. Dashed: optional, or refused."
    # For readers who cannot see the figure.
    alt = "A reader uses the labs, which talk to two emulators on the same computer and never to a cloud account"
    # Person, system and neighbours.
    figure = start("context", 440, title, "Context (C4, level 1)", how, alt)
    # The border of the computer.
    figure.frame(20, 110, 720, 170, "Your computer", "external")
    # The person who learns.
    figure.box("reader", 270, 0, 220, 66, "person", "Reader", "engineer or architect", icon="person")
    # The system of this repository.
    figure.box("labs", 270, 155, 220, 96, "core", "Four labs", "break, measure, repair", icon="graph", focus=True)
    # The AWS side.
    figure.box("moto", 550, 155, 170, 96, "source", "moto", "S3 and SQS protocols", icon="cloud")
    # The Azure side.
    figure.box("azurite", 40, 155, 170, 96, "source", "Azurite", "Blob and Queue protocols", icon="cloud")
    # What the labs must never touch.
    figure.box("cloud", 270, 360, 220, 70, "risk", "Cloud accounts", "never called", icon="shield")
    # The reader works with the page.
    figure.arrow("reader", "labs", "switches parts off", side="right")
    # Installed by pip together with the project.
    figure.arrow("labs", "moto", out="right", into="left")
    # Only when the reader has it.
    figure.arrow("labs", "azurite", out="left", into="right", dashed=True)
    # The gate of isolation.py.
    figure.arrow("labs", "cloud", "refused by isolation.py", kind="risk", dashed=True, side="right")
    # Ready to be saved.
    return figure


# Level 2 of the C4 model: the programs and files.
def containers(results: Results) -> Figure:
    """The rules, their ports and the adapters."""
    # The number of commits that every store keeps.
    kept = results["aws_emulator"]["commits_kept_of_8"]
    # The figure shows why the labs are believable.
    title = f"The rules know only two ports, so one test keeps {kept} of 8 commits on three stores"
    # The direction of the arrows is the direction of the imports.
    how = "Arrows show who calls whom. The rules never import a library of a cloud."
    # For readers who cannot see the figure.
    alt = "Page and demo call the lab rules, the rules call two ports, and three adapters fill the ports in"
    # Four levels from the reader to the protocols.
    figure = start("containers", 520, title, "Containers (C4, level 2)", how, alt)
    # The interactive entry.
    figure.box("page", 60, 0, 250, 70, "app", "Web lab", "server.py and app.js", icon="window")
    # The batch entry.
    figure.box("demo", 450, 0, 250, 70, "app", "Demo", "demo.py writes results.json", icon="chart")
    # The centre of the repository.
    figure.box("rules", 230, 150, 300, 80, "core", "Rules of the labs", "lab_data, lab_ml, lab_web, lab_bi", icon="graph", focus=True)
    # The contract in the middle.
    figure.box("ports", 230, 290, 300, 70, "control", "Two ports", "object store and queue", icon="shield")
    # The default for every lab.
    figure.box("memory", 20, 430, 220, 80, "data", "standins.py", "memory, with a switch to break it", icon="database")
    # The AWS adapter.
    figure.box("aws", 270, 430, 220, 80, "source", "aws.py", "S3 and SQS, tested on moto", icon="cloud")
    # The Azure adapter.
    figure.box("azure", 520, 430, 220, 80, "source", "azure.py", "Blob and Queue, tested on Azurite", icon="cloud")
    # One order at a time.
    figure.arrow("page", "rules", "orders, faults", in_at=0.25, via=110)
    # All experiments at once.
    figure.arrow("demo", "rules", "experiments", in_at=0.75, via=110)
    # The only way to the outside.
    figure.arrow("rules", "ports", "put_if_absent, receive", side="right")
    # The default path.
    figure.arrow("ports", "memory", out_at=0.2, via=395)
    # The straight path.
    figure.arrow("ports", "aws")
    # The optional path.
    figure.arrow("ports", "azure", out_at=0.8, via=395, dashed=True)
    # Ready to be saved.
    return figure


# The choice comes before the design.
def choose(results: Results) -> Figure:
    """Four questions that lead to one of the four architectures."""
    # The ladder ends with an honest answer.
    title = "Four questions choose the architecture; the fifth answer is to build nothing yet"
    # Only two directions.
    how = "Start at the top. A yes goes right to the document; a no goes down to the next question."
    # For readers who cannot see the figure.
    alt = "Four yes or no questions, each with the architecture that answers it"
    # Five steps down the ladder.
    figure = start("choose", 540, title, "Decision", how, alt)
    # Question and answer, from the most common to the rarest.
    rows = [
        # For people who only read.
        ("Do people only read numbers?", "4. Business intelligence", "one metric, one copy", "gold", "chart"),
        # Writing by people.
        ("Do users write, now?", "3. Web application", "database, queue, worker", "app", "window"),
        # Decisions by a model.
        ("Does a model decide?", "2. Machine learning", "a table of scores first", "core", "graph"),
        # Data as a shared product.
        ("Do several teams share data?", "1. Data platform", "one lake, one log", "data", "layers"),
    ]
    # One step per question.
    for index, (question, name, reason, kind, icon) in enumerate(rows):
        # Equal distances make a ladder.
        y = 116 * index
        # The question stands on the left.
        figure.box(f"q{index}", 40, y, 270, 64, "control", question)
        # The answer stands on the right.
        figure.box(f"a{index}", 450, y, 270, 64, kind, name, reason, icon=icon)
        # Yes leaves the ladder.
        figure.arrow(f"q{index}", f"a{index}", "yes", out="right", into="left")
        # The first question has nothing above it.
        if index:
            # No goes on to the next question.
            figure.arrow(f"q{index - 1}", f"q{index}", "no", side="right")
    # Honest advice for small needs.
    figure.box("none", 40, 464, 270, 64, "external", "A script and a file", "come back when it hurts", icon="file")
    # The last no.
    figure.arrow("q3", "none", "no", side="right")
    # Ready to be saved.
    return figure


# One half of the next figure; both have the same shape, so that the eye finds the difference.
def _network(figure: Figure, y: float, linked: bool) -> None:
    """Draw the road from the application to the storage, with or without the linked zone."""
    # Names of boxes must be unique.
    part = "after" if linked else "before"
    # The words that differ: the border, the name system, its answer, the road, what happens there.
    before = ("Before: endpoint approved, zone not linked", "Public names", "answer a public IP", "Firewall", "answers 403")
    # The same five words for the repaired network.
    after = ("After: zone linked to the network", "Private names", "answer 10.0.0.5", "Private endpoint", "inside the network")
    # One of the two rows.
    words = after if linked else before
    # The colour of the result.
    kind = "data" if linked else "risk"
    # The border of this half.
    figure.frame(20, y, 720, 262, words[0], kind)
    # The caller in both halves.
    figure.box(f"{part}-app", 50, y + 45, 190, 70, "app", "Application", "asks for the name", icon="window")
    # The name system.
    figure.box(f"{part}-dns", 500, y + 45, 210, 70, "control", words[1], words[2], icon="globe")
    # The storage in both halves.
    figure.box(f"{part}-lake", 50, y + 172, 190, 70, "data", "Storage", "public access is off", icon="database")
    # The way to the storage.
    figure.box(f"{part}-way", 500, y + 172, 210, 70, kind, words[3], words[4], icon="key" if linked else "shield")
    # The question to the name system.
    figure.arrow(f"{part}-app", f"{part}-dns", "where is the storage?", out="right", into="left")
    # Red marks the wrong road.
    colour = "" if linked else "risk"
    # The answer decides the road.
    figure.arrow(f"{part}-dns", f"{part}-way", "private road" if linked else "public road", kind=colour, side="left")
    # The end of the road.
    figure.arrow(f"{part}-way", f"{part}-lake", "data" if linked else "refused", out="left", into="right", kind=colour, dashed=not linked)


# The baseline of all four: identity, private access, code, owners.
def baseline(results: Results) -> Figure:
    """Before and after linking the private name zone."""
    # The number is the cause.
    title = "1 missing link between network and name zone locks the application out with a 403"
    # What stays the same is as important as what changes.
    how = "Both halves have the same private endpoint. Only the link of the name zone differs."
    # For readers who cannot see the figure.
    alt = "Without the linked zone the name leads to the firewall, which refuses; with it the data arrives"
    # Two halves, one over the other.
    figure = start("00-baseline", 560, title, "Before and after", how, alt)
    # The usual first attempt.
    _network(figure, 0, linked=False)
    # The repaired design.
    _network(figure, 292, linked=True)
    # Ready to be saved.
    return figure


# Architecture 1 as a story in time.
def data_platform(results: Results) -> Figure:
    """A crash between two files, seen by a reader."""
    # The four numbers of the experiment.
    crash = results["data"]["crash_and_retry"]
    # What a reader of the table sees.
    before, after = n(crash["table_rows_during_failure"]), n(crash["table_rows_after_retry"])
    # The finding, with its numbers.
    title = f"A crash after 2 of 4 files stays invisible: readers see {before} rows, then {after}"
    # The design that was refused, in the key.
    how = f"Read from top to bottom. A folder without a log shows {n(crash['folder_rows_during_failure'])} rows, then {n(crash['folder_rows_after_retry'])}."
    # For readers who cannot see the figure.
    alt = "A job writes files, dies, runs again and commits one log entry; the reader sees only complete versions"
    # The number of messages decides the height.
    figure = start("01-data-platform", 560, title, "Sequence", how, alt)
    # From the writer to the reader.
    actors = [("job", "Job", "core"), ("lake", "Data files", "data"), ("log", "Table log", "control"), ("reader", "Report", "gold")]
    # Ten steps in time.
    steps = [
        # The first run starts well.
        ("job", "lake", "write files 1 and 2", "call"),
        # And ends in the worst moment.
        ("job", "job", "machine is lost", "risk"),
        # Somebody opens the report.
        ("reader", "log", "which files count?", "call"),
        # The two new files are not in the log.
        ("log", "reader", f"version 0: {before} rows", "reply"),
        # The scheduler tries again.
        ("job", "lake", "second run: 4 files", "call"),
        # The whole transaction is this one write.
        ("job", "log", "create version 1 if free", "call"),
        # Nobody was faster.
        ("log", "job", "it is yours", "reply"),
        # The same question again.
        ("reader", "log", "which files count?", "call"),
        # The day appears at once.
        ("log", "reader", f"version 1: {after} rows", "reply"),
        # Pressing the button again is harmless.
        ("job", "log", "third run: already there", "call"),
    ]
    # The engine places them.
    sequence(figure, actors, steps)
    # Ready to be saved.
    return figure


# Architecture 2: two roads from one model.
def machine_learning(results: Results) -> Figure:
    """The table and the endpoint side by side."""
    # The day with six hours of outage.
    day = results["ml"]["outage"]
    # The finding, with its numbers.
    title = f"In a 6 hour outage the table answers {n(day['table_answered'])} of {n(day['reads'])} reads, the endpoint {n(day['endpoint_answered'])}"
    # The price belongs to the figure as well.
    how = f"Left: scores made at night. Right: scores made on request. The table pays with age, up to {day['table_oldest_hours']} hours."
    # For readers who cannot see the figure.
    alt = "One model registry feeds a nightly job with a score table, and an online endpoint for a live screen"
    # Two columns, one per road.
    figure = start("02-machine-learning", 540, title, "Data flow", how, alt)
    # The source of both roads.
    figure.box("registry", 260, 0, 240, 74, "control", "Model registry", "names the model in use", icon="key", focus=True)
    # Left road, first step.
    figure.box("job", 60, 154, 260, 74, "core", "Scoring job", "all customers, once a night", icon="clock")
    # Left road, second step.
    figure.box("table", 60, 308, 260, 74, "data", "Score table", "a pointer names the version", icon="database")
    # Left road, reader.
    figure.box("campaign", 60, 460, 260, 74, "app", "Campaign", "can wait for tomorrow", icon="window")
    # Right road, first step.
    figure.box("endpoint", 440, 154, 260, 74, "core", "Endpoint", "one customer, on request", icon="cloud")
    # Right road, the reason to pay for it.
    figure.box("today", 440, 308, 260, 74, "source", "Facts of today", "the last clicks", icon="file")
    # Right road, reader.
    figure.box("screen", 440, 460, 260, 74, "app", "Live screen", "needs the answer now", icon="window")
    # The night uses this model.
    figure.arrow("registry", "job", "same model", out_at=0.25, via=112)
    # The day uses the same one.
    figure.arrow("registry", "endpoint", "same model", out_at=0.75, via=112)
    # The check before the pointer moves.
    figure.arrow("job", "table", "complete? then publish", side="right")
    # Reading a file needs no model.
    figure.arrow("table", "campaign", "read", side="right")
    # Fresh facts arrive with the request.
    figure.arrow("today", "endpoint", "sent with the request", out="top", into="bottom", side="left")
    # The screen knows them first.
    figure.arrow("screen", "today", "collects", out="top", into="bottom", side="left")
    # Ready to be saved.
    return figure


# Architecture 3 as a path of one order.
def web_application(results: Results) -> Figure:
    """From the click to the charge."""
    # Two designs, the same deaths.
    web = results["web"]
    # The finding, with its numbers.
    title = f"{web['crash_same_key']['charges']} charges for 200 orders, although 20 workers die just after charging"
    # The refused design, in the key.
    how = f"Follow the arrows from the page. With a new key per attempt the provider takes {web['crash_new_key']['charges']} charges."
    # For readers who cannot see the figure.
    alt = "The page sends an order with a key, the database keeps order and message, a worker charges once per key"
    # Down on the left, up on the right.
    figure = start("03-web-application", 540, title, "Data flow", how, alt)
    # The browser of the customer.
    figure.box("page", 40, 0, 240, 74, "app", "Page", "makes one key per click", icon="window")
    # Accepts and answers.
    figure.box("api", 40, 150, 240, 74, "app", "API in three zones", "accepts and answers", icon="code")
    # One transaction for both rows.
    figure.box("database", 40, 305, 240, 84, "data", "Database + standby", "order and outbox row in one transaction", icon="database", focus=True)
    # The relay is part of the API.
    figure.box("relay", 440, 310, 250, 74, "core", "Relay", "sends what waits in the outbox", icon="retry")
    # Keeps the work.
    figure.box("queue", 440, 150, 250, 74, "control", "Queue", "lends each message", icon="layers")
    # Does the slow part.
    figure.box("worker", 440, 0, 250, 74, "core", "Worker", "charges, then confirms", icon="clock")
    # Failed too often.
    figure.box("dead", 440, 460, 250, 74, "risk", "Dead letters", "a person decides", icon="warning")
    # The key travels with the request.
    figure.arrow("page", "api", "order + key", side="right")
    # One commit for both rows.
    figure.arrow("api", "database", "1 commit, 2 rows", side="right")
    # The relay reads the outbox.
    figure.arrow("database", "relay", "waiting rows", out="right", into="left")
    # A crash can repeat it.
    figure.arrow("relay", "queue", "at least once", out="top", into="bottom", side="left")
    # One message at a time.
    figure.arrow("queue", "worker", "lend", out="top", into="bottom", side="left")
    # The way of the poison goes around the relay.
    figure.route("queue", "dead", [(690, 187), (726, 187), (726, 497), (690, 497)], "", kind="risk", dashed=True)
    # Ready to be saved.
    return figure


# The two tables that make the outbox work.
def outbox(results: Results) -> Figure:
    """The data model of the web lab."""
    # Orders that the direct design loses.
    lost = results["web"]["queue_down_direct"]["never_paid"]
    # The finding, with its numbers.
    title = f"Order and message share 1 transaction: 0 orders are lost where a direct message loses {lost}"
    # How to read a data model.
    how = "Each box is a table with its columns. The arrow is the reference from the message to its order."
    # For readers who cannot see the figure.
    alt = "The table orders with a unique key, and the table outbox with a mark for sent messages"
    # Two tables side by side.
    figure = start("outbox", 200, title, "Data model", how, alt)
    # One border around both.
    figure.frame(10, 0, 740, 190, "One database, one commit", "core")
    # The columns of an order.
    order = [("id", "number shown to the customer"), ("key", "unique: one per purchase"), ("amount", "whole cents"), ("paid", "written by the worker")]
    # The columns of a message.
    row = [("id", "order of sending"), ("order_id", "the only content"), ("sent", "written by the relay")]
    # The order itself.
    figure.table("orders", 30, 34, 310, "data", "orders", order)
    # The message that waits.
    figure.table("messages", 440, 34, 290, "control", "outbox", row)
    # The reference between the tables.
    figure.arrow("messages", "orders", out="left", into="right")
    # Ready to be saved.
    return figure


# The life of one message.
def message(results: Results) -> Figure:
    """The states of a message, with the limit that saves the others."""
    # Two runs of the poison experiment.
    free, limited = results["web"]["poison_no_limit"], results["web"]["poison_limit_10"]
    # The finding, with its numbers.
    title = f"A limit of 10 deliveries pays {limited['paid']} of 100 orders; without it one bad order leaves {100 - free['paid']} unpaid"
    # How to read a state diagram.
    how = "Boxes are the states of one message. Arrows are the events that move it."
    # For readers who cannot see the figure.
    alt = "A message waits, is lent, and is then done, returned or moved to the dead letters"
    # Waiting on the left, the ends on the right.
    figure = start("message", 400, title, "State", how, alt)
    # Every message starts here.
    figure.box("waiting", 40, 150, 200, 80, "control", "Waiting", "in the queue", icon="layers")
    # In the hands of a worker.
    figure.box("lent", 500, 150, 220, 80, "core", "Lent", "invisible to others", icon="clock", focus=True)
    # The good end.
    figure.box("done", 500, 0, 220, 70, "data", "Done", "deleted", icon="tick")
    # The other end.
    figure.box("dead", 500, 310, 220, 80, "risk", "Dead letter", "a person repairs the cause", icon="warning")
    # A worker takes it.
    figure.arrow("waiting", "lent", "receive: count + 1", out="right", into="left", out_at=0.25, in_at=0.25)
    # A failure or a dead worker.
    figure.arrow("lent", "waiting", "failed, or lock ended", out="left", into="right", out_at=0.75, in_at=0.75, dashed=True)
    # The work is confirmed.
    figure.arrow("lent", "done", "complete", out="top", into="bottom", side="left")
    # The limit of deliveries.
    figure.arrow("lent", "dead", "10th failure", kind="risk", side="left")
    # The way back after the repair.
    figure.route("dead", "waiting", [(500, 350), (140, 350), (140, 230)], "send again after repair", dashed=True)
    # Ready to be saved.
    return figure


# The most expensive wrong diagram.
def zones(results: Results) -> Figure:
    """Failed requests of three designs when a zone is lost."""
    # One row per design.
    alone, wide, safe = results["web"]["zones"]
    # The finding, with its numbers.
    title = f"Three zones for the application save 0 requests; the standby database saves {n(wide['failed_zone_1'] - safe['failed_zone_1'])}"
    # The load belongs to the reading key.
    how = "Failed requests in ten minutes, ten per second, zone lost for five minutes. Shorter is better."
    # For readers who cannot see the figure.
    alt = "Bars for three designs and two lost zones"
    # Six bars in two groups.
    figure = start("zones", 324, title, "Chart of results", how, alt)
    # The bad case.
    figure.text(20, 20, "The zone with the database primary is lost", 15, bold=True)
    # Red bars are as long as the outage.
    first = [(row["design"], row["failed_zone_1"], n(row["failed_zone_1"]), kind) for row, kind in ((alone, "risk"), (wide, "risk"), (safe, "data"))]
    # The scale starts at zero for all bars.
    below = figure.bars(20, 38, 720, first, label_width=270, top=3000)
    # The other case, on the same scale.
    figure.text(20, below + 28, "Another zone is lost", 15, bold=True)
    # The wide designs pay a little here.
    second = [(row["design"], row["failed_zone_2"], n(row["failed_zone_2"]), "source") for row in (alone, wide, safe)]
    # The same scale makes the two groups comparable.
    below = figure.bars(20, below + 46, 720, second, label_width=270, top=3000)
    # The price that the bars do not show.
    figure.text(20, below + 24, f"With a retry under the same key nobody fails; the longest wait is {safe['longest_wait_with_retry']} seconds.", 14)
    # Ready to be saved.
    return figure


# When a table stops being good enough.
def stale(results: Results) -> Figure:
    """Wrong decisions of the night table by the share of active customers."""
    # Four shares of active customers.
    wrong = results["ml"]["stale_decisions_of_10000"]
    # The finding, with its numbers.
    title = f"The night table is wrong for {wrong['1%']} of 10,000 customers when 1% act today, and for {n(wrong['50%'])} when 50% do"
    # What to do with the number.
    how = "Each bar counts the decisions that fresh facts would change. This number decides about the endpoint."
    # For readers who cannot see the figure.
    alt = "Bars for four shares of active customers"
    # Four bars need little height.
    figure = start("stale", 144, title, "Chart of results", how, alt)
    # One bar per share.
    rows = [(f"{share} act during the day", value, n(value), "core") for share, value in wrong.items()]
    # The scale starts at zero.
    figure.bars(20, 6, 720, rows, label_width=210)
    # Ready to be saved.
    return figure


# Architecture 4: one definition, two ways to answer.
def business_intelligence(results: Results) -> Figure:
    """The semantic model between the warehouse and its readers."""
    # The working day.
    day = results["bi"]["working_day"]
    # The finding, with its price.
    title = f"A copy answers {n(day['clicks'])} clicks with {day['copy_queries']} queries, and must show an age of up to {day['copy_oldest_minutes'] // 60} hours"
    # The other side of the choice.
    how = f"Left: the copy survives a dark warehouse. Right: {n(day['direct_errors'])} direct clicks fail in the same two hours."
    # For readers who cannot see the figure.
    alt = "Warehouse and one metric definition feed an imported copy and a direct report"
    # One column that splits at the end.
    figure = start("04-business-intelligence", 540, title, "Data flow", how, alt)
    # The source of the numbers.
    figure.box("warehouse", 250, 0, 260, 74, "source", "Warehouse", "down for 2 of 8 hours", icon="database")
    # The single definition.
    figure.box("model", 250, 150, 260, 74, "core", "Semantic model", "says once what revenue is", icon="key", focus=True)
    # The copy on a schedule.
    figure.box("copy", 60, 306, 260, 74, "data", "Imported copy", "refreshed every hour", icon="clock")
    # The direct way.
    figure.box("direct", 440, 306, 260, 74, "risk", "Direct query", "one query per click", icon="graph")
    # Can live with an age.
    figure.box("board", 60, 460, 260, 74, "gold", "Board report", "the number and its time", icon="chart")
    # Cannot live with an age.
    figure.box("live", 440, 460, 260, 74, "gold", "Live report", "fresh, or an error", icon="chart")
    # The rows of the warehouse.
    figure.arrow("warehouse", "model", "tables", side="right")
    # A few queries per hour.
    figure.arrow("model", "copy", f"{day['copy_queries']} queries", out_at=0.25, via=264)
    # Many queries per hour.
    figure.arrow("model", "direct", f"{n(day['direct_queries'])} queries", out_at=0.75, via=264)
    # From its own memory.
    figure.arrow("copy", "board", "always answers", side="right")
    # Through the warehouse.
    figure.arrow("direct", "live", "fails with the warehouse", side="left")
    # Ready to be saved.
    return figure


# The order of repair, as steps.
def repair(results: Results) -> Figure:
    """How the web application comes back after names and identity were gone."""
    # The row of the web application.
    row = results["reach"][2]
    # The finding, with its numbers.
    title = f"Repair from the needs up wastes {row['wasted_starts_in_order']} starts; from the customer down it wastes {row['wasted_starts_from_the_top']}"
    # One rule for the whole stair.
    how = "Start at the top. A part starts only when the parts above it run."
    # For readers who cannot see the figure.
    alt = "Four waves bring the web application back: identity and names, database and queue, API and worker, page and check"
    # A stair from the ground to the customer.
    figure = start("repair", 560, title, "Failure and recovery", how, alt)
    # Two parts per wave can start together; the last words are the colour.
    waves = [
        # Nothing works without an identity and an address.
        ("Wave 1: the ground", ("Identity", "who is calling?"), ("Private names", "where is it?"), "control"),
        # What customers gave us is here.
        ("Wave 2: stored work", ("Database", "orders and outbox"), ("Queue", "work that waits"), "data"),
        # The first moment that customers notice.
        ("Wave 3: orders flow", ("API", "accepts orders"), ("Worker", "pays the backlog"), "core"),
        # Availability is not yet correctness.
        ("Wave 4: the proof", ("Page", "opens for everybody"), ("Check", "charges = orders?"), "app"),
    ]
    # One frame per wave.
    for index, (label, left, right, kind) in enumerate(waves):
        # Equal distances make a stair.
        y = 144 * index
        # The name of the wave and its reason.
        figure.frame(20, y, 720, 114, label, kind)
        # The left part of the wave.
        figure.box(f"left{index}", 60, y + 36, 290, 64, kind, *left)
        # The right part of the wave.
        figure.box(f"right{index}", 410, y + 36, 290, 64, kind, *right)
        # The first wave has nothing above it.
        if index:
            # Straight down, so nothing can cross.
            for side in ("left", "right"):
                # From the wave above to this one.
                figure.arrow(f"{side}{index - 1}", f"{side}{index}")
    # Ready to be saved.
    return figure


# First what it is, then one architecture after the other, then the repair.
FIGURES = (
    # The scene, the borders, the parts and the choice.
    *(hero, context, containers, choose, baseline),
    # Architectures 1 and 2.
    *(data_platform, machine_learning, stale),
    # Architecture 3 needs more pictures than the others.
    *(web_application, outbox, message, zones),
    # Architecture 4 and the repair.
    *(business_intelligence, repair),
)


# One call for all.
def draw_all(results: Results) -> dict[str, str]:
    """Return every figure as SVG text, by name."""
    # Each function returns one figure.
    figures = [make(results) for make in FIGURES]
    # svg() refuses a figure with a layout fault.
    return {figure.name: figure.svg() for figure in figures}
