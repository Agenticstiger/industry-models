# STATE: <pack> industry model

Updated <YYYY-MM-DD> by <who or which model>. Read this whole file before acting. It is the hand-over: it must let a new
session, or a different AI, continue without loss of traction.

## 1. Verified state (re-check, do not trust)
- Repo: `Agenticstiger/industry-models`, `main` at `<sha>` (from `git fetch` on <date>).
- Pack: <N> products (<b>/<s>/<g>), <D> domains, <SD> subdomains, <U> use cases; fluidVersion <v>; Forge Engine <v>.
- Gates: validate <pass/fail counts>; check_repo <PASS>; check_semantics <errors>; OSI <valid>; check_packs <0>; tests <ok>.

## 2. Release plan (the fast-to-website rule; SKILL.md "Releases (R1 and R2)")
Stages are the work; releases are what the website shows. P1 = R1, P2 = R2, P3 = Backlog in the taxonomy's `priority`.
Reports to the sponsor use S and R only.

| Stage | What it does | Delivers | Review point | Effort estimate | When |
|---|---|---|---|---|---|
| **S1 Blueprint** | Phases 0 to 3: frame, research, domains, the full taxonomy with each row's release, the lens review, every id frozen for R1 and R2, R1 closed under its inputs | dossier, `taxonomy.json`, `products_index.txt`, `ids_frozen.json`; no website change | <what the sponsor reviews> | <n> | <dates> |
| **S2 Build R1** | Phases 4 to 8 for R1, with the leaner review plan | **R1**: every domain and every sector ring populated, 100 use cases, gates green; live on the sponsor's word | <the local preview> | <n> | <dates> |
| **S3 Build R2** | the R2 products, the deferred reviews, the restored use-case references, the re-bindings, the website update, Phase 9 | **R2** on the website | <the R2 preview> | <n> | <dates> |

- Counts: R1 <n> products, R2 <n>, Backlog <n>. Completing R1 later costs about <n> of rework (the rule
  asks for little).
- Skipped in R1, folded into S3: <the deferred review depth, for example split-cluster reviews, more use-case reviewers>.
- **Clean-up reminder** (created in the same turn as the R1 offer): tracker note `<name>`; scheduled reminder `<id>` (or
  "none fits, because ..."); date <YYYY-MM-DD>; covers R2, the Backlog, the deferred reviews and the website update.

## 3. Phase and gate status
| Phase | Status | Gate result | Evidence |
|---|---|---|---|
| 0 Frame | | | |
| 1 Research | | | |
| 2 Sectors and domains | | | |
| 3 Taxonomy | | | |
| 4 Contracts | | | |
| 5 Standards and semantics | | | |
| 6 Use cases | | | |
| 7 Assemble | | | |
| 8 Publish | | | |
| 9 Improve the skill | | | |

## 4. In flight (only what is verifiably running)
- <worker or job, launched when, output path, how to check, how to relaunch>
- Batch-to-agent map (written in the same step as each launch; relays name the batch): | batch | agent | launched | products |

## 5. Open issues, ranked
1. <issue, impact, proposed fix, who decides>

## 6. Decisions taken (with who decided and when)
- <decision>

## 7. Slips to re-check
- <anything reported but not verified>

## 8. Environment notes
- <Python and engine versions, paths, caches, credentials needed (never the values)>

<!-- PAUSE POINT block: copy it as the next numbered section before any planned stop (reference/08 section 3g). -->
## <n>. PAUSE POINT (<YYYY-MM-DD hh:mm>)
<Who paused, why, and for how long.> Backup: work-in-progress commit `<sha>` pushed to `<working branch>`, never main
(the gates of a half-built release do not pass).

**Done so far**
- <each finished step, with its output path and gate result>

**Running at the pause** (resume each by SendMessage to its agent id; relaunch from its prompt file only if it cannot
resume or left no output)

| Worker | Agent id | Prompt | Output | Done when |
|---|---|---|---|---|
| <R14 cluster review> | <id> | `<prompt path>` | `<log path>` | <the log exists and the checker is green> |

**Next, in order** (each step needs no conversation history)
1. <step, command, expected result>
