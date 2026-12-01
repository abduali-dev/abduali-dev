# Publishing the profile README

This folder is the content of the public GitHub profile repository `abduali-dev/abduali-dev`.

1. Create a **public** repository named exactly `abduali-dev` if it does not already exist.
2. Upload the contents of this folder to the repository root, preserving the `assets/`, `scripts/`, and `.github/` directories.
3. Push the files to the `main` branch.
4. Open **Settings → Actions → General** and make sure Actions are allowed. Under Workflow permissions, choose **Read and write permissions** if the repository does not allow the workflow-level `contents: write` permission.
5. Open the **Actions** tab and run **Refresh GitHub account age** and **Update contribution snake** once with **Run workflow**. Both workflows also run automatically on schedule.

The account-age workflow fetches the exact public `created_at` timestamp from the GitHub REST API and rewrites only the section between `ACCOUNT_AGE_START` and `ACCOUNT_AGE_END`. It refreshes hourly.

The contribution-snake workflow uses `Platane/snk` to generate light and dark SVG animations from the public contribution graph. It refreshes daily. A new account or a quiet contribution graph naturally produces a sparse animation at first.

No personal access token or third-party Python package is required. The workflows use the repository's built-in `GITHUB_TOKEN`.
