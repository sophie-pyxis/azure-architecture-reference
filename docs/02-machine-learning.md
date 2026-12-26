**English** | [Português](pt-BR/02-machine-learning.md)

# Machine learning

**Decision:** score in batch and publish a table. Add an endpoint only when the answer depends on something the user has just done.

**When this is wrong:** fraud, search or anything decided during the request. Start with the endpoint.

![Table and endpoint in the same outage](img/02-machine-learning.svg)

## Break it

The lab ([`lab_ml.py`](../src/archlab/lab_ml.py)) stops the scoring machines from 02:00 to 08:00, when the night job should run.

| Same outage | Table | Endpoint |
|---|---|---|
| Reads answered, of 24,000 | 24,000 | 18,000 |
| Oldest answer | 30 hours | fresh, or none |

Then it asks when the table stops being good enough. Count the decisions that fresh facts would change:

![Wrong decisions by share of active customers](img/stale.svg)

With 1% of customers active during the day, 34 of 10,000 decisions are wrong. With 50% there are 1,652. This number, multiplied by the cost of a wrong decision, pays for the endpoint or does not.

**The gate trap.** A model with two exchanged weights writes a complete table, so a check that counts rows accepts it, and 1,654 of 10,000 decisions are wrong. Only a comparison with outcomes finds it. The way back is one small write: the pointer returns to the last version, which still exists.

**What the lab cannot show:** training, drift, the time to load a large model, and the price of idle machines.

## Refused, and why

| Option | Why not, here |
|---|---|
| Retrain on every drift alert | Drift in the inputs is not a drop in quality. Look at the outcome first |
| Notebook to production by hand | Nobody can repeat the model that made a decision |
| An endpoint per model by default | Pays for idle machines and adds an on-call rota |
| Overwriting the score table | A bad run destroys the last good answer |

## Questions for mentoring

1. Labels arrive 60 days later. What do you monitor until then?
2. Which features leaked the future in your last project?
3. How do you roll back a model in five minutes?

What a good answer contains: [mentoring guide](mentoring.md). Decision record: [0004](adr/0004-score-in-batch-first.md). Sources: [references](references.md).
