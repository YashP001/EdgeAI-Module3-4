# Review and handoff checklist

Use this list to review the checked-in evidence before presenting or submitting the project. It distinguishes saved artifacts from work that still requires a team member; a checked-in file alone does not mean every member has reviewed or can explain it.

## Code and evidence review

- [ ] Confirm the team number in the notebook and use the same number for board test windows.
- [ ] Explain the four notebook TODOs: weight quantisation, calibration and layer quantisation, integer forward pass, and QAT fake quantisation.
- [ ] Explain why the plain C path uses float32 for hidden-layer rescaling and how the ESP-NN paths differ.
- [ ] Inspect `results/model_audit.json` and explain the single PTQ8/float prediction change.
- [ ] Compare each model's Python predictions with its board `c` answer array; the saved audit reports 120/120 agreement for all four models.
- [ ] Distinguish stored model size from hypothetical packed-weight size. Low-bit weights are stored in int8 containers here.
- [ ] Review both hardware trials and the notebook's Tasks 7-9 discussion, including kernel-specific answer changes.
- [ ] Confirm that claims about accuracy refer to the synthetic held-out set and not real visitor data.

## Submission handoff

- [ ] Each member reviews the report explanations and contribution section, and can explain the project without relying on the report alone.
- [ ] Record a 3-5 minute video with all four members speaking. Show `INFO` and completed board runs for at least PTQ2 and QAT2.
- [ ] Share the video from Drive with the requested access and verify playback while signed out.
- [ ] Complete the instructor's form once it is available and check that it contains the required report, video link, and repository link.

The repository README is the current status source. In particular, a hardware rehearsal is not the same artifact as the required team video, and no form submission should be inferred from the measured model results.
