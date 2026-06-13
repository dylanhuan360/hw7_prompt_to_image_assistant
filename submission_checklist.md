# HW7 Submission Checklist

Before submitting, replace `<StudentID>` with your own student ID in the filenames below.

## Required Submission Files

- [ ] `<StudentID>_HW7.txt`

  This TXT file should contain the public GitHub repository link for this project.

  Example content:

  ```text
  https://github.com/<your-github-username>/hw7_prompt_to_image_assistant
  ```

- [ ] `<StudentID>_HW7.<ext>`

  This should be the App demonstration material. Use either a short video or a screenshot.

  Accepted examples:

  ```text
  <StudentID>_HW7.mp4
  <StudentID>_HW7.png
  ```

## Places To Replace StudentID

Replace `<StudentID>` with your actual student ID in:

- `<StudentID>_HW7.txt`
- `<StudentID>_HW7.mp4`, if submitting a video
- `<StudentID>_HW7.png`, if submitting a screenshot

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
