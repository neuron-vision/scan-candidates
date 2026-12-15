# scan-candidates

Two Always Free VMs pull this repo every hour, rank the plan, and open a pull request that updates the RSS feed. Full-scan machines read the feed. They do not run the predictor.

## Where data comes from

`plan/repos.json` on `main` is the only input. Edit that file (or replace it from an upstream export) and the next hour picks it up with `git pull`. Each entry is a repo name, language, `pushed_at`, star count, and an archived flag.

## Where candidates go

The predictor writes `feed/candidates.xml`. The hourly job commits that file on `candidates/YYYYMMDDTHH` and opens a pull request into `main`.

GitHub Pages serves the merged file for free:

`https://neuron-vision.github.io/scan-candidates/feed/candidates.xml`

Pages is on for the `main` branch, site root `/`. Scanners poll that URL.

## Predictor

`scan_candidates.predict` keeps a repo when it is not archived, its language is one of python, javascript, typescript, go, rust, or java, and it was pushed in the last 180 days. A push in the last 30 days and a star count under 50 raise the score. Swap this function for a model later. The feed format stays the same.

## Tests

```sh
python3 -m pytest
```
