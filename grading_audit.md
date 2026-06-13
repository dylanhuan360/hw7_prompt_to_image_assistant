# TA-Style Grading Audit

This file records the final strict review before HW7 submission.

## Possible Deductions Checked

- Missing required files: fixed / not present.
- README missing architecture or run instructions: fixed / present.
- Workflow log missing Agent phases: fixed / present.
- No LLM component: fixed / OpenRouter enhancer included.
- App fails without API key: fixed / rule-based fallback included.
- No Diffusion model: fixed / Hugging Face Diffusers included.
- No Gradio UI: fixed / `app.py` uses Gradio Blocks.
- Unstable dependency versions: fixed / versions pinned in `requirements.txt`, including a Gradio 5.x pin verified for local serving.
- Generated cache files in repo: fixed / `__pycache__/` ignored and removed locally.
- Gradio local launch failure: fixed / app now binds to `127.0.0.1` and uses `show_api=False`.
- Demo material instructions unclear: fixed / README and `assets/demo_instructions.md` included.

## Remaining Student Action

The only remaining manual task is to create the actual submission demo file:

- `314831003_HW7.txt` containing the GitHub repo link
- `314831003_HW7.png` or `314831003_HW7.mp4` showing the running app

The student ID has already been filled in as `314831003`.
