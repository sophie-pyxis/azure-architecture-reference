**English** | [Português](pt-BR/03-web-application.md)

# Web application

**Decision:** Container Apps, one relational database with a standby in another zone, and a queue. Move to AKS when the team can name what Container Apps does not do.

**When this is wrong:** you already run Kubernetes well, or need custom operators or control of the nodes.

![An order from the click to the charge](img/03-web-application.svg)

## Break it by hand

`python3 tasks.py up` opens the shop at <http://127.0.0.1:8130>. Buy something, switch off the zone, the queue or the worker, and compare accepted orders with charges.

## Three rules for money

| Rule | Failure in the lab | Without the rule | With it |
|---|---|---|---|
| An idempotency key per purchase, sent to the provider too | 20 workers die after charging | 220 charges for 200 orders | 200 |
| An outbox: order and message in one transaction | the queue is away for 60 of 200 orders | 60 orders are never paid | 0 |
| A limit of deliveries and a dead-letter queue | 1 of 100 orders can never be paid | 9 orders are paid, then nothing moves | 99 |

![Order and outbox in one database](img/outbox.svg)

![The states of a message](img/message.svg)

Service Bus and SQS both deliver at least once. Duplicate detection looks at message identifiers for a limited time. It does not know whether your worker charged a card before it died. Only the key does.

The lab keeps messages in strict order. That is the worst case for poison, and it is what you get with sessions on Service Bus or groups on SQS FIFO. In a queue without order, the poison wastes attempts and does not block the others completely.

## Zones: count the slowest part to replace

![Failed requests by design](img/zones.svg)

The application in three zones and the database in one: 3,000 failed requests, the same as with everything in one zone. The standby database brings it to 900. When another zone is lost, the wide design even loses 100 requests that the narrow one does not. With a retry under the same key nobody fails, and the longest wait is 90 seconds.

Two settings decide this before the first deployment. Zone redundancy of a Container Apps environment can only be chosen when it is created. A PostgreSQL flexible server in the Burstable tier cannot have a standby.

**What the lab cannot show:** connection pools after a failover, the load on the zones that are left, DNS caches, and your own time to detect the failure.

## Refused, and why

| Option | Why not, here |
|---|---|
| Microservices from day one | Network calls and versions between teams that do not exist yet |
| Cosmos DB for flexibility | Right for known access patterns at large scale. Joins and reports become work |
| A cache from the start | Add one when a slow query is measured and cannot be fixed |
| Sending the message after the commit | A crash between the two loses the order without an error |

## Questions for mentoring

1. Service Bus delivers a message twice. What happens to the payment?
2. The region is down. What did you promise, and what did it cost?
3. Which number would make you move to AKS?

What a good answer contains: [mentoring guide](mentoring.md). Decision records: [0005](adr/0005-outbox-key-and-delivery-limit.md), [0006](adr/0006-standby-before-more-zones.md). Sources: [references](references.md).
