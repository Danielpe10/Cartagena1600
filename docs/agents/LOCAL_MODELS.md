# Local models: what runs on this laptop, and what to try next

*Written 2026-12-17 by the local-models session. A living page: update it when a model is added, tested or dropped. The bake-off's results live on the review page and in `BAKEOFF_PLAN_2026-12-15.md`; this page covers the models and how to run them.*

## 1. In short

- **Qwen4-35B-A3B is the best local model so far.** In the 30-turn full run of 14 December, Qwen4 without thinking was worth +17.3% over the rules, against +3.6% for Llama 3.1 8B. It made 88% of its calls without a repair, against Llama's 96 repairs over the run. Every call costs nothing.
- **Why it runs well here.** Qwen4 is a "mixture of experts" model: 35B parameters in all, but only about 3B are used for each word. The shared parts sit on the 8 GB graphics card, and the experts wait in system memory. So a model too big for the card still writes at 22-37 tokens a second.
- **Western models built the same way.** Several can be tested the same way. In order: **Google Gemma 4 26B-A4B**, **NVIDIA Nemotron 3 Nano / 3.5 Lightning 30B-A3B**, and **OpenAI gpt-oss-20b** (section 5). None has been downloaded or tested yet.

## 2. The laptop

| Part | What it is | Why it matters |
|---|---|---|
| Graphics card | NVIDIA GeForce RTX 5060 Laptop, 8 GB (8,151 MiB) | Holds the shared layers, the attention cache and, on the thinking setup, 10 layers of experts |
| System memory | 64 GB (63.1 GB usable) | Holds the expert weights. A 4-bit model of up to about 40 GB fits comfortably beside everything else |
| Processor | AMD Ryzen 9 8940HX, 16 threads used | Runs the experts that live in system memory |
| Disk | About 3 TB free | Model files are 12-25 GB each |

One display is driven by the NVIDIA card, which costs about 350 MiB of it to the Windows desktop (`dwm.exe`, checked 2026-12-15). Browsers, VS Code and the terminal run on the built-in Radeon graphics and take nothing from the NVIDIA card.

## 3. How Qwen4 is run

**Files** (in the `fcc-runtime` folder beside this repository, not in it):

- Server: `fcc-runtime\llama-cpp-cuda-b13267\llama-server.exe` (llama.cpp build b13267). The older `fcc-runtime\llama-cpp-cuda\` build cannot load Qwen4.
- Model: `fcc-runtime\models\Qwen4-35B-A3B\Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf` (Unsloth's IQ4_XS, two parts).

**Flags shared by both setups:**

```
--model <model file> --alias qwen4-35b-a3b --n-gpu-layers 999 -ot per_layer_token_embd=CPU --fit off
--ctx-size 32768 --flash-attn on --cache-type-k q4_0 --cache-type-v q4_0 --jinja
--reasoning-format deepseek --reasoning-budget 3000
--reasoning-budget-message "I have thought enough; I will decide now."
--load-mode none --threads 16 --host 127.0.0.1 --port 8090
```

**Added for each setup:**

| Setup | Added flags | Graphics memory | Used by |
|---|---|---|---|
| Without thinking (the "fast" setup) | `--cpu-moe -ub 4096 -b 4096` | about 3.3 GB | contestant `local-qwen4-35b` |
| With thinking | `--n-cpu-moe 30 -ub 2048 -b 2048` (10 of the 40 layers' experts on the card) | about 7.4-7.6 GB | contestant `local-qwen4-35b-thinking` |

**Notes:**

- **Thinking is switched per request, not on the server.** The contestant's settings switch thinking per request (`CEREBRO_LOCAL_THINKING`, `CEREBRO_LOCAL_EFFORT` in `tools/bake_off_contestants.json`). The server's `--reasoning-budget 3000` only caps thinking when a request asks for it.
- **For the agent loop the cap is 1,500.** A loop decision makes several calls, each thinking up to the cap: at 3,000 a decision took 2 to 4 minutes a house (the 30-turn play of 2026-12-22). At 1,500 the eleven frozen cases all passed, at 149 s a decision against 173 s (`docs/agents/AGENT_LOOP_DESIGN.md` §10, L3 as built). The single pass was measured at 3,000 and is not measured at 1,500.
- **`--fit off` is required.** `--fit` aborts whenever `--n-gpu-layers` or `-ot` is given.
- **`--load-mode none` matters.** Without it, llama.cpp warns that the expert overrides are slower with memory-mapped loading.
- **Slots.** No `--parallel` is given. The server runs 4 slots of 32,768 tokens each, sharing one cache.
- **Cache reuse.** `--cache-reuse 512` was tested and made no difference: 27.2% of each prompt was reused either way. It is left out.
- **One model at a time.** The server holds one model. Before a run with another local model, stop it and start it again with the other model. Check with whoever is using port 8090 first.

## 4. What was measured (14-15 December)

| Measure | Without thinking (fast setup) | Without thinking (first run) | With thinking, 3,000-token cap |
|---|---|---|---|
| 30-turn full run, seeds 1700/7/42 | 87.1 min, 231 calls | 110 min, 214 calls | 4 turns only: 30 calls in 53.6 min |
| Reading the prompt | 1,022 tok/s | 336 tok/s | — |
| Writing | 22.5 tok/s | 28.9 tok/s | 33.5 tok/s on average (24-37) |
| Calls answered without a repair | 88.3% | 88.8% | 90% (3 repairs) |
| Worth over the rules | +17.3% [−12.4, +47.1] | +24.7% | +18.2% [−10.8, +47.3] |

**What came out of the runs:**

- **Read speed decides the run time.** Prompts are about 6,500 tokens and answers a few hundred, so the fast setup's 3× faster reading saved 23 minutes even though it writes more slowly.
- **Thinking hits the cap on most calls.** 25 of 30 thinking calls hit the 3,000-token cap. Uncapped, thinking ran from 1,600 tokens to past 12,000. It did not loop: it went back over choices it had already made. Taking the Spanish speech-writing out of the prompt did not shorten it.
- **Copied filler in orders.** With the game's 15-field order schema, Qwen4 copies unneeded fields into its orders, and the game reads some of them. In the full run, 24 of 70 STOCK orders carried a copied `"auto": true` that overrode the level the model wrote, and 2 of 25 votes went to El Gobernador.
  - A leaner schema, with only each verb's own fields, cut answers from 525 to 311 tokens and calls from 22.7 to 15.2 seconds. Every answer stayed valid.
  - This is a change to the game, and it waits until after the bake-off (gap 17 in `BAKEOFF_PLAN_2026-12-15.md`).
- **One unexplained slowdown.** In the fast full run, 22 minutes of calls (101-123) wrote at about 8 tok/s. No cause was found.
- **The thinking setup wrote more slowly on 15 December.** That day it wrote 28-30 tok/s, not 33-37. The server was then restarted with `--n-cpu-moe 31`, one layer fewer on the card.

The scripts and raw figures for these measurements are kept outside this repository by the local-models session.

## 5. Western models that fit the same way

Researched 2026-12-16 by web search. **None of these has been downloaded or tested here.** The sizes come from the published model files. The speeds are guesses until the bench below is run.

| Model | Maker | Parameters (total / per word) | 4-bit file | Fit and notes |
|---|---|---|---|---|
| **Gemma 4 26B-A4B** | Google (US) | 26B / about 4B | about 16-17 GB | **First to test.** Same layout as Qwen4, with ready GGUF files (ggml-org, bartowski, unsloth). It should write a little slower than Qwen4, since it uses about 4B per word against 3B. Strong in Spanish, which matters for the houses' speeches. One report runs it with `--n-cpu-moe 20` at about 20 tok/s on an older 8 GB card |
| **Nemotron 3 Nano 30B-A3B / Nemotron 3.5 Lightning 30B-A3B** | NVIDIA (US) | 30B / about 3B | about 25 GB (Q4_K_M) | **Second.** The closest in shape to Qwen4. Part of it is a Mamba design, made to read long prompts quickly, which is where this game spends its time. Its Spanish is unproven, and no llama.cpp speed reports were found |
| **gpt-oss-20b** | OpenAI (US) | 21B / about 3.6B | about 12-13 GB (ships at 4-bit, MXFP4) | **Third.** Already on the to-do list. It always reasons, at a low, medium or high setting, so it compares with `local-qwen4-35b-thinking` rather than the no-thinking setup. No newer open OpenAI model was found |
| Mistral Small 4 | Mistral (France) | 119B / 6.5B | too big at 4-bit | **Not on this laptop.** Only a 3-bit file could fit in 64 GB, with little room left |

**Not worth trying here:**

- **gpt-oss-120b:** needs about 128 GB of system memory.
- **Llama 4:** too big.
- **Small dense models** (Ministral 3 8B, Gemma 4 E4B, Phi): they fit on the card entirely, but every word goes through the whole model. That is the Llama 8B tier, which the bake-off has already measured.

## 6. How to test a new model

1. **Download** the GGUF into `fcc-runtime\models\<name>\`. Start with a 4-bit "UD" or Q4_K_M file.
2. **Start the server** with the shared flags in section 3, swapping `--model` and `--alias`. Start with the fast setup (`--cpu-moe -ub 4096 -b 4096`). If the load fails, try a newer llama.cpp build; b13267 may not know the model's architecture.
3. **Run the speed bench and a 4-turn smoke run.** Compare reading and writing speed, graphics memory, and how many answers fit the schema.
4. **Add a contestant** to `tools/bake_off_contestants.json`, copying the `local-qwen4-35b` entry with the new `model` alias. Then run the full run on the bake-off's seeds.
5. **Check the speeches**, not only the score. A model weak in Spanish will show it in the `say` lines first.

## 7. Caveats and sources

**Caveats:**

- This list comes from one round of web searching on 16 December 2026. The file sizes and Gemma 4's details agree across several sources. Nemotron 3.5 Lightning's details and every speed figure come from single reports.
- The local-models session's own knowledge stops in mid-2026, so a model released since then could be missing from this list.

**Sources:**

- [Gemma 4 26B-A4B GGUF (ggml-org)](https://huggingface.co/ggml-org/gemma-4-26B-A4B-it-GGUF)
- [Gemma 4 26B-A4B GGUF (bartowski)](https://huggingface.co/bartowski/google_gemma-4-26B-A4B-it-GGUF)
- [Running Gemma 4 26B on a GTX 1080 with llama.cpp](https://dev.to/mdda/running-gemma-4-26b-on-an-old-gtx-1080-with-llamacpp-4fi5)
- [Gemma 4 sizes by GPU](https://dev.to/jovan_chan_9500711396d4e6/google-gemma-4-for-local-ai-which-size-fits-your-gpu-2026-guide-4l4b)
- [Nemotron 3 Nano 30B-A3B GGUF (bartowski)](https://huggingface.co/bartowski/nvidia_Nemotron-3-Nano-30B-A3B-GGUF)
- [Nemotron 3.5 Lightning 30B-A3B GGUF (ggml-org)](https://huggingface.co/ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF/tree/main)
- [Nemotron 3 Nano technical report](https://arxiv.org/abs/2512.20848)
- [Introducing gpt-oss (OpenAI)](https://openai.com/index/introducing-gpt-oss/)
- [Self-hosting guide by VRAM tier](https://www.spheron.network/blog/best-open-source-llms-self-host-2026-vram-guide/)
- [Small LLMs that fit in 8 GB](https://pinggy.io/blog/small_llms_that_fit_in_8gb_memory/)
- [Qwen4-35B-A3B specs](https://contabo.com/blog/what-is-qwen4/)
