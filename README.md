# LIghtJUNction Open-Source Project Index

<!-- readmeter:views -->
![README](https://github.com/LIghtJUNction/gh-readmeter/releases/download/portfolio-readmeters/repo-1442847863.gif)![README views (estimated)](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Frepos%2FLIghtJUNction%2Fgh-readmeter%2Freleases%2Fassets%2F872157115&query=%24.download_count&label=README%20%E6%9F%A5%E7%9C%8B%E6%AC%A1%E6%95%B0%EF%BC%88%E4%BC%B0%E7%AE%97%EF%BC%89&style=flat-square&labelColor=24292f&color=087f70)
<!-- /readmeter:views -->

[Browse the project index](https://lightjunction.github.io/index/) · [GitHub profile](https://github.com/LIghtJUNction)

The index lists LIghtJUNction's public GitHub repositories. Search by name, description, or topic, filter by programming language, and sort by stars, latest push, or name. Turn on **Include forks** to see forks. Archived projects carry an **Archived** label.

The static homepage includes repository names, descriptions, and links. You can browse the projects with JavaScript disabled. Search, filters, and sorting require JavaScript.

## Run locally

Use Python 3.10 or later. JavaScript syntax checks require Node.js. The site has no third-party runtime dependencies.

```sh
python scripts/update.py                 # Build dist/ from the committed snapshot
python -m http.server 8000 --directory dist
```

Open <http://localhost:8000>. To refresh the snapshot:

```sh
GH_TOKEN="$(gh auth token)" python scripts/update.py --refresh
```

The token is used only for API requests. Omit it to use GitHub's anonymous rate limit. The snapshot contains only public repositories.

## Checks, refreshes, and deployment

GitHub Actions runs unit tests, checks JavaScript syntax, and builds the site for pushes and pull requests. The main-branch workflow also refreshes the snapshot and deploys to GitHub Pages.

The scheduled refresh runs daily at 22:23 UTC (06:23 the following day in Taipei). To trigger a refresh manually, select **Run workflow** in Actions. GitHub can delay scheduled runs or pause them for inactive repositories. The workflow commits `site/projects.json` when the data changes. If the API fails or returns an empty list, the workflow stops and keeps the previous snapshot and deployment.

For initial setup, choose **GitHub Actions** as the source in **Settings → Pages**. The built-in `GITHUB_TOKEN` is sufficient. Refresh and deployment run in the same workflow because commits made with that token do not trigger a second push workflow.

## Validate changes

```sh
python -m unittest discover -s tests -v
node --check site/app.js
python scripts/update.py
```

The page files live in `site/`, the refresh and build code in `scripts/update.py`, and the workflow in `.github/workflows/index.yml`. After changing the page, check the desktop and mobile layouts, search, filters, and empty results. See [AGENTS.md](AGENTS.md) for repository guidelines.

For API and deployment details, see the [GitHub REST API documentation](https://docs.github.com/en/rest/repos/repos) and the [GitHub Pages workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
