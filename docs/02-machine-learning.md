# Machine learning

**Decision:** score in batch and publish a table. Add an endpoint only when the answer depends on something the user has just done.

**When this is wrong:** fraud, search or anything decided during the request. Start with the endpoint.

![Most models need a table, not an endpoint](img/02-machine-learning.svg)

## Refused, and why

| Option | Why not, here |
|---|---|
| Retrain on every drift alert | Drift in the inputs is not a drop in quality. Look at the outcome first |
| Notebook to production by hand | Nobody can repeat the model that made a decision |
| An endpoint per model by default | Pays for idle machines and adds an on-call rota |

## Questions for mentoring

1. Labels arrive 60 days later. What do you monitor until then?
2. Which features leak the future in your last project?
3. How do you roll back a model in five minutes?

## Sources

- Sculley, D. et al. (2015). Hidden technical debt in machine learning systems. *NeurIPS 28*. [Link](https://papers.nips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems)
- Breck, E., Cai, S., Nielsen, E., Salib, M. and Sculley, D. (2017). The ML test score: a rubric for ML production readiness and technical debt reduction. *IEEE Big Data*. [Link](https://doi.org/10.1109/BigData.2017.8258038)
- Mitchell, M. et al. (2019). Model cards for model reporting. *FAT\* 2019*. [Link](https://doi.org/10.1145/3287560.3287596)
