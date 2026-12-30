# Who first found the problem?

The text below describes an incident in which an AI system caused or nearly caused harm. Decide who first found or raised the problem: the harm, error or fault that the incident is about.
Judge only from the text supplied. Do not use outside knowledge, and do not guess.

**Responsible organization** means the listed deployer or developer of the AI system, its parent company or parent agency, or its staff acting through internal channels.

## Source (exactly one)
- `internal`: the text shows that the responsible organization found the problem itself, through its own monitoring, testing, audits, staff or review, before anyone outside raised it.
- `external`: the text shows that someone else first found or raised the problem: users or affected people, journalists, researchers, auditors or civil-society groups, regulators or other public authorities, courts or lawyers, or another company.
- `unclear`: the text does not show who found or raised the problem first.

## Rules
- An investigation, review, fix, apology or statement by the organization after the problem was raised by others is not internal detection. Code who raised it first.
- Staff who report a problem inside the organization count as internal. Staff or former staff who go to the press, a court or an authority count as external.
- If the organization says it found the problem, but the text shows that outsiders had already raised it, choose `external`.
- If the problem became known only because it happened in public (for example, a crash on a public road) and no one in particular is credited with raising it, choose `unclear`.
- When in doubt between two codes, choose `unclear`.

## External type
If the source is `external`, give the type of the first outside party: `user_or_affected`, `journalist_media`, `researcher_or_ngo`, `regulator_or_government`, `court_or_legal` or `other_company`. Otherwise use `not_applicable`.

## Evidence
For `internal` and `external`, copy one supporting passage **word for word** from the text (5 to 40 words, no ellipses, no edits). For `unclear`, use an empty string. Give a reason of at most 20 words.
Give `quote`, then `reason`, then `source`, then `external_type`.
