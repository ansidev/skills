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

    subgraph Plan[ plan: approve specification in isolated worktree ]
      P --> P1[Fetch issue; require backlog]
      P1 --> P2[Find or create exact issue-key linked worktree]
      P2 --> P3{Runtime and planning context valid?}
      P3 -- No or unknown --> PX[Stop; preserve issue status]
      P3 -- External managed runtime --> P4[Launch planning agent in worktree]
      P3 -- Current session --> P5[Revalidate worktree and issue]
      P4 --> P5
      P5 --> P6[Discovery and direction approval]
      P6 --> P7A{New spec or existing spec?}
      P7A -- New --> P7B[Initialize with kiro-spec-init]
      P7A -- Existing --> P7C[Use applicable spec update path; avoid duplicate]
      P7B --> P7D[Verify spec.json and discovery brief]
      P7C --> P7D
      P7D --> P7E[Generate requirements with kiro-spec-requirements; wait for review gate]
      P7E --> P7F[Present requirements summary; ask approve, request changes, or reject]
      P7F -- Request changes --> P7E
      P7F -- Reject, other, cancel, or no approval --> PX
      P7F -- Approve --> P7G[Record requirements approval]
      P7G --> P7H[Generate design with kiro-spec-design; wait for review gate and finalized design/research]
      P7H --> P7I[Present design summary; ask approve, request changes, or reject]
      P7I -- Request changes --> P7H
      P7I -- Reject, other, cancel, or no approval --> PX
      P7I -- Approve --> P7J[Record design approval]
      P7J --> P7K[Generate tasks with kiro-spec-tasks; wait for both task review gates]
      P7K --> P7L[Present task summary; ask approve, request changes, or reject]
      P7L -- Request changes --> P7K
      P7L -- Reject, other, cancel, or no approval --> PX
      P7L -- Approve --> P7M[Record tasks approval]
      P7M --> P7N{Path D or E has multiple specs?}
      P7N -- Yes --> P7O[Repeat phases for each required spec in dependency order]
      P7O --> P7A
      P7N -- No --> P8{Every required spec has files, approvals, and passed review gates?}
      P8 -- No --> PX
      P8 -- Yes --> P9[Assign if needed; set todo; verify todo]
      P9 --> P10{User selects Yes to start?}
      P10 -- Yes --> S
      P10 -- Otherwise --> PY[Leave verified spec in todo]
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

    subgraph Finish[ finish: close or cancel after review ]
      F --> F1[Parse issue, base, cancel, and auto-approval flags]
      F1 --> F2{Cancel requested?}
      F2 -- Yes --> FC1[Set cancelled]
      FC1 --> FC2[Clean host and issue worktree/branch]
      FC2 --> FC3[Report checklist with fresh evidence]
      F2 -- No --> FM1[Confirm plan unless auto-approved]
      FM1 --> FM2[Find issue worktree; commit staged changes if needed]
      FM2 --> FM3[Rebase via wt-rebase; fast-forward merge]
      FM3 --> FM4[Draft and review implementation knowledge]
      FM4 --> FM5[Record lessons; clean host, worktree, and branch]
      FM5 --> FM6{Closure approval recorded?}
      FM6 -- No --> FY[Stop without setting done]
      FM6 -- Yes --> FM7[Set done and report evidence checklist]
    end

    subgraph Rename[ rename: rename existing issue artifacts ]
      R --> R1[Require from/to keys; verify target issue and old artifacts]
      R1 --> R2{Pre-flight and spec ownership unambiguous?}
      R2 -- No --> RX[Stop with zero mutations]
      R2 -- Yes --> R3[Rename existing branch/worktree/workspace via adapter]
      R3 --> R4[Move spec; update issue-specific tracked references]
      R4 --> R5[Verify artifacts, references, host state, and tests]
    end
```

## Command ownership

| Command | Main outcome | Key stop gates |
| --- | --- | --- |
| `new` | Creates a reviewed Kanpal issue and its dependencies. | Full draft confirmation; separate decision before planning. |
| `plan` | Produces an approved specification in the exact issue-key worktree, then moves the issue to `todo`. | Issue must be `backlog`; worktree/runtime/context must verify; discovery and each spec phase need explicit approval. |
| `start` | Implements an issue in the existing issue worktree and moves it to `in-review`. | Existing linked worktree and exact branch; approved requirements, design, and tasks by default, or a compatible `/goal` provider with `--no-spec`. |
| `finish` | Merges and closes an issue, or cancels it and cleans up. | Merge path requires reviews, evidence, and closure approval; cancellation has its own cleanup path. |
| `rename` | Renames an existing issue's local artifacts and tracked references. | New Kanpal issue and old artifacts must verify; destination conflicts or ambiguous spec ownership stop before mutation. |

All host lifecycle operations go through the skill's bundled `lib/host-runtime` adapter. An `unknown` runtime is a stop condition.
