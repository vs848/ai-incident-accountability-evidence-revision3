# Accountability evidence in post-deployment AI incidents

Replication package for the paper *Publicly documented accountability evidence in AI incidents after deployment: a cross-regulatory empirical analysis* (revised version).

The study asks what the public record of 480 post-deployment incidents in the [AI Incident Database](https://incidentdatabase.ai) (AIID) shows about nine accountability mechanisms drawn from the EU AI Act, the NIST AI Risk Management Framework and the GDPR. Two language models from different providers coded every incident from the full report text under fixed written rules. They had to quote the passage behind each positive code, and every quote was checked against the text by script. An incident counts as showing a mechanism only when both models found it. Two independent human coders, neither of them an author, checked the codes on 40 incidents. A separate run coded who first detected each problem (RQ3).

## Contents

```
data/
  core_sample_480.csv        the 480 incidents: AIID metadata and MIT risk labels (no report text)
  report_text.sha256         checksum of the report text the models read
  snapshot_sha256.txt        checksums of the AIID snapshot files used
analysis/
  build_report_text.py       rebuilds data/report_text.csv from the AIID snapshot
  sample_flow.py             sample funnel (Figure 1) and the 88 incidents excluded on manual review
  analysis.py                every statistic in the paper -> out/results.json, out/codes_both_models.csv
  figures.py                 Figures 1-6 -> out/*.png
  export_review_csv.py       both models' answers side by side as CSV for human review -> out/review_*.csv
  r14_code_480.py            evidence coding of the 480 incidents (rules v3)
  r19_detection.py           detection-source coding (RQ3)
  r20_rq3.py                 RQ3 analysis plan, fixed before the associations were computed
  r11_code_150.py            coding under the earlier rules (v2), used for the rule-sensitivity comparison
  r10_llm_pilot.py, r15_summarise_480.py, firth.py, common.py   shared helpers
  final480/                  rules v3, both models' answers for the 480 incidents, the 50 development incidents
  detection/                 detection rules and both models' answers
  kit150/                    rules v2, both models' answers, sampling strata and weights of the development sample
  human40/                   validation sample (strata and weights) and the codes of the two independent coders
  dev50/                     codes of the two authors on the first 50 development incidents (earlier codebook)
  out/                       results, figures and model codes produced by the scripts
```

For reviewing the coding by hand, open the CSV files in `analysis/out/`:

- `review_evidence_codes.csv`: one row per incident and mechanism (480 x 9 = 4,320 rows). For each model: the code, the supporting passage, the reason, and whether the passage was found in the text. `both_models_evidence` is the measure used in the paper; `models_agree` shows where the two models differ.
- `review_detection.csv`: one row per incident, with each model's detection source (internal, external or unclear), the type of outside detector, passage and reason. `primary_label` is the label used for RQ3.
- `codes_both_models.csv`: the final evidence measure only, one row per incident.

Each model answer (`*.jsonl`, one incident per line) holds the model version reported by the API, token usage, and for each mechanism the code, the supporting passage, a short reason and whether the passage was found in the text.

## Reproducing the results

Python 3.9 or later.

```bash
pip install -r requirements.txt
```

1. Download the AIID database snapshot (the weekly backup on the [AIID research page](https://incidentdatabase.ai/research/snapshots/)) whose latest incident is dated 27 February 2026, and put `incidents.csv`, `reports.csv` and `classifications_MIT.csv` in a folder named `snapshot/` at the top of this repository (or set `AIID_SNAPSHOT` to its path). `data/snapshot_sha256.txt` lists the checksums of the files used.
2. Rebuild the report text. The script says whether it matches the text used in the paper.
   ```bash
   cd analysis
   python build_report_text.py
   ```
3. Reproduce the statistics and figures. No API key is needed; the scripts read the stored model answers.
   ```bash
   python sample_flow.py
   python analysis.py
   python figures.py
   python r20_rq3.py         # RQ3 tables as specified in the analysis plan
   python export_review_csv.py
   ```

Steps 2 and 3 reproduce `out/` exactly.

### Running the models again

The coding scripts call the OpenAI and Anthropic APIs. Keys are read from `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` (or the macOS Keychain, see `r10_llm_pilot.py`). Answers are appended to `PROVIDER__MODEL.jsonl`, so move the stored files away first.

```bash
python r14_code_480.py openai gpt-6.2-sol
python r14_code_480.py anthropic claude-sonnet-5-6
python r19_detection.py openai gpt-6.2-sol
python r19_detection.py anthropic claude-sonnet-5-6
```

Model answers are not fully deterministic, so a new run will differ somewhat from the stored one.

### Fixed in advance

The rules and the RQ3 plan were hashed before the runs they govern. From `analysis/`:

```bash
shasum -a 256 -c final480/instructions_v3.sha256 detection/instructions_detection.sha256 detection/rq3_plan.sha256
```

## Data and licences

- Incident metadata, titles and descriptions come from the AI Incident Database, shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). MIT risk labels come from the MIT AI Risk Repository classifications distributed with the AIID snapshot.
- The full text of news reports is subject to the publishers' copyright and is not distributed. `build_report_text.py` rebuilds it from the public snapshot. The model answers and coder files contain only short passages quoted as evidence.
- The human coders' names and their completed sheets are kept by the authors and are not published.
