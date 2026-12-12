# docs

Project-wide documents that belong to no single module. Each fact has one
home; module details live in each module's README, status in
`../CURRENT_VERSION.md`.

| Entry | Owns | Never contains |
| --- | --- | --- |
| `architecture.md` | Dependency direction, system flows, data roots | Status, module internals, the module list |
| `protocol.md` | The device ↔ bridge wire contract (v1) | Bridge or firmware internals |
| `operations.md` | Setup, running commands, scheduled jobs | Results, module internals |
| `testing.md` | How to verify work and which tests each change needs | Results, per-module details |
| `design/` | How planned capabilities should work | Whether they work |
| `decisions/` | Hard-to-reverse choices (ADRs) | Ordinary fixes |

Adding a document here: add its row to this table and its name to the `docs/`
row of the root `../README.md` in the same change.
