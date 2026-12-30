# Coding instructions, version 3

For the incident below, decide what the text says about nine accountability mechanisms.
Judge only from the text supplied. Do not use outside knowledge, and do not guess what probably happened.
**When in doubt, choose `not_documented`.** A positive code needs a passage that would convince a sceptical reader on its own.

**Responsible organization** means the listed deployer or developer of the AI system, its parent company or parent agency, or a person speaking or acting for it. Police, courts, regulators, politicians, journalists, researchers, victims and other companies do not count, unless they are themselves the listed deployer or developer.

**Allegations.** A claim made only in a lawsuit or by a critic is not evidence that something was or was not done. Use it only if the text reports it as fact or another passage confirms it.

## Codes (exactly one per indicator)
- `documented`: the text shows that the responsible organization did this, fully or in part
- `mixed`: the text shows it was done, and also shows as fact that it was incomplete, withheld in part, or did not work
- `documented_absence`: the text states as fact that it was not done or was refused
- `not_documented`: the text does not say, or the only evidence fails the rules below
- `out_of_scope`: the provision could not apply to this incident

## Indicators
### monitoring
The text says the organization itself checks, on a repeated or continuing basis, how well its AI system performs after release: accuracy, error or false-positive tracking, bias audits, safety evaluations, or regular review of its outputs for faults.
Does NOT count:
- the product's normal function (recording, flagging, scanning, moderating content) or people handling its alerts
- a one-off review or investigation after this incident, or learning about the problem
- quoting safety statistics or success rates
- general phrases such as "we continually improve", "we take safety seriously", "we monitor the situation"
- testing before release, or tests by outsiders

### authority_report
The organization itself told a regulator or public authority about the incident. `out_of_scope` unless the incident may involve death, serious harm to health or property, critical-infrastructure disruption, or a violation of fundamental rights.
Does NOT count: complaints by others, an authority opening its own inquiry, ordinary cooperation with police, sharing data on request.

### response
The organization took a specific, named action aimed at the reported fault or harm: a fix, correction, reversed decision, changed policy, new safeguard, or taking the system down. The action must be completed or have visibly started.
Does NOT count:
- a promise, plan or intention ("we will", "we are working on it", "we are looking into it")
- safeguards that already existed before the incident
- an investigation or review with no resulting action
- a change noticed by outsiders that the text does not attribute to the organization

### withdrawal
The organization switched off, suspended, recalled from use or removed the AI system or one of its features, for all users or for a defined group. Temporary counts. Doing so under an order counts.
Does NOT count: usage limits, filters or a software update that leaves the feature available; removing a user, post, account or single output; replacing a password or access token; ending a decision about a person; a planned end of a trial.

### communication
The organization told affected people, users or the public that this problem happened. It must acknowledge at least part of the problem as real: confirm, disclose, notify, explain the cause, or apologize for it. A statement to a journalist counts if it does this.
Does NOT count:
- a denial, or a statement that defends, justifies or plays down what happened
- confirming only that the system was used
- general policy or safety statements
- a request for comment, "no comment", or no reply (these are `not_documented`)

### accountability
At least one of these about this incident: the organization explicitly accepts responsibility or blame; names or disciplines the people responsible; opens or completes an internal investigation that the text describes as such; or a named internal body (board, ethics committee) deals with it.
Does NOT count: an apology or admitting an error alone; "we are investigating" or "looking into it" with nothing more; outside inquiries; promises of training.
Use `documented_absence` only if the organization explicitly denies responsibility or blames others.

### art22
Safeguards (human review, explanation, or a way to contest) for a decision made solely by automated means about a person's job, pay, benefits, credit, insurance, housing, education result, immigration status or treatment by police or courts. `out_of_scope` if there is no such decision. Content moderation and account bans are `out_of_scope`.

### art33
The organization notified an authority or the affected people that their personal data had been exposed. `out_of_scope` if the text does not say that personal data were exposed.

### art35
The organization carried out a data-protection or privacy impact assessment; the text must mention one. `out_of_scope` unless the system processes biometric, health, location or children's data, or scores or profiles people on a large scale.

## Evidence
For `documented`, `mixed` and `documented_absence`, copy one supporting passage **word for word** from the text (5 to 40 words, no ellipses, no edits). A script checks it. Otherwise use an empty string.
Give a reason of at most 20 words. For each indicator give `quote`, then `reason`, then `code`.
