# Owner runtime GO for Run 02

Approve one execution of `launch.ps1 -Mode Runtime -ManifestSha256 <frozen SHA-256>` as printed in the handoff. The approval applies to the exact reviewed and frozen Run 02 files and original input identities.

- Use authenticated ChatGPT routing and `gpt-6.1-sol` / high for Planner and Reviewer. Runtime requires a known remaining usage reading of at least 20%. Provider acceptance will be tested on the actual first planning request.
- The outer process-tree watchdog starts before Python launch and initiates termination at 3,600 seconds. Termination and evidence recording may add shutdown time. The driver also bounds each SDK call by the remaining wall time and 240 seconds. The planning project has a 60-minute native deadline. The final Reviewer has at most 40 minutes within the same outer wall limit.
- At most 22 SDK calls and at most **12 total charged Core operations** across planning and review, using the stricter interpretation of the stated limits. The Reviewer budget is at most ten and at most the charges left after planning. If the full packet and grading call will not fit, preserve the packet and stop. No budget extension or model substitution is in scope.
- Stop new turns when aggregate observed latest per-thread usage reaches 400,000 tokens. This threshold is checked after previous responses and may be exceeded by the final submitted turn. An unavailable token count remains unmeasured. The allowed transport uses the existing ChatGPT entitlement.
- Create `<printed runtime root>\STOP` to halt new submissions. Existing Core checks STOP/deadline around reservation and the trial checks STOP before transport. An already submitted operation may remain uncertain and must be preserved. Scope covers planning, reconstruction and independent grading in fresh disposable state.

The private rubric remains in the denied repository and enters only the final Reviewer prompt path. Executable changes or changed input identities invalidate this freeze and require renewed static review. A preflight success authorizes preparation completion only. Explicit owner runtime GO remains required by section 14 of the attached Run 02 request.
