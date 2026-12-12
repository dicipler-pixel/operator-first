# Review rules

1. **Address.** A bare B212 is ambiguous. Compare the edition, statement and witness. Preserve conflicting historical records. Check proposed IDs for collisions before registration.
2. **Scope.** A finite sweep through 48 cannot support an asymptotic claim. Name the exact range and untested cases. Keep paper grade and formal kernel scope separate.
3. **Regeneration.** Reading a stored receipt twice proves only that the stored bytes agree. Inspect the code first. Run in a fresh disposable checkout, capture exit status and compare the regenerated output with the pinned receipt. Label transcript-only comparisons explicitly.
4. **False controls.** A traceback after a failure message is a crash. Require the expected rejection code, diagnostic and normal completion marker where specified. Include a known-good case and an input that should be rejected.
5. **Evidence.** Check every README citation and include dependencies, manifests and exact commands. A passing hash proves integrity of the listed bytes only. Check for omitted files and stale logs.
6. **Lean.** Record toolchain and Mathlib pins, build output, headline declarations, axiom audit and independent kernel replay separately. A runner that never started supplies no proof evidence.
7. **Preservation.** Compare the old and replacement folders before pruning. Retain unique code, failed tests, raw witnesses, independent replications and credit. Cite the merged or archived location.
8. **Authority.** Recheck the current head, earlier objections and CI. A changed head requires fresh evidence. Authors cannot independently approve their own work. A schema pass never authorizes a merge.
