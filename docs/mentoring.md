**English** | [Português](pt-BR/mentoring.md)

# Mentoring guide

Three levels. Each exercise says what a good answer contains. Do them with the labs open: break first, then explain.

## Senior engineer: make one service safe

**1. A supplier only supports an API key. Where does it live and who rotates it?**
In a key vault, read by a managed identity. There are two valid keys during the rotation, a named owner, an expiry date with an alert, and a log of who read it. The key is never in a setting, an image or a pipeline variable.

**2. Service Bus delivers a message twice. What happens to the payment?**
Nothing, because the provider gets the key of the order and not of the attempt. Prove it: run `crash_after_charge` with `stable_key=False` and find the 20 extra charges. A good answer also says why duplicate detection of the queue is not enough.

**3. What is the promise of each layer of the lakehouse, in one sentence?**
Bronze: I can replay everything I received. Silver: one row per real thing. Gold: one definition per metric. If a layer has no promise, delete it.

**4. A report takes 40 seconds. What do you look at first?**
Where the time goes: the query, the model or the visuals. Then how many queries one click sends. Capacity comes last, because more capacity hides a bad definition.

**5. Exercise.** In `lab_data.py`, two people delete two different customers at the same moment. Make `forget` repeat itself after a `Conflict`. What must be read again, and what may be reused?
*Good answer:* read the version and the files again; nothing that was computed from the old version may be reused. Compare with `append`, which may keep its files.

## Principal engineer: make a system recover

**1. A customer asks to be deleted. Walk through the layers.**
Bronze too, or a replay brings the person back. Then the old versions: `VACUUM` with its 7 days, and `REORG ... APPLY (PURGE)` for deletion vectors. Then copies: exports, features, caches, the imported model of the report. End with a proof, as `traces()` does.

**2. How do you roll back a model in five minutes?**
Keep the last table of scores and move the pointer. It is one small write. A good answer includes who may do it at night, and how the applications notice.

**3. Labels arrive 60 days later. What do you monitor until then?**
Inputs, the share of each decision, and the difference to the previous model on the same customers. None of these is quality, so say it. Keep a small group without the model if the business allows it.

**4. The region is down. What did you promise, and what did it cost?**
Two numbers per service: how long, and how much data. Zones do not answer this question. Start from what the customer can still do with the other region: read, order, or nothing.

**5. Exercise.** Add a second region to one map in `maps.json`, with the same `release`. Then switch on the mistake.
*Good answer:* nothing improves. Release to one region first, wait, compare results and not only health, then continue. This wait is a design decision with a cost.

**6. Exercise.** The zone lab uses 90 seconds to promote a standby. Which three numbers of your own service would you measure to replace it?
*Good answer:* time to detect, time to promote, time until the clients connect again. The last one is often the longest.

## Principal architect: decide, and know when to change

**1. Which number would make you move to AKS?**
Name the thing that Container Apps does not do, and its cost per month. "We may need it" is not a number. Include the people: who upgrades, who is on call. Automatic modes reduce this work and do not remove it.

**2. When is Microsoft Fabric a better choice than Databricks here?**
When most users live in Power BI, the team is small, and one capacity for everything is easier to govern than several services. Not when the main work is large engineering or model training that already runs well elsewhere. A good answer names the cost of leaving.

**3. Finance and sales define revenue in different ways. Who decides?**
One person with the authority, in writing, with a date. Architecture gives the place where the definition lives. If both numbers are needed, they get two names.

**4. How do you retire a report that somebody important opens twice a year?**
Look at the use, talk to the person, offer the question answered another way, and set a date. The cost of a report is the definition that must be kept alive for it.

**5. Your board asks for three zones after an outage in the news. What do you answer?**
Show the chart of the [web application](03-web-application.md): three zones for the application saved 0 requests, because the database was in one. Ask which failure they want to survive. Then price that one.

**6. Exercise.** Take one real diagram of yours. Mark hard needs, soft needs, parts in one zone, and the part that can publish a mistake to all others. Write the order of repair.
*Good answer:* fits on one page, has a person beside each part, and was tried once.

## The same idea in other repositories

Read the two decisions side by side. The idea is the same, and the reasons are not.

| Idea | Here | There |
|---|---|---|
| Readers move with one write | [0003](adr/0003-table-log-with-conditional-write.md) | [Beverage lakehouse: write, audit, publish](https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/docs/adr/0005-write-audit-publish.md) |
| A retry has one effect | [0005](adr/0005-outbox-key-and-delivery-limit.md) | [Credit score: a key belongs to one client](https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/docs/adr/0006-keys-belong-to-a-client.md) |
| Rules know no database and no cloud | [0002](adr/0002-ports-and-local-emulators.md) | [Credit score: rules apart from adapters](https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/docs/adr/0005-rules-apart-from-adapters.md) |
| One word, one meaning | [0007](adr/0007-one-definition-and-a-dated-copy.md) | [SOPA: one word, one meaning](https://github.com/sophie-pyxis/sopa-ontology-graph/blob/main/charter/principles/P3-one-meaning.md) |

**Compare.** The labs score customers in batch first, and the credit score answers at once. Which question from the business would make you move from one to the other?

Which level would each decision have in your company, and who would approve it? The [decision guide](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/decision-guide.md) of ADR Hub helps you to answer.

The free course [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/#casos) lists the lessons that use this repository.
