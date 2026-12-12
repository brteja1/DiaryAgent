# HTFS integration

DEP-01/02 and TAG-01–07 in [Specification.md](Specification.md) define the integration contract.

HTFS is the pinned `deps/HTFS` Git submodule. Install with `python3 scripts/install.py`; this initializes submodules and installs the local Python package in `.venv`. Do not configure an executable or external checkout. `HTFSAdapter` checks that the imported backend comes from the bundled source.

The configured diary directory is the tagging boundary. HTFS owns `.tagfs.db` and `.tagfs.ttl` there. A new boundary gets the starter tags People, Place, Topic, Project and Area. Later startup preserves the existing taxonomy, including intentionally deleted starter tags. Dependency source contains no user diary metadata.

A resource refers to an immediate Markdown file and a timestamp section: `/absolute/diary/26_03_2026.md#14:30`. Foreign paths, nested files and symlinks outside the boundary cannot alias local IDs. Missing and ambiguous section targets cannot receive mutations. Manual renames do not migrate associations.

`tags apply` adds associations and authorizes creation of its supplied tags. Interactive tag creation requires confirmation. Viewer management replaces associations. Cancellation and accepted empty selection differ. Taxonomy deletion never deletes diary text.

The persistence coordinator records intent, writes Markdown first and then changes metadata. Partial and uncertain outcomes include an operation ID. Recovery retries metadata only after checking current content. Completion and resolution leave receipts. These mechanisms do not guarantee multi-store atomicity, power-loss durability or concurrent-writer isolation.

Run the installation check and test suite through `.venv`. Real temporary-backend tests and fault-injection checks cover the recorded paths; they do not prove arbitrary backend or terminal behavior.
