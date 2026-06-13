# HW7 Submission Checklist

Before submitting, use the filenames below with student ID `314831003`.

## Required Submission Files

- [ ] `314831003_HW7.txt`

  This TXT file should contain the public GitHub repository link for this project.

  Example content:

  ```text
  https://github.com/<your-github-username>/hw7_prompt_to_image_assistant
  ```

- [ ] `314831003_HW7.<ext>`

  This should be the App demonstration material. Use either a short video or a screenshot.

  Accepted examples:

  ```text
  314831003_HW7.mp4
  314831003_HW7.png
  ```

## Student ID Filename Check

The student ID has already been filled in as `314831003` for:

- `314831003_HW7.txt`
- `314831003_HW7.mp4`, if submitting a video
- `314831003_HW7.png`, if submitting a screenshot

## Final Local Check

From the project folder, verify the app can start with:

```bash
pip install -r requirements.txt
python app.py
```

Then open:

```text
http://127.0.0.1:7860
```

The demo should show the input prompt, enhanced prompt, negative prompt, used seed, generated image, and status message.
