"""A provincial or city issue must not become a second reservation."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

def api(path,*args):
    return json.loads(subprocess.check_output(["gh","api","repos/{owner}/{repo}/"+path,*args]))

def redirect(event, ids, apply=False):
    issue = event["issue"]
    if "pull_request" in issue or event["action"] not in ("opened","edited","reopened"):
        return
    if event["action"]=="edited" and "title" not in event.get("changes",{}):
        return
    match = re.fullmatch(r"(?:Text|Claim|Review|Lift|Meaning):\s*`?([a-z0-9_-]+)`?\s*",issue["title"],re.I)
    if not match or match[1].lower() not in ids:
        return
    number = int(issue["number"])
    path = f"issues/{number}"
    current = api(path)
    if current["state"]!="open" or current["title"]!=issue["title"] or "pull_request" in current:
        return
    pulls = api("pulls?state=open&per_page=100","--paginate","--slurp")
    for page in pulls:
        for pr in page:
            text = (pr["body"] or "")+" "+pr["title"]+" "+pr["head"]["ref"]
            if re.search(rf"(?:#|/issues/){number}\b",text) or match[1].lower() in text.lower():
                return
    if apply:
        latest = api(path)
        if latest["state"]!="open" or latest["title"]!=current["title"] or latest["updated_at"]!=current["updated_at"]:
            return
        api(path,"-X","PATCH","-f","state=closed","-f","state_reason=not_planned")
        api(path+"/comments","-f","body=Claims are managed in https://github.com/richardsondx/lean-canadian-law/issues to keep one reservation per task. Use the same title there. No reservation was made here.")
    return "central"

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--apply",action="store_true")
    print(redirect(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()),
                   json.loads(Path("docs/claim-ids.json").read_text()),parser.parse_args().apply))
