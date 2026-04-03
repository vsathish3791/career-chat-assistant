---
title: Career conversation
emoji: 💼
colorFrom: indigo
colorTo: blue
sdk: gradio
app_file: app.py
pinned: false
license: mit
---

Chat about career background, skills, and projects. Powered by OpenAI using a local summary and LinkedIn export PDF under `career_chat/me/`.

## Setup (one time on Hugging Face)

1. Create a Space: [huggingface.co/new-space](https://huggingface.co/new-space) → **SDK: Gradio**.
2. Clone the Space repo, then copy **everything inside this `hf_space` folder** into the clone (so `app.py` is at the repository root), commit, and push.
3. Open the Space → **Settings** → **Variables and secrets** → add as **Secrets** (not public):
   - `OPENAI_API_KEY` — required.
   - Optional: `OPENAI_MODEL` (default `gpt-4o-mini`), `PUSHOVER_TOKEN`, `PUSHOVER_USER`.
4. Wait for the build to finish; your public URL is  
   `https://huggingface.co/spaces/<your-username>/<space-name>`  
   Use that link on LinkedIn.

## Updating the app

After you change code under `career_chat/` in your main project, run from the project root (Windows):

`robocopy career_chat hf_space\career_chat /E /XD __pycache__`

Then commit and push the Space repo again.

## Privacy

This layout includes `career_chat/me/` (summary + PDF) in the repository. For a **public** Space, anything you push can be downloaded—only include what you are okay sharing. You can use a **private** Space (paid tier) or trim files and rely on `summary.txt` only.
