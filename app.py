import json
import os
import random
import time
from pathlib import Path
from typing import Dict, Optional

import gradio as gr
import torch
from dotenv import load_dotenv
from PIL import Image

try:
    from diffusers import AutoPipelineForText2Image
except Exception as exc:  # pragma: no cover - shown in the UI at runtime
    AutoPipelineForText2Image = None
    DIFFUSERS_IMPORT_ERROR = exc
else:
    DIFFUSERS_IMPORT_ERROR = None

try:
    from openai import OpenAI
except Exception:
    OpenAI = None


load_dotenv()

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

DEFAULT_MODEL_ID = os.getenv("SD_MODEL_ID", "stabilityai/stable-diffusion-xl-base-1.0")
DEFAULT_OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

PIPELINE = None
PIPELINE_ERROR: Optional[str] = None
LOADED_MODEL_ID: Optional[str] = None
LOADED_DEVICE: Optional[str] = None


def compact_text(text: str, max_chars: int) -> str:
    """Normalize whitespace and keep prompts short enough for SD/SDXL inference."""
    compact = " ".join(str(text or "").strip().split())
    if len(compact) <= max_chars:
        return compact
    return compact[:max_chars].rsplit(" ", 1)[0].rstrip(",.; ")


def style_profile(style: str) -> Dict[str, str]:
    """Return style-specific positive tags, negative tags, and a compact tag label."""
    profiles = {
        "Cinematic": {
            "positive": "cinematic composition, dramatic lighting, film still, detailed environment",
            "negative": "low quality, blurry, flat lighting, text, watermark, logo",
            "tags": "cinematic, dramatic lighting, film still",
        },
        "Photorealistic": {
            "positive": "photorealistic, natural lighting, realistic textures, sharp focus, 35mm photography",
            "negative": "cartoon, anime, painting, low quality, blurry, distorted face, text, watermark",
            "tags": "photorealistic, natural light, sharp focus",
        },
        "Digital Art": {
            "positive": "highly detailed digital art, vibrant colors, concept art, polished rendering",
            "negative": "low quality, blurry, muddy colors, text, watermark, unfinished sketch",
            "tags": "digital art, concept art, vibrant colors",
        },
        "Anime": {
            "positive": "anime illustration, clean line art, expressive lighting, detailed background",
            "negative": "photorealistic, low quality, blurry, bad anatomy, extra fingers, text, watermark",
            "tags": "anime, clean line art, detailed background",
        },
        "Watercolor": {
            "positive": "watercolor painting, soft colors, textured paper, gentle brush strokes",
            "negative": "photorealistic, harsh contrast, low quality, blurry, text, watermark",
            "tags": "watercolor, soft colors, textured paper",
        },
    }
    return profiles.get(style, profiles["Cinematic"])


def rule_based_prompt_enhancer(user_prompt: str, style: str) -> Dict[str, str]:
    """Fallback enhancer used when OpenRouter is unavailable or not configured.

    It accepts an English text prompt, preserves the user's subject, and appends
    concise Stable Diffusion friendly quality/style terms. This keeps the app
    usable during offline demos or grading without an API key.
    """
    clean_prompt = compact_text(user_prompt, 350)
    if not clean_prompt:
        raise ValueError("Please enter a text description before generating an image.")

    profile = style_profile(style)
    enhanced_prompt = (
        f"{clean_prompt}, {profile['positive']}, high quality, coherent composition, "
        "balanced color palette, visually appealing"
    )
    negative_prompt = f"{profile['negative']}, bad anatomy, deformed, oversaturated"

    return {
        "enhanced_prompt": compact_text(enhanced_prompt, 650),
        "negative_prompt": compact_text(negative_prompt, 260),
        "style_tags": profile["tags"],
        "source": "Rule-based fallback",
    }


def parse_llm_json(content: str) -> Dict[str, str]:
    """Parse the OpenRouter response and validate the required enhancer fields."""
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.removeprefix("json").strip()

    data = json.loads(cleaned)
    required = ["enhanced_prompt", "negative_prompt", "style_tags"]
    missing = [field for field in required if not str(data.get(field, "")).strip()]
    if missing:
        raise ValueError(f"LLM response missing fields: {', '.join(missing)}")

    return {
        "enhanced_prompt": compact_text(data["enhanced_prompt"], 650),
        "negative_prompt": compact_text(data["negative_prompt"], 260),
        "style_tags": compact_text(data["style_tags"], 180),
        "source": "OpenRouter LLM",
    }


def openrouter_prompt_enhancer(user_prompt: str, style: str) -> Dict[str, str]:
    """Enhance an English description through an OpenRouter-compatible LLM.

    The function uses the OpenAI Python client with OpenRouter's base URL. It asks
    the model to return strict JSON so the UI and diffusion pipeline can consume
    enhanced_prompt, negative_prompt, and style_tags separately.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    clean_prompt = compact_text(user_prompt, 350)
    if not clean_prompt:
        raise ValueError("Please enter a text description before generating an image.")

    if not api_key or OpenAI is None:
        fallback = rule_based_prompt_enhancer(clean_prompt, style)
        fallback["source"] = "Rule-based fallback: OPENROUTER_API_KEY is not configured"
        return fallback

    system_prompt = (
        "You are a prompt engineer for Stable Diffusion and SDXL. "
        "Rewrite the English user input into a concise English image generation prompt. "
        "Return only valid JSON with keys enhanced_prompt, negative_prompt, style_tags. "
        "Keep enhanced_prompt under 90 words, negative_prompt under 35 words, and style_tags under 12 comma-separated tags. "
        "Do not mention that you translated or rewrote the prompt."
    )
    user_message = {
        "style_preference": style,
        "user_description": clean_prompt,
        "output_contract": {
            "enhanced_prompt": "English prompt suitable for Stable Diffusion / SDXL",
            "negative_prompt": "quality and artifact terms to avoid",
            "style_tags": "short comma-separated visual style tags",
        },
    }

    try:
        client = OpenAI(
            api_key=api_key,
            base_url=OPENROUTER_BASE_URL,
            default_headers={
                "HTTP-Referer": "http://localhost:7860",
                "X-Title": "AI Prompt-to-Image Assistant",
            },
        )
        response = client.chat.completions.create(
            model=DEFAULT_OPENROUTER_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_message, ensure_ascii=False)},
            ],
            temperature=0.6,
            max_tokens=260,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or ""
        enhanced = parse_llm_json(content)
        enhanced["source"] = f"OpenRouter LLM ({DEFAULT_OPENROUTER_MODEL})"
        return enhanced
    except Exception as exc:
        fallback = rule_based_prompt_enhancer(clean_prompt, style)
        fallback["source"] = f"Rule-based fallback after OpenRouter error: {exc}"
        return fallback


def enhance_prompt(user_prompt: str, style: str, enhancer_mode: str) -> Dict[str, str]:
    """Route prompt enhancement to OpenRouter or the local deterministic fallback."""
    if enhancer_mode == "Rule-based only":
        return rule_based_prompt_enhancer(user_prompt, style)
    return openrouter_prompt_enhancer(user_prompt, style)


def current_device() -> str:
    """Choose CUDA when available, otherwise CPU for maximum portability."""
    return "cuda" if torch.cuda.is_available() else "cpu"


def normalize_generation_params(width: int, height: int, steps: int, seed: int) -> Dict[str, int]:
    """Convert Gradio numeric values into safe integer inference parameters."""
    width = int(width)
    height = int(height)
    steps = int(steps)
    seed = int(seed)
    actual_seed = random.randint(0, 2**31 - 1) if seed < 0 else seed
    return {
        "width": width,
        "height": height,
        "num_inference_steps": steps,
        "seed": seed,
        "actual_seed": actual_seed,
    }


def load_pipeline(model_id: str):
    """Lazy-load a Hugging Face Diffusers text-to-image pipeline.

    The default model is SDXL base, which is appropriate for a single RTX 4090.
    CUDA uses torch.float16 for speed and memory efficiency; CPU uses float32.
    Any download, authentication, model, or CUDA initialization error is stored
    in PIPELINE_ERROR so the Gradio UI can show a clear message instead of
    crashing the whole app.
    """
    global PIPELINE, PIPELINE_ERROR, LOADED_MODEL_ID, LOADED_DEVICE

    if AutoPipelineForText2Image is None:
        PIPELINE_ERROR = f"Diffusers could not be imported: {DIFFUSERS_IMPORT_ERROR}"
        return None

    device = current_device()
    if PIPELINE is not None and LOADED_MODEL_ID == model_id and LOADED_DEVICE == device:
        return PIPELINE

    try:
        dtype = torch.float16 if device == "cuda" else torch.float32
        load_kwargs = {
            "torch_dtype": dtype,
            "use_safetensors": True,
        }
        if device == "cuda":
            load_kwargs["variant"] = "fp16"

        try:
            pipe = AutoPipelineForText2Image.from_pretrained(model_id, **load_kwargs)
        except OSError:
            if "variant" not in load_kwargs:
                raise
            load_kwargs.pop("variant")
            pipe = AutoPipelineForText2Image.from_pretrained(model_id, **load_kwargs)
        pipe = pipe.to(device)
        if hasattr(pipe, "enable_attention_slicing"):
            pipe.enable_attention_slicing()

        PIPELINE = pipe
        LOADED_MODEL_ID = model_id
        LOADED_DEVICE = device
        PIPELINE_ERROR = None
        return PIPELINE
    except torch.cuda.OutOfMemoryError as exc:
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        PIPELINE = None
        LOADED_MODEL_ID = None
        LOADED_DEVICE = None
        PIPELINE_ERROR = (
            f"CUDA out of memory while loading the model: {exc}. "
            "Try reducing width/height, closing other GPU jobs, or using a smaller model."
        )
        return None
    except Exception as exc:
        PIPELINE = None
        LOADED_MODEL_ID = None
        LOADED_DEVICE = None
        PIPELINE_ERROR = (
            f"{type(exc).__name__}: {exc}. This may be caused by a failed model download, "
            "missing Hugging Face access, an invalid model id, or incompatible torch/diffusers versions."
        )
        return None


def run_text_to_image(
    prompt: str,
    negative_prompt: str,
    model_id: str,
    width: int,
    height: int,
    num_inference_steps: int,
    guidance_scale: float,
    seed: int,
):
    """Run Diffusers text-to-image inference and save the generated PNG."""
    pipe = load_pipeline(model_id)
    if pipe is None:
        return None, None, PIPELINE_ERROR

    device = current_device()
    generator = torch.Generator(device=device).manual_seed(seed)

    try:
        result = pipe(
            prompt=prompt,
            negative_prompt=negative_prompt or None,
            width=width,
            height=height,
            num_inference_steps=num_inference_steps,
            guidance_scale=float(guidance_scale),
            generator=generator,
        )
        image: Image.Image = result.images[0]
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_path = OUTPUT_DIR / f"generated_{timestamp}_seed{seed}.png"
        image.save(output_path)
        return image, output_path, None
    except torch.cuda.OutOfMemoryError as exc:
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        return (
            None,
            None,
            f"CUDA out of memory during image generation: {exc}. Try 768x768, fewer steps, or a smaller model.",
        )
    except Exception as exc:
        return None, None, f"Image generation error ({type(exc).__name__}): {exc}"


def generate_image(
    user_prompt: str,
    style: str,
    enhancer_mode: str,
    model_id: str,
    extra_negative_prompt: str,
    width: int,
    height: int,
    steps: int,
    guidance_scale: float,
    seed: int,
):
    """Enhance the prompt, run diffusion inference, and return UI-safe outputs."""
    try:
        prompt_pack = enhance_prompt(user_prompt, style, enhancer_mode)
        enhanced_prompt = prompt_pack["enhanced_prompt"]
        generated_negative = prompt_pack["negative_prompt"]
        style_tags = prompt_pack["style_tags"]
        enhancer_status = prompt_pack["source"]
    except Exception as exc:
        return None, "", "", "", "", f"Prompt enhancement error: {exc}"

    extra_negative = compact_text(extra_negative_prompt, 220)
    final_negative_prompt = generated_negative
    if extra_negative:
        final_negative_prompt = compact_text(f"{generated_negative}, {extra_negative}", 320)

    params = normalize_generation_params(width, height, steps, seed)
    selected_model = model_id.strip() or DEFAULT_MODEL_ID
    image, output_path, error = run_text_to_image(
        prompt=enhanced_prompt,
        negative_prompt=final_negative_prompt,
        model_id=selected_model,
        width=params["width"],
        height=params["height"],
        num_inference_steps=params["num_inference_steps"],
        guidance_scale=guidance_scale,
        seed=params["actual_seed"],
    )

    seed_text = str(params["actual_seed"])
    if error:
        message = (
            f"Generation failed.\n\nModel: {selected_model}\nSeed: {seed_text}\nReason: {error}\n\n"
            "If OPENROUTER_API_KEY is not set, prompt enhancement still uses the local fallback. "
            "For model issues, check Hugging Face access, network, CUDA memory, and installed dependencies."
        )
        return image, enhanced_prompt, final_negative_prompt, style_tags, seed_text, message

    device = current_device()
    cpu_note = " CPU mode is supported but very slow." if device == "cpu" else ""
    status = (
        f"Done. Enhancer: {enhancer_status}. Model: {selected_model}. "
        f"Device: {device}. Seed: {seed_text}. Saved to: {output_path}.{cpu_note}"
    )
    return image, enhanced_prompt, final_negative_prompt, style_tags, seed_text, status


def build_demo() -> gr.Blocks:
    """Build the Gradio interface for interactive local use."""
    with gr.Blocks(title="AI Prompt-to-Image Assistant") as demo:
        gr.Markdown("# AI Prompt-to-Image Assistant")
        gr.Markdown(
            "Enter an English description, enhance it into a high-quality image prompt, "
            "and generate an image with Diffusers."
        )

        with gr.Row():
            with gr.Column(scale=1):
                user_prompt = gr.Textbox(
                    label="Text Description",
                    lines=5,
                    placeholder="Example: A dog sits on a rooftop in a futuristic city, gazing at neon lights.",
                )
                style = gr.Dropdown(
                    label="Style",
                    choices=["Cinematic", "Photorealistic", "Digital Art", "Anime", "Watercolor"],
                    value="Cinematic",
                )
                enhancer_mode = gr.Radio(
                    label="Prompt Enhancer",
                    choices=["Auto OpenRouter with fallback", "Rule-based only"],
                    value="Auto OpenRouter with fallback",
                )
                model_id = gr.Textbox(label="Diffusers Model ID", value=DEFAULT_MODEL_ID)
                extra_negative_prompt = gr.Textbox(
                    label="Extra Negative Prompt",
                    value="",
                    placeholder="Optional terms to avoid, appended to the generated negative prompt",
                )

                with gr.Accordion("Generation Settings", open=True):
                    width = gr.Slider(512, 1024, value=1024, step=64, label="Width")
                    height = gr.Slider(512, 1024, value=1024, step=64, label="Height")
                    steps = gr.Slider(1, 50, value=25, step=1, label="Inference Steps")
                    guidance_scale = gr.Slider(1.0, 15.0, value=7.0, step=0.5, label="Guidance Scale")
                    seed = gr.Number(label="Seed (-1 for random)", value=42, precision=0)

                generate_btn = gr.Button("Generate Image", variant="primary")

            with gr.Column(scale=1):
                image_output = gr.Image(label="Generated Image", type="pil")
                enhanced_output = gr.Textbox(label="Enhanced Prompt", lines=5)
                negative_output = gr.Textbox(label="Generated Negative Prompt", lines=3)
                style_tags_output = gr.Textbox(label="Style Tags", lines=2)
                seed_output = gr.Textbox(label="Used Seed", lines=1)
                status_output = gr.Textbox(label="Status", lines=7)

        generate_btn.click(
            fn=generate_image,
            inputs=[
                user_prompt,
                style,
                enhancer_mode,
                model_id,
                extra_negative_prompt,
                width,
                height,
                steps,
                guidance_scale,
                seed,
            ],
            outputs=[image_output, enhanced_output, negative_output, style_tags_output, seed_output, status_output],
        )

    return demo


if __name__ == "__main__":
    app = build_demo()
    app.launch(server_name="127.0.0.1", server_port=7860, show_api=False)
