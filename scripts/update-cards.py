import json, os, html, textwrap, urllib.request
from pathlib import Path

REPOSITORIES = {
    "rigbox-dev": ["rigbox-examples", "deploy-action", "codeindex", "docs"],
    "mac-studio-meme": ["mac"],
}
COLORS = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Python": "#3572A5", "Rust": "#dea584", "C++": "#f34b7d", "Shell": "#89e051", "Go": "#00ADD8", "MDX": "#fcb32c"}
def fetch(repo):
    request = urllib.request.Request("https://api.github.com/repos/" + repo, headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json", "User-Agent": "organization-profile-cards"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)
def render(repo, theme):
    dark = theme == "dark"
    bg, border, fg, link = ("#0d1117", "#3d444d", "#9198a1", "#58a6ff") if dark else ("#ffffff", "#d1d9e0", "#59636e", "#0969da")
    title = html.escape(repo["full_name"])
    desc = textwrap.shorten(repo.get("description") or repo["name"], width=65, placeholder="...")
    lines = textwrap.wrap(desc, width=48)[:2]
    description = "".join(f'<text x="22" y="{61+i*18}" fill="{fg}" font-size="13">{html.escape(line)}</text>' for i,line in enumerate(lines))
    language = repo.get("language") or "Documentation"
    color = COLORS.get(language, "#8b949e")
    stars, forks = repo["stargazers_count"], repo["forks_count"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="520" height="150" viewBox="0 0 520 150" role="img" aria-labelledby="title">
<title id="title">{title}: {html.escape(language)}, {stars} stars, {forks} forks</title>
<rect x="1" y="1" width="518" height="148" rx="6" fill="{bg}" stroke="{border}"/>
<g font-family="Arial,Helvetica,sans-serif">
<g transform="translate(22 21)" fill="none" stroke="{fg}" stroke-width="1.5"><path d="M2 1h12v18H4a3 3 0 0 1-3-3V3a2 2 0 0 1 1-2z"/><path d="M1 14h13"/></g>
<text x="46" y="36" fill="{link}" font-size="16" font-weight="600">{title}</text>
{description}
<circle cx="27" cy="121" r="5" fill="{color}"/>
<text x="39" y="125" fill="{fg}" font-size="13">{html.escape(language)}</text>
<g transform="translate(210 113)" fill="none" stroke="{fg}" stroke-width="1.5" stroke-linejoin="round"><path d="m8 0 2.5 5 5.5.8-4 3.9.9 5.5L8 12.6l-4.9 2.6.9-5.5-4-3.9 5.5-.8z"/></g>
<text x="234" y="125" fill="{fg}" font-size="13">{stars}</text>
<g transform="translate(330 113)" fill="none" stroke="{fg}" stroke-width="1.5"><circle cx="3" cy="3" r="2.4"/><circle cx="15" cy="3" r="2.4"/><circle cx="3" cy="15" r="2.4"/><path d="M3 5.5v7M15 5.5a6 6 0 0 1-6 6H5.5"/></g>
<text x="355" y="125" fill="{fg}" font-size="13">{forks}</text>
</g></svg>
'''
def main():
    owner = os.environ["GITHUB_REPOSITORY"].split("/")[0]
    # Fetch everything before replacing cards, so API failures leave existing cards intact.
    repos = [fetch(owner + "/" + name) for name in REPOSITORIES[owner]]
    target = Path("profile/cards")
    target.mkdir(parents=True, exist_ok=True)
    for repo in repos:
        for theme in ("light", "dark"):
            (target / (repo["name"] + "-" + theme + ".svg")).write_text(render(repo, theme))
if __name__ == "__main__":
    main()
