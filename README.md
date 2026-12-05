# The Daily Brief

A once-a-day, mobile-friendly news website. A scheduled GitHub Action collects RSS headlines and short descriptions, creates a dated edition, and publishes it with GitHub Pages. No API key or paid service is required.

## Setup

1. Create a **public** GitHub repository and add the contents of this folder at its root.
2. In the repository, open **Settings → Pages → Build and deployment** and select **GitHub Actions** as the source.
3. In **Actions**, run **Publish daily edition** once using **Run workflow**. The website URL appears in the deployment details and in Settings → Pages.
4. The workflow runs every day at **08:15 India time** (02:45 UTC). GitHub schedules may run late or occasionally be missed. Check the edition date displayed on the site.

To preview locally, run `python3 -m http.server 8000` in this folder and open `http://localhost:8000`. To refresh content locally, run `python3 scripts/build_edition.py` (internet access is required). Sources and section counts live in `scripts/build_edition.py`.

The script never silently replaces an edition with an empty one: if every source fails, it exits with an error and the previous published edition remains available. It keeps the most recent 30 editions. The first version uses BBC News RSS for all four sections; feed descriptions are brief publisher-provided excerpts, attributed and linked to the original. This project does not produce independent reporting or AI-written summaries. Check each publisher's feed terms before expanding sources or using the site commercially.
