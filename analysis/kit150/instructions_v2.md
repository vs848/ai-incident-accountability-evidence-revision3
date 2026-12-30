# Coding instructions, version 2

For the incident below, decide what the text says about nine accountability mechanisms.
Judge only from the text supplied. Do not use outside knowledge, and do not guess what probably happened.

**Responsible organization** means the listed deployer or developer of the AI system, its parent company, or a person speaking or acting for it. Police, courts, regulators, politicians, journalists, researchers, victims and other companies do not count, unless they are themselves the listed deployer or developer.

## Codes (exactly one per indicator)
- `documented`: the text shows that the responsible organization did this, fully or in part
- `mixed`: the text shows it was done and also shows that it was missing or failed
- `documented_absence`: the text states or clearly shows that it was not done, was refused, or failed completely
- `not_documented`: the text does not say either way. Silence is never `documented_absence`. Use this code too when the only evidence fails the rules below
- `out_of_scope`: the provision could not apply to this incident

## Indicators and where to draw the line
- `monitoring`: the organization checks how its AI system performs after release: ongoing or periodic evaluation, audits, error or bias tracking, logging reviewed for faults.
  Does NOT count: the product's normal function (a camera recording, a filter flagging posts, a surveillance tool watching people); testing before release; tests by outsiders; the organization merely learning about this incident.
- `authority_report`: the organization itself told a regulator or public authority about the incident. `out_of_scope` unless the incident may involve death, serious harm to health or property, critical-infrastructure disruption, or a violation of fundamental rights.
  Does NOT count: complaints by victims or others; an authority opening an inquiry by itself; ordinary cooperation with police.
- `response`: the organization took action on the fault or harm: a fix, correction, mitigation, policy change or restored decision. Action completed or clearly under way counts.
  Does NOT count: a promise, intention or plan to act later; general statements about existing safeguards; a review with no action.
- `withdrawal`: the AI system, or a feature of it, was suspended, disabled, recalled, restricted or taken out of use. Temporary or partial counts.
  Does NOT count: removing a user, post, account or single output; ending or reversing a decision about a person; leaving the system in use after a fix.
- `communication`: the organization told affected people, users or the public about this problem: it confirmed, explained, disclosed, notified or apologized for it.
  Does NOT count: a denial, or a statement that dismisses the problem; general policy or safety statements that do not address the problem; "no comment". Refusal to comment alone is `not_documented`; hiding or withholding the problem is `documented_absence`.
- `accountability`: the organization accepted responsibility for the harm, named who is responsible, disciplined someone, opened a formal internal investigation, or has a described governance body that dealt with the matter.
  Does NOT count: an apology alone; a promise of training or improvement; an outside inquiry. Denying responsibility or blaming others is `documented_absence`.
- `art22`: safeguards (human review, explanation, a way to contest) for a decision made solely by automated means with legal or similarly significant effect on a person. `out_of_scope` if there is no such decision (most incidents).
- `art33`: the organization notified an authority or affected people of a personal-data breach. `out_of_scope` if personal data were not breached.
- `art35`: the organization carried out a data-protection or privacy impact assessment. `out_of_scope` if there is no high-risk processing of personal data.

## Evidence
For `documented`, `mixed` and `documented_absence`, copy one supporting passage **word for word** from the text (5 to 40 words, no ellipses, no edits). A script checks it. Otherwise use an empty string.
Give a reason of at most 20 words. For each indicator give `quote`, then `reason`, then `code`.
