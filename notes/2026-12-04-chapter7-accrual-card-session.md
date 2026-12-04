# Chapter 7 accrual assessment cards

December 4, 2026

## Resume here

Generate the 70 initial assessment cards for publications that need accrual. Use the [single-column Hiranrat preview](../output/accrual-assessment-cards/previews/hiranrat-2021-single-column.png) for the layout. The batch generator and the 70 cards are still pending. The existing keyword generator combines keywords into publication verdicts, so its current output does not implement this initial review format.

The 70 are the remainder of the 191 Chapter 6 at-risk publications after excluding the 121 cases with one citation sentence and at most one keyword match. The remainder contains 40 publications with multiple citation sentences and 30 with multiple matches in one sentence. The updated script-phrase matcher preserves membership of both groups.

## Card design

- Save the cards under `output/accrual-assessment-cards/`. The initial cards are inputs to the later accrual analysis.
- Use one column. Give each citation sentence its own section with the citation-context ID, highlighted keyword cues, a short scope note, and the relevant reasoning diagrams.
- Place each diagram with the sentence that triggered it. Distinguish a keyword cue from evidence that establishes the diagram's premise. For Hiranrat CC365, the averaging diagram and the other-step diagram flagged by DFT both belong with CC365. The DFT match describes the shielding values, while reference 25 follows the averaging operation.
- Incorporate the new Python-script support diagram with the sentence that mentions the script. The Hiranrat preview predates this diagram. CC366 is its worked example.
- Leave the publication verdict blank. Use these initial cards to document patterns in the human review, then conduct the corresponding AI analysis and compare the two before formulating the accrual rules.

## Python-script evidence

The [matcher](../scripts/generate_keyword_assessment_cards.py) recognizes the full phrases `Python script` and `Python scripts` case-insensitively. It drops standalone `script` and retains `Script D` as a separate cue. The historical JCDL dictionary remains documented separately. The seven DOI cases discussed were O’Donnell (`1c01014`), Jin (`2c00151`), Prebble (`2c01140`), Baxter (`3c00139`), Mandelare (`8b00024`), Liu (`s41596-018-0091-9`), and Li (`2100359`). O’Donnell’s mention of updated scripts is in the longer citation-context dataset and its publication is outside the Chapter 6 at-risk set.

The agreed schema is `MentionPythonScript(y)` defeasibly supporting `Use(y,z)`, where `z` is the Boltzmann-weighted averaging step. The existing `r_{2b}(y,z)` then defeasibly connects step use to `UP(z,y)`. The scope and implementation evidence can affect the assessment. In Hiranrat CC366, the phrase establishes the new support premise and the stated geometry-validation task supplies the separate premise for the existing `b_1` rebuttal. The initial card leaves their interaction for accrual analysis.

The [v3 Python-script figure](../output/defeasible-reasoning-v3/python-script.png) and its [editable TikZ source](../scripts/diagram-sources/chapter-7-python-script.tex) are available. The earlier [citation-context interaction note](2026-12-03-chapter7-citation-context-interactions.md) records the strict exception for separately scoped citation occurrences.
