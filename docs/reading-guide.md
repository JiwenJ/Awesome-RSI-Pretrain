# Reading guide

[← Timeline](../README.md#papers-and-resources) · [Topic index](../README.md#browse-by-topic) · [Papers by venue](venues.md)

## Suggested reading

Start with [No Second Run](https://arxiv.org/abs/2611.10719). A team training one large model cannot afford to rerun the whole project after every change. Which decisions can it test on a smaller scale, and which results can it trust when it scales up?

| Question | Read these together | What to look for |
| :--- | :--- | :--- |
| What is actually improving? | [autoresearch](https://github.com/karpathy/autoresearch) · [Bilevel Autoresearch](https://arxiv.org/abs/2603.23420) · [AIDE²](https://arxiv.org/abs/2609.26457) | In the first system, the agent edits a training script. In the second, another agent changes the search procedure. In the third, a successful edit changes the researcher that proposes the next edit. |
| Can an agent choose the training data? | [AutoData](https://arxiv.org/abs/2609.19754) · [DataOrchestra](https://arxiv.org/abs/2607.24717) · [RegMix-D](https://aclanthology.org/2026.findings-aacl.84/) | Compare a program that ranks documents, a policy that edits individual examples and a schedule that changes source proportions during training. Each consumes different feedback. |
| Can a learner generate its own curriculum? | [Self-Play Pretraining](https://arxiv.org/abs/2609.30063) · [Released checkpoints](https://huggingface.co/nourya-cohen/solomonoff-paper) · [Independent compression study](https://doi.org/10.5281/zenodo.23058002) | Ask what the learner predicts on natural data and what a simple baseline already predicts. The answer depends on the test distribution and the scoring convention. |
| Can a discovery survive a larger run? | [AIRA](https://arxiv.org/abs/2605.15871) · [MoE autoresearch](https://chang-han-chen.github.io/blog/moe-speedrun-scaling/) · [Delphi](https://marin.community/blog/2026/05/11/delphi/) | Track how the search narrows as models get larger. Check whether the final rung was used to fit the prediction or reserved for testing it. |
| When should an agent reject a good score? | [Beneath the Diff](https://aclanthology.org/2026.emnlp-main.1029/) · [FalseLead](https://arxiv.org/abs/2612.23467) · [Forking](https://arxiv.org/abs/2610.00394) | A change can exploit a repeatedly queried metric, inherit an incorrect conclusion or fail after the data starts repeating. Each calls for a different control. |
| What survives a full training pipeline? | [PreTrainBench](https://pretrainbench.org/blog/can-agents-automate-pretraining/) · [Mini-Frontier-Lab](https://arxiv.org/abs/2612.17333) · [INTELLECT-5-mini](https://www.primeintellect.ai/pretraining) | Compare the agent’s responsibility for the final checkpoint, the handoff between stages and the human decisions still required in a large run. |

中文读者可以先读[《从 AI4AI 到 RSI》](https://bitwjg.github.io/posts/2026-08-25-ai4ai-to-rsi.html)了解研究背景，再看 [801 预训练解读](https://aiorang.com/article/kWmOhBG.html)和 [Qiushi Engine 中文实验报告](https://github.com/Oxelra-AI/Qiushi-Engine-Babylm-Research/blob/main/reports/zh/qiushi-engine-babylm-report-zh.pdf)。前者讨论大规模训练中哪些决策能反复验证，后者记录小数据预算下的实验如何影响后续设计。

## Comparing experiments

Read the evaluator before the leaderboard. A lower loss after five minutes and fewer steps to reach a target loss answer different questions.

| Setting | Fixed by the experiment | Measured outcome |
| :--- | :--- | :--- |
| [Karpathy’s autoresearch](https://github.com/karpathy/autoresearch/blob/master/program.md) | Five minutes of training per attempt and a shared evaluation procedure | Validation bits per byte (BPB), lower is better |
| [NanoGPT optimizer track](https://www.primeintellect.ai/auto-nanogpt) | Training task, target loss and allowed optimizer edits | Steps to reach the target |
| [Parameter Golf](https://github.com/openai/parameter-golf) | Training budget and a 16 MB cap covering code and weights | BPB on the prescribed validation data |
| [Data mixture search](https://huggingfacem4-vlm-data-autoresearch.hf.space/) | Model, training code, evaluation and a total search budget | Aggregate performance of the selected mixture |
| [PreTrainBench](https://pretrainbench.org/blog/can-agents-automate-pretraining/) | 24 hours and two machines with eight H100s each | Quality of the final base model produced by the agent |

For a fair comparison, record the following alongside each reported gain.

1. **Search cost.** Count failed runs, parallel workers, model calls and any proxy training. Report the cost of training the chosen recipe separately.
2. **Selection and evaluation.** Record how often the agent saw each metric. Freeze the winner before using a fresh holdout. Distinguish the best trial, the final trial and a fresh rerun.
3. **Transfer.** Track tokens, model size, device, precision, data order and seeds. State which settings changed from the search to the confirmation run.
4. **Recursion.** Identify the artifact that survives into the next iteration. It might be a model checkpoint, a sampling program, an experiment log or the research agent’s own code. Test a modified researcher on new tasks with a matched budget.

## Scope and inclusion policy

**RSI** means recursive self-improvement. A strict example changes the procedure responsible for future improvements and evaluates that change. The collection also follows the pretraining experiments needed to study this idea. A paper’s presence here does not establish that it demonstrates recursive gains.

- **Core** covers autonomous pretraining experiments, benchmarks that require agents to train models, searches that revise executable recipes or data pipelines, and synthetic curricula that adapt to the learner.
- **Related** covers enabling techniques and controls, including learned optimizers, adaptive data mixing, transfer across model sizes, training infrastructure and methods for detecting selection errors. Some test only one component of the training process.
- **Survey** provides background on the research field. **Resource** identifies a distinct article, benchmark, release, tutorial or experiment record. Independent implementations are credited to their own maintainers.

A resource must explain a pretraining decision, document an experiment or provide a useful test of the research process. Generic agent frameworks, inference-only self-reflection, ordinary post-training studies and papers that only mention pretraining are outside the main scope. A mixed-stage study can qualify when it contains a distinct pretraining experiment. Withdrawn manuscripts are excluded.

## Date conventions

- For an arXiv paper, use the UTC submission date of v1 from its version history. Keep the versionless URL and record the latest revision separately. The identifier’s month can differ from the v1 date.
- When an older preprint appears at a conference in the review window, show the conference month and the earlier v1 date. For conference-only work, use an official presentation date or the proceedings month. For a standalone preprint, use its publication date.
- For resources, use a dated source page, release, challenge start, commit or repository creation. Git timestamps use UTC. A tracker may use its dated update. The [resource CSV](../data/resources.csv) records the evidence. Month-only dates stay at month precision.
- Merge preprint revisions and venue versions of the same work. If a conference paper reports one part of a larger preprint, describe that narrower scope. The [venue index](venues.md) counts each matched work once.

## Search notes

The first pass covers **2025-12-28 through 2026-12-28**, inclusive. The window describes the search period. The collection retains previously curated entries when the window advances.

- Searched [arXiv](https://arxiv.org/search/) titles and abstracts with combinations of `recursive self-improvement`, `autoresearch`, `auto-research`, `AI research agents`, `nanoGPT`, `nanochat`, `parameter golf`, `optimizer discovery`, `architecture search`, `pretraining data selection`, `data mixing`, `self-play pretraining` and spelling variants. Checked version histories on the individual abstract pages.
- Matched titles and authors against the official [ICLR](https://iclr.cc/virtual/2026/papers.html), [ICML](https://icml.cc/virtual/2026/papers.html) and [NeurIPS](https://neurips.cc/virtual/2026/papers.html) programs, [ACL Anthology](https://aclanthology.org/), and individual workshop pages. The index distinguishes Findings and workshop papers from main tracks. A public submission alone does not establish acceptance.
- Followed links from papers, author repositories, lab posts, technical reports and model cards. Checked that linked implementations contained relevant code. A link check does not reproduce a training result.
- Coverage is selective. Terminology varies across research groups, new submissions can take time to appear and some experiments are documented only in private logs. Missing venue links mean that a publication match has yet to be confirmed here.

## Contributing

Use [papers.csv](../data/papers.csv) for research papers and [resources.csv](../data/resources.csv) for other material. Add one row per work. Include a concise summary of the intervention, feedback and evidence. Use the existing topic names and leave unverified artifact fields empty.

Keep each file in descending date order. Sort same-day entries alphabetically by full title and place month-only entries last. Use `venue_title` for an alternate conference title. The optional `highlight` field supplies the short link in the topic index. Update the review window in [build.py](../scripts/build.py) when conducting a new search.

Run the following from the repository root with Python 3.9 or later.

```sh
python3 scripts/build.py
python3 scripts/build.py --check
```

Commit the CSV changes together with the regenerated README and venue index. The check validates the local data and generated files. Open the original links separately to verify content, dates and repository ownership.
