# Chapter 7 citation-context interactions

December 3, 2026

## Where we left off

The Chapter 7 draft now states a strict exception for separate citation occurrences and illustrates it with the Tzirakis and Alberti assessment card. Four composite schemas are available for review as standalone figures. Start the next session with the **averaging and other steps composite** and compare it with the Hiranrat card, where the two citation scopes are particularly clear.

## Agreed rule

Keep the existing Chapter 6–7 predicates and rule names. In the standalone schemas, the averaging-specific citation supports (mathrm{Use}(y,z)), and (b_1(y,x,z)) rebuts that same claim by concluding (
egmathrm{Use}(y,z)).

When the chapter’s two scope predicates are established by **separate citation occurrences**, apply the strict exception:

[
mathrm{StepScopedToBoltzmann}(y,x)
land mathrm{ScopedToOtherSteps}(y,x,z)
	o
eg b_1(y,x,z).
]

The exception undercuts the application of (b_1). The averaging-specific citation still supports (mathrm{Use}(y,z)) defeasibly, and (r_{2b}(y,z)) still defeasibly connects step use to (mathrm{UP}(z,y)). Two occurrences can have different scopes even when they cite the same bibliography entry. Applying the exception requires a reading of citation scope. The card’s word matches flag places to check.

The paragraph and the Tzirakis example are in [7-contribution-4.tex](../dissertation/chapters/7-contribution-4.tex). The figure embedded there is the [300 dpi keyword card](../dissertation/img/keyword-assessment-cards/tzirakis-alberti-2015.png).

## Four cases to review

| Publication | DOI | Interaction |
| --- | --- | --- |
| Tzirakis and Alberti (2015) | `10.3998/ark.5550190.0016.307` | Contexts 2–4 explicitly connect the scaling factors to WJH. If the separate citation in context 1 also covers WJH averaging, the strict exception applies. |
| Spaltenstein et al. (2019) | `10.1021/acs.joc.8b03028` | Context 1 reports protocol adoption. Context 2 specifies adapted Boltzmann averaging. DFT appears in the averaging sentence as part of the workflow, so the keyword cue alone gives no basis for (b_1). |
| Hiranrat et al. (2021) | `10.3390/md19020095` | Context 1 places reference 25 after the averaging operation. A separate occurrence in context 2 describes modified scripts for geometry validation. This is the clearest candidate for the strict exception. |
| Del Valle et al. (2016) | `10.1055/s-0042-111393` | The separate MAE citation and the possible averaging citation fit the same interaction. The grouped references in context 1 leave the attribution of averaging less clear. |

## Figures and assessment cards

The [alternate schema folder](../dissertation/img/defeasible-reasoning-alt/) contains the standalone diagrams without boxed rule summaries and with a solid rebuttal arrow. The [original schema folder](../dissertation/img/defeasible-reasoning/) preserves the earlier versions.

- [Averaging and other steps](../dissertation/img/defeasible-reasoning-alt/interaction-averaging-and-other-steps.png) shows the strict exception undercutting (b_1).
- [Protocol and averaging](../dissertation/img/defeasible-reasoning-alt/interaction-protocol-and-averaging.png) shows direct support for step use and indirect support through (r_4).
- [Protocol and other steps](../dissertation/img/defeasible-reasoning-alt/interaction-protocol-and-other-steps.png) shows protocol-use support alongside a rebuttal of step use.
- [Introduction only and averaging](../dissertation/img/defeasible-reasoning-alt/interaction-introduction-only-and-averaging.png) shows (u_3) undercutting (r_{2a}) while the averaging citation directly supports step use.

The [40 multi-context PNG cards](../output/keyword-assessment-cards/multi-context-png/) contain the numbered citation sentences, keyword highlights, publication-level keyword verdicts, and the alternate standalone diagrams. The composite schemas remain standalone. The earlier [40-case accrual table](../output/keyword-accrual/multi-context-analysis.html) is exploratory and predates the agreed exception.

## Resume here

Review the four composite diagrams and decide which to embed in Chapter 7 or on selected cards. Then establish the evidence required to assign citation scope in each of the four examples before implementing the strict exception in the card generator. A separate question is whether evidence of a corrected script should undercut (r_{2b}(y,z)), which connects step use to propagation.

Regenerate the figures and the 40 cards from the repository root:

```sh
python3 scripts/generate_reasoning_diagrams.py --alt
python3 scripts/generate_reasoning_diagrams.py --composites
python3 scripts/generate_keyword_assessment_cards.py --format png --multi-context-only \
  --output-dir output/keyword-assessment-cards/multi-context-png
```

The card generator uses `data/data_all.csv`, extracted from `ML_input_data/data_all.csv` in [Zenodo record 14166498](https://zenodo.org/records/14166498). The sentence field supplies one sentence per citation-context row.
