"""GitHub'dan güncel sayıları alıp data.json dosyasına yazar. GITHUB_TOKEN ister."""
import json, os, pathlib, urllib.request

root = pathlib.Path(__file__).resolve().parent.parent
login = json.loads((root / "profile.json").read_text(encoding="utf-8"))["login"]
query = """query($login:String!){user(login:$login){
  contributionsCollection{totalCommitContributions
    contributionCalendar{weeks{contributionDays{date contributionCount}}}}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
    nodes{name languages(first:20){edges{size node{name}}}}}}}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    json.dumps({"query": query, "variables": {"login": login}}).encode(),
    {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-readme"})
with urllib.request.urlopen(req, timeout=30) as r:
    body = json.load(r)
if body.get("errors") or not body["data"]["user"]:
    raise SystemExit(f"GitHub API hatası: {body}")
user = body["data"]["user"]
cc = user["contributionsCollection"]
langs = {}
for repo in user["repositories"]["nodes"]:
    if repo["name"] == login:  # profil reposunun kendi kodu sayılmasın
        continue
    for e in repo["languages"]["edges"]:
        langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
days = [[d["date"], d["contributionCount"]]
        for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
(root / "data.json").write_text(json.dumps(
    {"days": days, "commits": cc["totalCommitContributions"], "languages": langs}), encoding="utf-8")
