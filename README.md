# AI Prompt-to-Image Assistant

This project is a Gradio-based generative AI application for the Deep Generative Models HW7 Agent-Driven Integration Project. It converts a user's English text description into a higher-quality image generation prompt, then uses a Hugging Face Diffusers text-to-image pipeline to generate an image.

## System Architecture Overview

```text
English user text description
  -> Gradio UI
  -> Prompt enhancer
       -> OpenRouter-compatible LLM enhancer if OPENROUTER_API_KEY is available
       -> Rule-based fallback enhancer if no API key or API call fails
  -> Structured prompt package
       -> enhanced_prompt
       -> negative_prompt
       -> style_tags
  -> Hugging Face Diffusers text-to-image pipeline
       -> prompt
       -> negative_prompt
       -> num_inference_steps
       -> guidance_scale
       -> seed
       -> width / height
  -> Generated image preview
  -> Saved PNG file in outputs/
```

The application is designed to remain usable even when the LLM API is unavailable. In that case, a deterministic rule-based prompt enhancer adds style, lighting, composition, quality terms, and a generated negative prompt before image generation.

## Project Structure

```text
hw7_prompt_to_image_assistant/
├── app.py
├── requirements.txt
├── README.md
├── workflow_log.md
├── assets/
│   └── demo_instructions.md
├── outputs/
└── .gitignore
```

## Installation Steps

Create and activate a new conda environment:

```bash
conda create -n hw7_prompt_image python=3.10
conda activate hw7_prompt_image
```

Install dependencies from the project folder:

```bash
cd /path/to/hw7_prompt_to_image_assistant
pip install -r requirements.txt
```

The dependency versions are pinned for a stable Python 3.10 demo environment. `gradio==5.49.1` is used for a reliable local UI launch, and the default `torch==2.3.1` / `torchvision==0.18.1` pair is chosen to avoid accidentally installing a very new CUDA runtime that may require a newer NVIDIA driver. If your machine uses a different CUDA setup, install the PyTorch build that matches your driver by following the official PyTorch installation selector.

Optional OpenRouter LLM API setup:

```bash
export OPENROUTER_API_KEY="your_openrouter_api_key_here"
export OPENROUTER_MODEL="openai/gpt-4o-mini"
```

The app uses the OpenAI-compatible OpenRouter endpoint at `https://openrouter.ai/api/v1`. When `OPENROUTER_API_KEY` is available, the prompt enhancer asks the LLM to return a structured JSON object with:

- `enhanced_prompt`: concise English prompt for Stable Diffusion / SDXL
- `negative_prompt`: quality and artifact terms to avoid
- `style_tags`: short comma-separated style labels

If `OPENROUTER_API_KEY` is missing, invalid, or the API request fails, the app automatically uses the rule-based fallback enhancer. This prevents the Gradio demo from becoming unusable during local testing or grading.

Optional Diffusers model override:

```bash
export SD_MODEL_ID="stabilityai/stable-diffusion-xl-base-1.0"
```

The default model is `stabilityai/stable-diffusion-xl-base-1.0`, which is suitable for a single RTX 4090. The app automatically uses CUDA with `torch.float16` when a CUDA GPU is available. If CUDA is not available, it falls back to CPU with `torch.float32`, but CPU image generation will be very slow.

## Local Execution Instructions

Run the app from the project folder:

```bash
pip install -r requirements.txt
python app.py
```

Open the local Gradio URL shown in the terminal, usually:

```text
http://127.0.0.1:7860
```


## Generation Parameters

The Gradio UI exposes the main Diffusers text-to-image parameters:

- `prompt`: produced by the prompt enhancer as the enhanced English prompt
- `negative_prompt`: produced by the prompt enhancer, with optional extra negative terms from the UI
- `num_inference_steps`: diffusion denoising steps
- `guidance_scale`: classifier-free guidance strength
- `seed`: reproducibility seed; use `-1` for a random seed
- `width` and `height`: output resolution

Generated images are saved in `outputs/`.

## Usage Example

Input:

```text
A dog sits on a rooftop in a futuristic city, gazing at the neon lights.
```

Enhanced prompt example:

```text
A cinematic digital artwork of a dog sitting on a rooftop in a futuristic city, gazing at glowing neon lights, dramatic lighting, detailed environment, high quality, coherent composition
```

Generated negative prompt example:

```text
low quality, blurry, flat lighting, text, watermark, logo, bad anatomy, deformed
```

Style tags example:

```text
cinematic, dramatic lighting, film still
```

The generated image is displayed in the Gradio interface and saved into the `outputs/` folder. The filename includes the actual seed, for example `generated_20260612_153000_seed42.png`. If the UI seed is set to `-1`, the app samples a random seed and displays the seed that was actually used.



## Demo Instructions

1. Start the app with `python app.py`.
2. Open `http://127.0.0.1:7860` in a browser.
3. Type an English image description in **Text Description**.
4. Select a visual style such as **Cinematic** or **Digital Art**.
5. Keep **Prompt Enhancer** as **Auto OpenRouter with fallback**. If `OPENROUTER_API_KEY` is not set, the app will automatically use the local rule-based fallback.
6. Keep the default model `stabilityai/stable-diffusion-xl-base-1.0` for RTX 4090. For a faster low-resource test, change the model ID to `segmind/tiny-sd` and reduce width/height.
7. Adjust width, height, inference steps, guidance scale, and seed if needed.
8. Click **Generate Image**.
9. Confirm that the UI shows the generated image, enhanced prompt, generated negative prompt, style tags, used seed, and status message.
10. Capture a screenshot or record a short video for HW7 submission.

## Suggested Demo Script

Use this short script while recording the demo video:

```text
This project is an AI Prompt-to-Image Assistant for the Deep Generative Models HW7 project.
First, I enter an English prompt: A dog sits on a rooftop in a futuristic city, gazing at the neon lights.
The app enhances the user input into an English Stable Diffusion prompt.
If an OpenRouter API key is available, it uses an LLM prompt enhancer.
If no API key is available, it automatically falls back to a rule-based prompt enhancer, so the app still works.
Next, the enhanced prompt and generated negative prompt are passed into a Hugging Face Diffusers text-to-image pipeline.
The app uses CUDA and torch.float16 when a GPU is available, and it can fall back to CPU, although CPU generation is slower.
After generation, the image is displayed in Gradio, the seed is shown for reproducibility, and the PNG file is saved into the outputs folder.
```

## Demonstration Material

For HW7 submission, run the Gradio app and capture either a screenshot or a short video. The screenshot/video should show the user input, enhanced prompt, generated negative prompt, used seed, and generated image.

Suggested output filename for submission:

```text
<StudentID>_HW7.png
```

or:

```text
<StudentID>_HW7.mp4
```

Additional demo guidance is included in `assets/demo_instructions.md`.


## Grading-Oriented Verification

This repository is structured for HW7 submission:

- Interactive generative AI app: `app.py` launches a Gradio UI.
- LLM component: OpenRouter-compatible prompt enhancer with `OPENROUTER_API_KEY`.
- No-key fallback: local rule-based prompt enhancer keeps the demo usable.
- Diffusion component: Hugging Face Diffusers text-to-image pipeline.
- Output handling: generated PNG files are saved under `outputs/`.
- Documentation: `README.md`, `workflow_log.md`, and `submission_checklist.md` are included.

Before submitting, run:

```bash
python -m py_compile app.py
python app.py
```

Then open `http://127.0.0.1:7860` and capture the required demo screenshot or video.

## Notes

- Default diffusion model: `stabilityai/stable-diffusion-xl-base-1.0`
- Recommended hardware: a CUDA GPU such as RTX 4090 for SDXL generation.
- CPU fallback is supported but can be extremely slow, especially at 1024x1024.
- For low VRAM testing, reduce width/height to 768x768 or try a smaller model such as `segmind/tiny-sd`.
- If model download, Hugging Face access, CUDA OOM, or dependency errors occur, the app displays the error in the UI instead of crashing.
- If OpenRouter is not configured, the app still works through the local fallback enhancer.
