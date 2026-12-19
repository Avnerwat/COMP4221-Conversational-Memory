# Preserving Updated User Constraints in Compressed Conversational Memory

WAT KING KI · COMP4221 · Fall 2026

The primary comparison uses Qwen3-4B and 256 tokens. Resolved records matched 7/160 revised sets versus 8/160 for the summary. Both performed poorly. See the paired intervals in results.txt.

[Download the complete code and prediction logs](COMP4221_Code.zip) | [Presentation (4:40)](Presentation.mp4)

Extract COMP4221_Code.zip before running the analysis. The individual scripts here are for browsing. The ZIP includes the required final and logs folders.

## Reproduce from saved predictions (no GPU or network needed after installing NumPy)

Use Python 3.12.14. From the extracted code directory run

    python -m pip install -r requirements.txt
    python analysis.py
    python diagnostics.py
    python parser_check.py

The scripts read only the test families for scoring. analysis.py prints method, cap, exact counts for U/R/H, total correct, valid outputs, violations, correct readbacks, correct rule-filtered answers, clipped summaries, all-value hits, mean/max memory length, mean construction/answer milliseconds and mean input/output token counts for construction and answering. Next come paired resolved-minus-control differences in percentage points, percentile intervals and discordant counts. The raw value -0.625 may display as -0.62 with ties-to-even rounding. audit.csv is regenerated for families divisible by eight. The order in each family is unchanged, revision and revision followed by a nonbinding mention.

diagnostics.py verifies generated inputs and record packing. parser_check.py is an exploratory closed-vocabulary check added after testing. It ignores turn IDs and abstains on conflicting values. Its outcome is separate from the Qwen reader. results.txt is the captured analysis output. gpu.csv is device-wide sampled memory during held-out inference.

## Run new inference (Windows, NVIDIA CUDA)

Use a fresh directory with only the Python scripts and requirements file so existing predictions cannot be overwritten. Install NumPy as above. Use [llama.cpp b12496](https://github.com/ggml-org/llama.cpp/releases/tag/b12496) with CUDA support and matching CUDA runtime libraries on PATH. Put llama-server.exe and its DLLs in a bin subdirectory under ENGINE. Download [Qwen3-4B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/bc640142c66e1fdd12af0bd68f40445458f3869b) separately. Verify SHA-256 7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5. Neither the model nor the server is redistributed.

PowerShell example with paths adjusted to your installation

    $env:ENGINE = 'C:\models\llama'
    $env:MODEL = 'C:\models\Qwen3-4B-Q4_K_M.gguf'
    python pilot.py 0 20
    python experiment.py 20 40
    python profile_run.py
    python diagnostics.py
    python parser_check.py

The original pilot used fixed length and no readback. The development and test runs use the same frozen experiment.py. profile_run.py runs families 40 through 119 and requires nvidia-smi. Each file is written atomically and existing histories are skipped. To resume after interruption, keep the partial final directory and run python experiment.py 40 120. Profiling a resumed run only measures remaining work. Server startup waits seven seconds. Increase this on slow storage. Port 18249 must be free.

## Design and files

- experiment.py contains generation (make), extraction, prompts, grammar, BM25, packing, five constructors, oracle variants, full history and scoring. Regenerate a dialogue with make(family, variant)[0]. Variants 0, 1 and 2 share catalogues. Gold events are used only for diagnostics and oracle conditions.
- engine.py launches the local server. Eight slots share 32768 tokens. Six concurrent clients use greedy decoding, seed 42, thinking disabled. Results can vary with batching. Hardware was a GeForce RTX 4090. No paid calls or training.
- final contains development and held-out JSON. logs contains the Qwen3-4B pilot. No preliminary smaller-model results are included. Each test file stores the catalogue, extracted and oracle events, memories, predictions and latencies in seconds. usage gives construction input/output and answer input/output tokens. Rule methods use no generation for construction. read_usage is separate.
- Manual labeling by multiple people and external benchmark scoring were not performed. Labels are executable. One synthetic domain, one changing field and repeated distractors limit generalization.

## Sources

Qwen3 (Yang et al., 2025, arXiv 2505.09388, Apache 2.0 weights), llama.cpp (MIT), LongMemEval (Wu et al., 2025, arXiv 2410.10813), Mem0 (Chhikara et al., 2025, arXiv 2504.19413), Lost in the Middle (Liu et al., 2024, arXiv 2307.03172), BM25 (Robertson and Zaragoza, 2009, DOI 10.1561/1500000019). The last four are research references. No external conversations are distributed.


