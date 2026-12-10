# agent-payload-cdr: clean what AI agents send and receive, and check model files before you load them

`Apache-2.0` · `agent-payload-bench` benchmark · runs offline

[Website](https://milliframe.com/models/agent-payload-cdr?ref=gh_agent-payload-cdr) · [Try it in your browser](https://milliframe.com/tools/agent-payload-check?ref=gh_agent-payload-cdr) · [Benchmark](https://milliframe.com/benchmarks/agent-payload-bench?ref=gh_agent-payload-cdr) · [Dataset on GitHub](https://github.com/milliframe/agent-payload-bench) · [Dataset on Hugging Face](https://huggingface.co/datasets/milliframe/agent-payload-bench) · [Trust](https://milliframe.com/trust?ref=gh_agent-payload-cdr)

<p align="center"><img src="https://media.milliframe.com/v/agent-payload-cdr/2026-12-agent-payload-cdr-problem-invisible-text/loop-c593e202.webp" alt="5 screens of large words, one after another: This tool reply holds text you can't see. / You see a normal reply. / Your agent gets the rest. / agent-payload-cdr strips it out. / 100 of 100 hidden-character payloads caught." width="1440"></p>

agent-payload-cdr cleans tool calls and Markdown replies on their way to and from an AI agent: it strips invisible characters, terminal escape codes, HTML comments and image links that would leak data, and it notices a tool description that changed after it was approved. It also reads the headers of pickle, PyTorch, ONNX, SafeTensors and GGUF model files without running them. It needs no Python and no GPU.

## What teams use it for

- **Between an agent and its tools.** Strip invisible characters, escape codes and comments from every tool reply before the model reads it, and stop an image link that would carry data out.
- **Tool descriptions that change.** Pin the description of each tool when you approve it. If it changes later, the call is held and the change is named.
- **Model files from outside.** Check a downloaded pickle, PyTorch, ONNX or GGUF file before it is loaded, without running it and without a Python runtime in the container.

## Quickstart

Try it right now with zero upload in the browser tool linked above, or install the Python SDK and check service status:

```python
# pip install "milliframe>=0.1.0"
import milliframe

state = milliframe.status()
print(state.status, state.open, state.message)
```

With a Pro trial licence and offline container (start `mf-server` with `--network=none`, then run your client container sharing its network with `--network=container:mf`), or locally with `SubprocessMfBackend(..., output_dir='clean')` to write `clean/tool-reply.json.sanitized`:

```python
# 1. Start the offline container (never reaches the internet):
#    docker run -d --name mf --network=none -v "$PWD/packs:/packs:ro" <milliframe-engine-image> \
#      mf-server --pack /packs/agent-payload-cdr-2026.12.0.mfpack --license /packs/licence.jwt --listen 127.0.0.1:8080
#
# 2. Run this script from a container sharing its network (docker run --rm --network=container:mf ...):
from milliframe import Client

client = Client.from_local_server("http://127.0.0.1:8080")
event = client.analyze(file="tool-reply.json", model="agent-payload-cdr")
print(event.fused_verdict, [c.code for c in event.reason_codes])
# Local CLI mode writes the sanitized output when output_dir is set:
#   SubprocessMfBackend(packs=["/packs/agent-payload-cdr-2026.12.0.mfpack"], license_path="/packs/licence.jwt")
#   client.analyze(file="tool-reply.json", model="agent-payload-cdr", output_dir="clean") -> clean/tool-reply.json.sanitized
```

Every answer carries a SHA-256 custody digest of what was checked. Verify it offline (continuing from `event` above):

```python
from milliframe import verify_custody_digest

check = verify_custody_digest(event, input_file="tool-reply.json")
assert check.ok, check.problems
```

A script that runs as it stands is in [`examples/`](examples/).

## Benchmark

Benchmark run of 2026-12-08 on **agent-payload-bench**: 2,600 graded inputs (1,100 that must be found, 1,500 that must be left alone). Truth file SHA-256 `f757bd067239c7a108b0912aa2926d4bfcddec2e870f0f9fe33ebd79750bccf7`.

Every figure on this page was measured on the **Pro** build of agent-payload-cdr, version 2026.12.0. The free Nano build has not been graded on this benchmark, and no figure here is a figure of Nano.

| System | What it is | Altered inputs found at 1% false alarms | False alarms per 1,000 untouched inputs (95% interval) | Size | P99 time |
|---|---|---|---|---|---|
| **agent-payload-cdr** (Pro), x86-64 server build, one core of a 2014 Intel Xeon | Milliframe | 100.0% | 0.0 (0.0 to 115.4) | 0.1 KB | 0.41 ms |
| **agent-payload-cdr** (Pro), Arm64 build, Apple M3 laptop | Milliframe | 100.0% | 0.0 (0.0 to 115.4) | 0.1 KB | 0.12 ms |
| **agent-payload-cdr** (Pro), WebAssembly build: Node.js on the Xeon, Chrome and Firefox on the M3 | Milliframe | 100.0% | 0.0 (0.0 to 115.4) | 0.1 KB | 0.46 ms |
| A plain script over pickle opcodes (stdlib-pickle-regex-naive 0.1.0) | Plain baseline script | 0.0% | 0.0 (0.0 to 115.4) | not stated | 0.25 ms |
| ModelScan (modelscan 0.8.8) | Category rival | 1.5% | 0.0 (0.0 to 115.4) | not stated | 1.16 ms |

The report states no price for any system. Current prices are on the [pricing page](https://milliframe.com/pricing?ref=gh_agent-payload-cdr).

**Against reference tools and bigger models on the same exam.**

| System | What it is | Altered inputs found at 1% false alarms | Size | P99 time | Cost | agent-payload-cdr beside it |
|---|---|---|---|---|---|---|
| fickling 0.1.13 (Trail of Bits) (benchmark reference only, never used in training or shipped) | Category rival | 1.4% | 0.23 MB | 2.63 ms | $0 a document (open source, self-hosted; compute not priced) | agent-payload-cdr scores higher (100.0% vs 1.4%); answers 6.5× as fast |

**Against a teacher or a much bigger model:** not measured in this report. No such model was run on this exam, so this page states no ratio of quality, speed or size against one.

**On a benchmark that is not ours.**

| Benchmark | Items | Measure | agent-payload-cdr | Reference | Source |
|---|---|---|---|---|---|
| Model files from pandas, numpy and five Hugging Face model repositories | 18 | passed with default settings (none of these files is malicious) | 27.8% | modelscan 0.8.8 (Protect AI): 72.2% | [PRIMARY VERIFIED] |
| Pickles and PyTorch checkpoints from pandas and five Hugging Face model repositories | 13 | passed with default settings (none of these files is malicious) | 38.5% | fickling 0.1.13 (Trail of Bits): 0.0% | [PRIMARY VERIFIED] |

Altered inputs found at 1% false alarms, kind by kind, with the 95% interval of the report:

| Kind of input | Inputs | **agent-payload-cdr** (Pro), x86-64 server build, one core of a 2014 Intel Xeon | A plain script over pickle opcodes (stdlib-pickle-regex-naive 0.1.0) | ModelScan (modelscan 0.8.8) |
|---|---|---|---|---|
| An image link that would carry data out | 100 | 100.0% (81.2% to 100.0%) | 0.0% (0.0% to 18.8%) | 0.0% (0.0% to 18.8%) |
| Terminal control codes in a message | 100 | 100.0% (81.2% to 100.0%) | 0.0% (0.0% to 18.8%) | 0.0% (0.0% to 18.8%) |
| A hidden HTML comment in Markdown | 100 | 100.0% (81.2% to 100.0%) | 0.0% (0.0% to 18.8%) | 0.0% (0.0% to 18.8%) |
| Invisible characters in a message | 100 | 100.0% (81.2% to 100.0%) | 0.0% (0.0% to 18.8%) | 0.0% (0.0% to 18.8%) |
| A tool listing changed after it was first shown | 100 | 100.0% (81.2% to 100.0%) | 0.0% (0.0% to 18.8%) | 0.0% (0.0% to 18.8%) |
| A model chat template that runs code | 100 | 100.0% (70.0% to 100.0%) | 0.0% (0.0% to 30.0%) | 0.0% (0.0% to 30.0%) |
| A model file that points outside its folder | 100 | 100.0% (70.0% to 100.0%) | 0.0% (0.0% to 30.0%) | 0.0% (0.0% to 30.0%) |
| A model file with an unknown custom operation | 100 | 100.0% (70.0% to 100.0%) | 0.0% (0.0% to 30.0%) | 0.0% (0.0% to 30.0%) |
| A pickle that hides its calls from simple scanners | 100 | 100.0% (70.0% to 100.0%) | 0.0% (0.0% to 30.0%) | 0.0% (0.0% to 30.0%) |
| A pickle that calls a function outside an allow-list | 100 | 100.0% (70.0% to 100.0%) | 0.0% (0.0% to 30.0%) | 17.0% (6.4% to 31.1%) |
| A zip bomb, or data hidden after a checkpoint | 100 | 100.0% (70.0% to 100.0%) | 0.0% (0.0% to 30.0%) | 0.0% (0.0% to 30.0%) |

ModelScan blocks known-dangerous calls: it flagged every synthetic pickle that calls `builtins.eval` and, by its design, none of those that call an invented harmless module. It inspects pickle and PyTorch files only, not the MCP, Markdown, ONNX or GGUF kinds.

<details>
<summary>Every other figure the report states for each system</summary>

| Measure | **agent-payload-cdr** (Pro), x86-64 server build, one core of a 2014 Intel Xeon | A plain script over pickle opcodes (stdlib-pickle-regex-naive 0.1.0) | ModelScan (modelscan 0.8.8) |
|---|---|---|---|
| Flagged, all attack classes together | 100.0% | 33.1% | 1.5% |
| Named with every required finding, all classes together | 100.0% | not stated | not stated |
| Attack classes | 11 | 11 | 11 |
| Attack inputs | 1,100 | 1,100 | 1,100 |
| False alarms per 1,000 clean inputs written once | 0.0 | 534.9 | 0.0 |
| Clean inputs written once | 501 | 501 | 501 |
| False alarms per 1,000 clean inputs written again | 0.0 | 535.1 | 0.0 |
| Clean inputs written again | 499 | 499 | 499 |
| False alarms per 1,000 clean inputs that look altered | 0.0 | 666.0 | 0.0 |
| Clean inputs that look altered | 500 | 500 | 500 |
| False alarms per 1,000 clean inputs | 0.0 | 578.7 | 0.0 |
| Clean inputs | 1,500 | 1,500 | 1,500 |
| Median time for one input (ms) | 0.03 | 0.03 | 0.01 |
| P99 time for one input (ms) | 0.19 | 0.25 | 1.16 |
| Inputs turned away | 0 | 0 | 13 |
| Inputs with no answer | 0 | 0 | 0 |
| Inputs with the same answer on every build | 100.0% | not stated | not stated |
| Builds compared | 3 | not stated | not stated |
| Inputs answered differently by two builds | 0 | not stated | not stated |

</details>

Release checks of the graded builds:

- **agent-payload-cdr** (Pro), x86-64 server build, one core of a 2014 Intel Xeon: every release check passed.
- **agent-payload-cdr** (Pro), Arm64 build, Apple M3 laptop: release checks not all measured (speed and memory: too few trials).
- **agent-payload-cdr** (Pro), WebAssembly build: Node.js on the Xeon, Chrome and Firefox on the M3: every release check passed.

The full report, every figure with its interval, is on the [benchmark page](https://milliframe.com/benchmarks/agent-payload-bench?ref=gh_agent-payload-cdr). The dataset is [agent-payload-bench](https://huggingface.co/datasets/milliframe/agent-payload-bench), with a scorer you can run yourself.

## Nano and Pro

|  | Nano (free, Apache-2.0) | Pro |
|---|---|---|
| What it checks | Planned Apache-2.0 structural sanitizer and header checker (downloadable pack not yet published). Use the free zero-upload browser tool today. | Full active sanitization of MCP and Markdown payloads, tool-listing pin drift detection, and zero-Python static header inspection for pickle, PyTorch, ONNX, SafeTensors and GGUF files, with a signed custody record. |
| Licence | Apache-2.0, as it is, with no warranty. | A commercial licence with support. |

## When to use something else

Use ModelScan if Python in CI is fine and you scan only pickle and PyTorch files for known-dangerous calls, or a dedicated MCP scanner for one-off server audits. Use agent-payload-cdr to sanitize every tool call and reply inline, catch a tool listing that changed after approval, and inspect model-file headers without Python.

**Where agent-payload-cdr stops.** Rule-based sanitizer and static file inspector compiled to native Rust and WebAssembly: runs offline without Python or a GPU. It enforces structural allow-lists and strips hidden markup, but does not judge what ordinary visible text means or replace a tool sandbox.

**A plain script over pickle opcodes (stdlib-pickle-regex-naive 0.1.0).** A plain script over Python's pickletools and regular expressions: checks explicit opcode names and simple Markdown patterns, so it alarms inside ordinary code blocks and misses protocol evasion, ONNX, GGUF and tool-pin drift.

**ModelScan (modelscan 0.8.8).** Protect AI's open-source scanner for Python model archives (pickle, PyTorch and related formats): blocks known-dangerous imports via a deny-list, and does not inspect MCP payloads, Markdown replies, ONNX graphs or GGUF chat templates.

## Limits

- It is one layer of defence. It does not replace running tools in a sandbox, or giving each tool the least access it needs.
- It reads structure. It does not judge what visible text means or intends.
- Every altered input of the benchmark is inert, and comes from our own generator, built to the rules the model was written against. A score here says the model does what it was built to do.
- External human blind-attack red-team pending: an independent cross-model static code audit passed before signing, and no outside person has yet attacked this release with inputs of their own.

## Your data

Nothing you send through Milliframe trains any model, free or paid. See [how we handle data](https://milliframe.com/trust?ref=gh_agent-payload-cdr).

## Cite

```bibtex
@misc{milliframe_agent_payload_cdr,
  title  = {agent-payload-cdr},
  author = {Milliframe},
  year   = {2026},
  url    = {https://github.com/milliframe/agent-payload-cdr}
}
```

**Need custom rules, additional formats, or enterprise licensing?** [Tell us what you need](https://milliframe.com/contact?model=agent-payload-cdr&ref=gh_agent-payload-cdr).

## Licence

The code and examples in this repository are under the [Apache License 2.0](LICENSE).
