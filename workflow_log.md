# Workflow Log

## Phase 1 Ideation and Planning

The selected project direction is an AI Prompt-to-Image Assistant. The final app accepts English user descriptions, enhances them into high-quality image prompts, and generates images using a diffusion model.

Initial project goals:

- Build an interactive generative AI app.
- Combine LLM-based prompt enhancement with diffusion-based image generation.
- Use Gradio for a simple local interface.
- Keep the project stable enough for local GPU execution.
- Provide a no-API-key fallback so the demo remains usable.

## Phase 2 Architecture Design and Task Decomposition

Planned architecture:

```text
User input
  -> Gradio interface
  -> Prompt enhancer
  -> Diffusers text-to-image pipeline
  -> Image output and saved file
```

Implementation tasks:

1. Create the project skeleton.
2. Define Python dependencies.
3. Implement prompt enhancement with LLM and rule-based fallback.
4. Implement lazy loading for the Diffusers pipeline.
5. Build a Gradio UI with generation controls.
6. Add error handling so model-loading failures are visible in the UI.
7. Write README and workflow documentation.

## Phase 3 Code Generation and Implementation

Key implementation decisions:

- Use Python, Gradio, Diffusers, Transformers, Torch, and Pillow.
- Use `stabilityai/stable-diffusion-xl-base-1.0` as the default Diffusers model for a single RTX 4090.
- Load the diffusion pipeline only when the user clicks the generate button.
- Disable hard failure on missing OpenRouter API keys by using a rule-based enhancer.
- Return a structured prompt package containing `enhanced_prompt`, `negative_prompt`, and `style_tags`.
- Save generated images into the `outputs/` directory with the actual seed in the filename.
- Use CUDA with `torch.float16` when available and CPU with `torch.float32` as a slow fallback.

## Phase 4 Interface Encapsulation and Finalization

The first app version uses Gradio Blocks and includes:

- Text input for user descriptions.
- Style selection.
- Prompt enhancer mode selection.
- Diffusers model ID input.
- Negative prompt input.
- Width, height, inference steps, guidance scale, and seed controls.
- Used seed display for reproducibility.
- Generated image preview.
- Enhanced prompt display.
- Generated negative prompt display.
- Style tags display.
- Status and error message display.

## Key Prompts Used

- "Create a complete GitHub-ready project for a Deep Generative Models HW7 Agent-Driven Integration Project."
- "Design a Prompt-to-Image Assistant that uses LLM prompt enhancement, Diffusers image generation, and Gradio UI."
- "Add a fallback rule-based prompt enhancer so the app can run without an API key."
- "Handle model loading errors clearly in the UI instead of crashing."



## OpenRouter Prompt Enhancer Implementation

Prompt given to the Agent:

```text
Implement an LLM Prompt Enhancer. The user can input an English description. If OPENROUTER_API_KEY exists, call an OpenRouter-compatible API to rewrite the input into a stronger English image generation prompt. If not, use a rule-based fallback. The enhancer should output enhanced_prompt, negative_prompt, and style_tags. Keep prompts concise and suitable for Stable Diffusion / SDXL. Update app.py comments, README, and workflow_log.
```

Agent-generated content in this phase:

- Added OpenRouter-compatible LLM enhancement using the OpenAI Python client with `base_url="https://openrouter.ai/api/v1"`.
- Added strict JSON output parsing for `enhanced_prompt`, `negative_prompt`, and `style_tags`.
- Added prompt length control to avoid overly long Stable Diffusion prompts.
- Updated the Gradio interface to show the enhanced prompt, generated negative prompt, and style tags separately.
- Preserved a rule-based fallback path for missing API keys, invalid API responses, network failures, or JSON parsing errors.

Fallback design reason:

The course project must be demonstrable as an interactive app. An API-only prompt enhancer would make the project fragile because graders or local users may not have an API key, may be offline, or may encounter provider-side errors. The fallback enhancer keeps the app functional by adding stable style, lighting, quality, and negative-prompt terms locally, while still allowing OpenRouter LLM enhancement when credentials are available.



## Diffusers Text-to-Image Implementation

Prompt given to the Agent:

```text
Implement Diffusers text-to-image generation. Use Hugging Face Diffusers, choose a default model suitable for a single RTX 4090, support torch.float16 and CUDA, fall back to CPU when CUDA is unavailable, expose prompt, negative_prompt, num_inference_steps, guidance_scale, seed, width, and height, save generated images to outputs/, show enhanced prompt, negative prompt, generated image, and seed in Gradio, add error handling, and update README/workflow_log.
```

Agent-generated content in this phase:

- Replaced the model-loading path with `AutoPipelineForText2Image` to support SDXL and compatible text-to-image models.
- Set the default model to `stabilityai/stable-diffusion-xl-base-1.0`, which is appropriate for a single RTX 4090.
- Added CUDA detection. CUDA uses `torch.float16`; CPU uses `torch.float32`.
- Added explicit generation parameters: `prompt`, `negative_prompt`, `num_inference_steps`, `guidance_scale`, `seed`, `width`, and `height`.
- Added random seed handling: `-1` samples a random seed and the UI displays the actual seed used.
- Saved generated images to `outputs/` with timestamp and seed in the filename.
- Added error handling for model import errors, model download/access failures, CUDA OOM during loading, CUDA OOM during inference, and general inference exceptions.

Debugging and reliability notes:

The image pipeline is lazy-loaded only when the user clicks generate. This avoids crashing the app at startup if the model is not cached or the machine has no GPU. The UI returns clear status messages for failed downloads, invalid model IDs, Hugging Face access issues, CUDA memory pressure, and dependency mismatches. CPU fallback is retained for portability, but the README warns that CPU generation is very slow.



## Agent Collaboration History

This project was developed through an iterative Agent-assisted workflow.

1. Requirement interpretation and project planning

   The user provided the HW7 assignment requirements and selected the project direction: an AI Prompt-to-Image Assistant. The Agent analyzed the requirements and proposed the project structure, system architecture, implementation tasks, model choices, expected data flow, risks, and fallback plan.

2. Project scaffolding

   The user asked the Agent to create the project skeleton under `/root/workspace/huani/courses/deep_generative_models`. The Agent created `app.py`, `requirements.txt`, `README.md`, `workflow_log.md`, `assets/`, and `outputs/`, then created a new conda environment named `hw7_prompt_image`.

3. LLM prompt enhancer implementation

   The user requested an enhancer that accepts English input and uses OpenRouter when `OPENROUTER_API_KEY` exists. The Agent implemented an OpenRouter-compatible API call through the OpenAI Python client, requested structured JSON output, parsed `enhanced_prompt`, `negative_prompt`, and `style_tags`, and added a rule-based fallback for missing keys or API errors.

4. Diffusers text-to-image implementation

   The user requested Hugging Face Diffusers image generation. The Agent implemented `AutoPipelineForText2Image`, selected `stabilityai/stable-diffusion-xl-base-1.0` as the default RTX 4090-friendly model, added CUDA/CPU device selection, `torch.float16` on CUDA, generation parameters, seed handling, output saving, and UI-safe error messages.

5. Submission-readiness audit

   The user asked the Agent to verify HW7 compliance. The Agent checked source code, requirements, README, workflow log, Gradio UI, LLM usage, Diffusion usage, demo material readiness, and GitHub submission format. The Agent added `.gitignore` and `assets/demo_instructions.md` to improve repository hygiene and demo preparation.

6. Final submission packaging

   The user asked the Agent to add final submission instructions. The Agent added README demo instructions, a suggested recording script, expanded this collaboration history, and created `submission_checklist.md` listing the two required submission files.



## TA-Style Strict Audit and Fixes

Prompt given to the Agent:

```text
Review this project from a strict teaching assistant grading perspective. Identify places where points may be deducted and directly modify the files to make the project submission-ready.
```

Potential deduction points found:

- The original `requirements.txt` used broad version ranges such as `torch>=2.1.0`. During verification this allowed pip to install a very new PyTorch build with CUDA 13, which produced an NVIDIA driver compatibility warning on the local machine. A grader following the README could hit the same problem.
- `torchvision` was not listed, causing image processor fallback warnings from Transformers/Diffusers.
- The README installation section did not explicitly show running `pip install -r requirements.txt` from the project folder.
- Gradio 4.44 produced a local launch/API schema error during strict verification, so the dependency was moved to a newer stable Gradio 5.x pin and `app.launch()` was changed to bind to `127.0.0.1` with API display disabled.
- Generated `__pycache__` files existed locally and should not be included in a clean GitHub submission.

Fixes applied:

- Pinned dependency versions in `requirements.txt` for a more reproducible Python 3.10 environment, including `gradio==5.49.1` for reliable local launch.
- Added `torchvision==0.18.1` to match `torch==2.3.1` and reduce image processor warnings.
- Expanded README installation, execution, and grading-oriented verification notes.
- Removed local Python cache files from the project tree and kept `__pycache__/` in `.gitignore`.

Result:

The project now has a cleaner GitHub submission format, more reproducible dependencies, explicit demo instructions, and a clearer path for graders to launch the app with `pip install -r requirements.txt` and `python app.py`.



## Final Scope Adjustment

During final manual testing, English prompts were confirmed to work reliably in the Gradio app. To avoid overclaiming unsupported multilingual behavior in the demo, the final user-facing app copy and README instructions were revised to describe English prompt input only. The submitted demo and instructions focus on the verified English prompt workflow.

## Tools Used

- Codex CLI / AI coding agent for planning, scaffolding, and implementation.
- Python for application development.
- Gradio for the interactive UI.
- Hugging Face Diffusers for text-to-image generation.
- OpenAI-compatible API client pointed at OpenRouter for optional LLM prompt enhancement.

## Bottlenecks and Debugging Process

Expected bottlenecks:

- GPU VRAM may be insufficient for SDXL at high resolution or while other GPU jobs are running.
- Hugging Face model downloads may require network access and local cache space.
- API keys may be unavailable during grading or demo.
- CUDA, PyTorch, and Diffusers versions may need environment-specific adjustment.

Planned fallback strategies:

- Use CPU fallback when CUDA is unavailable, although generation will be much slower.
- Use `torch.float16` on CUDA and `torch.float32` on CPU.
- Enable attention slicing to reduce VRAM usage.
- Allow the model ID to be edited in the UI.
- Recommend reducing resolution or using smaller models such as `segmind/tiny-sd` for low-resource testing.
- Use rule-based prompt enhancement if `OPENROUTER_API_KEY` is missing or the LLM API is unavailable.
