# Mathematical model

Version: 1.2. Date: 12 December 2026.

## Purpose and limits

[Specification.md](../Specification.md) gives the product requirements. This model describes selected finite policies. The checker uses independent Python functions. It does not import application code. A check with a pass result is not a proof for all inputs.

The model assumes one operation at a time. Text equality means Unicode equality. Byte equality means byte sequence equality. Dates use the runtime Gregorian calendar. Tag equality means finite set equality. The model does not assume unique headings in existing files.

## Catalog interpretation

The catalog IDs identify mathematical definitions and laws. Their use does not supply an application proof. The conformance mapping gives the concrete application representations.

| Catalog concept | Model carrier and operations | Scope and limit |
| --- | --- | --- |
| `urn:csabs:concept/PropositionalLogic` | Boolean inputs, permitted outputs, conjunction, and truth evaluation | Finite truth tables only |
| `urn:csabs:concept/HoareTriple` | State predicates and operations with preconditions and postconditions | Partial correctness for terminating operations only |
| `urn:csabs:concept/Function` | Typed total functions and identity | Same last text uses identity as its reference function |
| `urn:csabs:concept/TransitionSystem` | Finite states and successor relation | Selected editor and recovery transitions only |
| `urn:csabs:concept/SumType` | Separate cancellation and accepted tag-set values | Cancellation differs from an accepted empty set |
| `urn:csabs:concept/TotalOrder` | Valid dates and calendar comparison | Date order does not mean filename order |
| `urn:csabs:concept/EquivalenceRelation` | Equality and transitivity | A near-match relation need not be transitive |
| `urn:csabs:concept/Relation` | Pairs of section IDs and source occurrences | The occurrence relation can have zero, one, or multiple targets |

The lookup log records tool queries and retrieved claims. Catalog definitions do not show application termination, storage durability, or user intent.

## Finite checks

| Check | Requirement IDs | Inputs and observations |
| --- | --- | --- |
| SC-01 | CAP-04/06/13 | Eight Boolean consent cases and nine text-equality cases |
| SC-02 | DATA-02. CAP-12 | Eight input cases with one append outcome per case |
| SC-03 | AGENT-02 | Eight supplied/generated/accepted combinations |
| SC-EDITOR | CAP-01/02 | Eight plain-editor submission cases |
| SC-04 | TAG-07 | Twenty previous-tag and dialog-result cases |
| SC-05 | DATA-04/06. VIEW-03 | Four dates, 64 order triples, 16 inventories, and 64 neighbor inputs |
| SC-06 | CAP-11. TODO-04–06 | Three token sets with a nontransitive near-match witness |
| SC-07 | DATA-07–09 | Forty heading sequences and 720 operation inputs |
| SC-08 | VIEW-08/09 | 486 supplied-span byte cases, with 324 unchanged error outcomes |
| SC-09 | DEP-01/02 | Forty startup inputs: five dispatch outcomes and 35 failures |
| SC-10 | PERSIST-01–05 | 48 operation cases and 288 metadata retry cases |
| SC-11 | TODO-02/08. AGENT-02 | Twelve due-date fixtures, six priorities, four date round trips, and 324 proposal cases |
| SC-12 | TODO-03/09/10 | 154 selection inputs from eleven selections and seven source states |

SC-01 and SC-02 also reproduce historical requirement conflicts. These conflicts do not describe the current contract. SC-06 gives a historical heuristic counterexample, not a runtime similarity algorithm.

For verbatim storage, the reference function maps the last body to itself. A generated proposal needs acceptance before that function receives it. The editor result is either the unchanged nonblank draft or no capture. Each nonblank last body can cause an append, also duplicate text.

For tags, the result carrier is `Cancelled | Accepted(Set(Tag))`. Cancellation keeps previous associations. An accepted set replaces them. This includes the empty set. The model does not collapse these two outcomes.

For section changes, the input includes specified start and end positions. A correct operation changes only the target span. Missing or ambiguous targets keep the input bytes. The model does not derive Markdown spans or prove parser correctness.

For recovery, the state includes content outcome, metadata outcome, intent, and receipt status. Retry changes metadata only. A completed receipt causes no mutation. The model does not simulate disk failure or physical power loss.

For TODO selection, the state includes listed raw tasks and file snapshots. Invalid or stale selection changes nothing. Valid selection changes only selected checkbox states. The model gives no isolation after validation.

## Evidence

[ConsistencyReview.md](ConsistencyReview.md) gives the current assessment. `evidence.json` records the executed bounds and input hashes. Runtime evidence belongs in [ConformanceReview.md](../conformance/ConformanceReview.md).

The checks do not show global consistency, arbitrary text semantics, implementation refinement, live terminal behavior, live agent behavior, or concurrent execution safety.

## Capture helper extension (specification 1.2)

AGENT-04 uses the same byte-preservation and single-attempt constraints. The new helper delegates date and storage rules to the existing CLI. Its before/after check observes one append; it does not make storage atomic. See [the task record](../../mathematical-abstractions-formal-reasoning/capture-helper/README.md), ARG-H1 and TEST-H1. No new independent finite model is claimed for this helper.
