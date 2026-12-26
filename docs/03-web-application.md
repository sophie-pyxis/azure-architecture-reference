# Web application

**Decision:** Container Apps, one relational database and a queue. Move to AKS when the team can name what Container Apps does not do.

**When this is wrong:** you already run Kubernetes well, or need custom operators or control of the nodes.

![The queue lets the user leave before the work ends](img/03-web-application.svg)

## Refused, and why

| Option | Why not, here |
|---|---|
| Microservices from day one | Network calls and versions between teams that do not exist yet |
| Cosmos DB for flexibility | Right for known access patterns at large scale. Joins and reports become work |
| A cache from the start | Add one when a slow query is measured and cannot be fixed |

## Questions for mentoring

1. Service Bus delivers a message twice. What happens to the payment?
2. The region is down. What did you promise, and what did it cost?
3. Which number would make you move to AKS?

## Sources

- Helland, P. (2012). Idempotence is not a medical condition. *Communications of the ACM*, 55(5). [Link](https://doi.org/10.1145/2160718.2160734)
- Fielding, R. T. (2000). *Architectural styles and the design of network-based software architectures*. PhD thesis, University of California, Irvine. [Link](https://ics.uci.edu/~fielding/pubs/dissertation/top.htm)
- Microsoft. *Azure Well-Architected Framework*. [Link](https://learn.microsoft.com/azure/well-architected/)
