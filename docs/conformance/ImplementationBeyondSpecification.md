# Reverse traceability review

Current review: specification 1.1, 12 December 2026. A permitted implementation choice is not automatically a violation. Current behavior and evidence supersede older inspection snapshots.

| Finding | Resolution and remaining freedom |
| --- | --- |
| R01 starter taxonomy | TAG-01 explicitly approves People, Place, Topic, Project and Area for a new boundary. |
| R02 ASCII lexical search | SEARCH-01 states the ASCII token policy. Exact overlap weights remain internal ranking choices. |
| R03 rewrite context truncation | Removed with runtime proposal processing under D-13. No replacement runtime prompt exists. |
| R04 similarity shortlist limit | Removed with runtime similarity processing. External review remains advisory. |
| R05 capture tag target | CAP-07 now identifies the last unique parsed section and preview before the prompt. Ambiguous IDs skip tagging with a diagnostic. |
| R06 picker terminology | VIEW-03 describes the actual substring filter rather than implying approximate string matching. |
| R07 foreign resource alias | TAG-02 requires the diary boundary. Adapter resolution rejects foreign, nested and outside-symlink paths. A regression checks that filtered retrieval cannot alias a local basename. |

The review covers CLI, workflows, domain services, UI boundaries, adapter identity and current documentation. Recovery and byte preservation use retained regression evidence. Live terminal behavior, live agent conversations, arbitrary concurrency and every possible backend failure remain unchecked. No universal reverse mapping or theorem proof is claimed.
