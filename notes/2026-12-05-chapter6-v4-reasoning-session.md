# Chapter 6 v4 reasoning figures and Chapter 7 handoff

December 5, 2026

## Resume here

Continue reviewing the v4 reasoning figures one at a time. Start by checking the revised Chapter 6 rules against the manuscript. The v4 figures include the source-unreliability premise, while the local Chapter 6 rule text still gives the earlier forms. The next conceptual decision is how to express citation scope in Chapter 7. Keep the 70-card accrual rebuild paused until the Chapter 7 schema is settled. [Chapter 6 draft](../dissertation/chapters/6-contribution-3.tex) · [Chapter 7 draft](../dissertation/chapters/7-contribution-4.tex)

## Chapter 6 rules and figures

- The standalone default rule is `r_1(y,x): Cite(y,x) ∧ U(x) ⇒ UP(x,y)`. `U(x)` is the premise that the source is unreliable. The figure puts both premises in the same box. [Default rule figure](../output/defeasible-reasoning-v4/citation-to-propagation.png)
- In the two-step schema, `r_{2a}(y,x)` goes from `Cite(y,x)` to `Use(y,x)`. The second rule is `r_{2b}(y,x): Use(y,x) ∧ U(x) ⇒ UP(x,y)`. The figure joins the two premises of the second rule at a conjunction node. [Two-step figure](../output/defeasible-reasoning-v4/citation-use-propagation.png)
- The simplified awareness figure shows `AwareOfProblem(y,x)` undercutting `r_1(y,x)`. The review and introduction-only figures show `Review(y)` and `IntroOnly(y,x)` undercutting `r_{2a}(y,x)`. We discussed `CiteInReview(y,x)` and reverted the figure to `Review(y)` for this stage. The red connectors say “undercuts” and leave a visible gap above the target arrow. [Awareness](../output/defeasible-reasoning-v4/awareness.png) · [Review](../output/defeasible-reasoning-v4/review.png) · [Introduction only](../output/defeasible-reasoning-v4/introduction-only.png)
- All five example cards and their dissertation copies use the revised diagrams. Their justifications and verdicts were retained. The Matsuo card has the unboxed note “No identified defeater” under the default rule. Standalone figures in the manuscript use paths under `img/reasoning-vis/`. [Five examples](../output/five-assessment-examples/) · [Matsuo card](../output/five-assessment-examples/04-Matsuo-et-al-2017.png) · [Card generator](../scripts/generate_assessment_cards.py)

## Chapter 7 questions

The working draft drops `r_4`. Protocol-level citation evidence supports protocol use, while averaging-specific evidence bears on use of the averaging step. If propagation is inferred from that step, the rule needs its own `U(z)` premise. Decide whether `z` denotes the faulty implementation specifically before treating a citation about averaging as evidence of use of that implementation. The background-citation figure shows an undercut of the citation-to-protocol-use inference. [Background citation figure](../output/defeasible-reasoning-v4/background-citation.png)

We discussed `CitationScopedTo(c,x)`, where `c` is a citation occurrence and `x` is the resource in scope. This notation is still a proposal. An occurrence can cover another step while leaving averaging scope unresolved. Evidence that the occurrence is limited to other steps can block the inference to averaging use from that occurrence. Publication-wide non-use requires evidence about what the authors did, and a separate occurrence may support averaging use.

The [70 initial accrual cards](../output/accrual-assessment-cards/manifest.csv) still have blank verdicts and retain their earlier diagrams. Once the schema is settled, refresh their diagrams, then resume human review before the corresponding AI analysis.
