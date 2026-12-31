# Profile README scene: setup and swap back

- `README.md`: the animated desk scene on top, then the profile text and the stack card.
- `out/desk.svg`: the scene. The GitHub Action redraws it every hour.
- `out/stack.svg`: the tech stack card, drawn by `generator/stack.py`.
- `generator/`, `config.json`: the script and settings (username ahmartariq, Islamabad weather).
- `.github/workflows/readme-scenes.yml`: the hourly Action.

## Private commits
Add a repository secret named `PRIVATE_COMMITS_TOKEN` (Settings > Secrets and variables > Actions).
Its value is a fine-grained token with Repository access "All repositories" and Contents read-only.
For Tixer Tech repos too, make a second token with Tixer Tech as resource owner and put both in the
secret separated by a comma. Private commits show only as "pushed N commits to a private repo",
with no repo name and no message.

## Swap back
The old README and its full history are in the private repo ahmartariq-readme-archive.
