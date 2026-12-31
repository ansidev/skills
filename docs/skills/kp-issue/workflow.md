# kp-issue workflow

`kp-issue` is a dispatcher. It accepts exactly `new`, `plan`, `start`, `finish`, or `rename`, then loads the matching command workflow. Missing or unknown commands stop before any action.

```mermaid
flowchart TD
    A[Invoke /kp-issue command inputs] --> B{Command exact and supported?}
    B -- No --> X[Report supported commands; stop]
    B -- Yes --> C{Route to command file}
    C --> N[new.md]
    C --> P[plan.md]
    C --> S[start.md]
    C --> F[finish.md]
    C --> R[rename.md]

    subgraph New[ new: create an issue ]
      N --> N1[Gather requirements, priority, dependencies]
      N1 --> N2[Resolve project in Kanpal; render full draft]
      N2 --> N3{User confirms draft?}
      N3 -- Revise --> N2
      N3 -- Cancel, other, or no approval --> NX[Stop without creating]
      N3 -- Confirm --> N4[Create issue and dependencies]
      N4 --> N5{User selects Start planning?}
      N5 -- Yes --> P
      N5 -- Otherwise --> NY[Leave issue created]
    end

    subgraph Plan[ plan: approve spec or hand off direct implementation ]
      P --> P1[Fetch issue; require backlog; resolve repo and base]
      P1 --> P2[Find or create exact issue-key linked worktree via adapter]
      P2 --> P2A[Verify linked worktree and exact branch; import with zx-import]
      P2A --> P3{Planning context}
      P3 -- Error --> PX[Stop; preserve issue status]
      P3 -- Current --> P5[Revalidate issue and worktree]
      P3 -- External managed --> P4[Launch fresh planning agent in worktree]
      P3 -- Unknown --> P3A{Explicitly confirm continue here?}
      P3A -- No or no approval --> PX
      P3A -- Yes --> P5
      P4 --> P5
      P5 --> P6[Discover path and get direction approval where required]
      P6 --> P7N{Explicit Path B: no spec needed?}
      P7N -- Yes --> P7B[Verify rationale; preserve or self-assign; set todo; verify]
      P7B --> P7C[Report direct implementation handoff; do not invoke start]
      P7N -- No: spec-backed A/C/D/E --> P7A{New spec or existing spec?}
      P7A -- New --> P7I[Initialize spec]
      P7A -- Existing --> P7J[Update existing spec; avoid duplicate]
      P7I --> P7K[Verify spec.json and discovery brief]
      P7J --> P7K
      P7K --> P7L[Generate requirements; pass review gate; request explicit approval]
      P7L -- Changes --> P7L
      P7L -- Reject or no approval --> PX
      P7L -- Approved --> P7M[Record requirements approval]
      P7M --> P7O[Generate design; pass review gate; request explicit approval]
      P7O -- Changes --> P7O
      P7O -- Reject or no approval --> PX
      P7O -- Approved --> P7Q[Record design approval]
      P7Q --> P7R[Generate tasks; pass both review gates; request explicit approval]
      P7R -- Changes --> P7R
      P7R -- Reject or no approval --> PX
      P7R -- Approved --> P7S[Record tasks approval]
      P7S --> P7T{More specs in dependency order?}
      P7T -- Yes --> P7A
      P7T -- No --> P8{All files, approvals, and review gates verified?}
      P8 -- No --> PX
      P8 -- Yes --> P9[Assign if needed; set todo; verify todo]
      P9 --> P10{Explicitly select Yes to start?}
      P10 -- Yes --> S
      P10 -- No or no approval --> PY[Leave verified spec in todo]
    end

    subgraph Start[ start: implement an issue ]
      S --> S1[Parse one issue key and optional --no-spec]
      S1 --> S2[Fetch issue; find existing issue worktree]
      S2 --> S3[Assign if needed; todo becomes in-progress]
      S3 --> S4{Runtime and worktree gate pass?}
      S4 -- No or unknown --> SX[Stop; do not implement]
      S4 -- Managed runtime and outside worktree --> S5[Launch agent; preserve --no-spec]
      S4 -- Already in worktree or outside runtime --> S6{--no-spec?}
      S5 --> S6
      S6 -- No --> S7[Verify all three approved spec phases]
      S7 --> S8[Run kiro-impl for approved tasks]
      S6 -- Yes --> G1{Compatible /goal provider available?}
      G1 -- No --> SX
      G1 -- Yes --> G2[Invoke /goal with TDD, verification, and measurable evidence instructions]
      S8 --> S9[Validate; record evidence; commit; set in-review]
      G2 --> S9
    end

    subgraph Finish[ finish: cancel or reviewed closeout ]
      F --> F1[Parse issue, base, cancel, and AUTO_YES]
      F1 --> F2{Cancel requested?}
      F2 -- Yes --> FC1[Set cancelled; then best-effort host and worktree cleanup]
      FC1 --> FC2[Report cancellation checklist]
      F2 -- No --> FM1[Confirm merge plan unless AUTO_YES]
      FM1 --> FM2[Resolve issue worktree and runtime; handle terminal status as verification only]
      FM2 --> FM3[Commit relevant staged changes; rebase and fast-forward merge]
      FM3 --> FM4[Select knowledge template; gather issue-branch evidence; draft knowledge]
      FM4 --> FM5{Knowledge review approved?}
      FM5 -- Revise --> FM4
      FM5 -- Reject or no approval --> FY[Stop without closing issue]
      FM5 -- Approve --> FM6[Write knowledge; record lessons; verify memory when available]
      FM6 --> FM7{Separate closure approval, unless AUTO_YES?}
      FM7 -- No or no approval --> FY
      FM7 -- Confirm or AUTO_YES --> FM8[Set done; clean host, worktree, and branch]
      FM8 --> FM9[Report closeout checklist with fresh evidence]
    end

    subgraph Rename[ rename: rename existing issue artifacts ]
      R --> R1[Require distinct from/to keys; resolve repo and adapter]
      R1 --> R2[Verify destination issue and existing old-key artifacts]
      R2 --> R3{Pre-flight and owning spec unambiguous; no conflicts?}
      R3 -- No --> RX[Stop with zero mutations]
      R3 -- Yes --> R4[Rename branch, worktree, workspace through adapter once]
      R4 --> R5[Move owning spec; update issue-specific tracked references]
      R5 --> R6[Verify branch, worktree, host, spec, references, and repository tests]
    end
```

## Command ownership

| Command | Main outcome | Key stop gates |
| --- | --- | --- |
| `new` | Creates a reviewed Kanpal issue and its dependencies. | Full draft confirmation; separate decision before planning. |
| `plan` | Produces an approved spec in the exact issue-key worktree, or a direct implementation handoff when discovery explicitly selects Path B; spec-backed issues move to verified `todo`. | Issue must be `backlog`; worktree, runtime, and planning context must verify. Discovery direction and each spec phase require explicit approval. |
| `start` | Implements an issue in the existing issue worktree and moves it to `in-review`. | Existing linked worktree and exact branch; approved requirements, design, and tasks by default, or a compatible `/goal` provider with `--no-spec`. |
| `finish` | Merges and closes an issue, or cancels it and cleans up. | Merge path requires reviews, evidence, and closure approval; cancellation has its own cleanup path. |
| `rename` | Renames an existing issue's local artifacts and tracked references. | New Kanpal issue and old artifacts must verify; destination conflicts or ambiguous spec ownership stop before mutation. |

All host lifecycle operations go through the skill's bundled `lib/host-runtime` adapter. An `unknown` runtime is a stop condition. Planning imports the verified worktree with `scripts/zx-import.sh`; finish treats an already terminal issue as verification-only, and rename uses the adapter's rename operation exactly once after read-only pre-flight passes.
