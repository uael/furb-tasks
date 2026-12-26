"""The list of a project. It stands beside the sessions, so no repository gets a file, and a kill or two who write at once lose nothing in SQLite."""
import difflib, json, os, sqlite3, sys, time

def _list():
  folder = os.environ["FURB_PROJECT"]
  os.makedirs(folder, exist_ok=True)
  db = sqlite3.connect(folder + "/tasks", timeout=8, isolation_level=None)
  db.execute("create table if not exists task(id integer primary key, row text)")
  db.execute("begin immediate")
  return db, [{"id": f"t{id}", **json.loads(row)} for id, row in db.execute("select id, row from task order by id")]

def tasks(words=None):
  """Those that are not over, or each one that holds these words."""
  rows = _list()[1]
  if words is None: return [r for r in rows if r["state"] in ("open", "look")]
  return [r for r in rows if all(word in json.dumps(r, ensure_ascii=False).casefold() for word in words.casefold().split())]

def change(name, do):
  """Change one task by its title or its id, for how it stands then. make lets a new one begin."""
  db, rows = _list()
  now, old = time.time(), [r for r in rows if name.casefold() in (r["id"], r["title"].casefold())]
  if not old and not do.pop("make", False):
    near = difflib.get_close_matches(name, [r["title"] for r in rows if r["state"] in ("open", "look")], 3, 0.4)
    sys.exit(f"No task is called {name!r}. " + (f"Near it: {', '.join(near)}" if near else "print(await tasks('')) shows all"))
  r = old[0] if old else {"title": name, "words": [], "steps": [], "agent": "", "faults": 0, "at": now}
  said, first = do.pop("say", None), do.pop("first", None)
  for one in [said or not old and first]:
    if one and one not in r["words"]: r["words"].append(one)
  if (plan := do.pop("steps", None)) is not None:
    came = [one for one in r["steps"] if one[1]]
    r["steps"] = came + [[text, "", 0] for text in plan if text not in [one[0] for one in came]]
  if tick := do.pop("tick", None):
    step = next((one for one in r["steps"] if one[0].casefold() == tick[0].casefold()), None)
    if not step: r["steps"].append(step := [tick[0], "", 0])
    step[1:] = tick[1] or "done", now
  left, was = [one[0] for one in r["steps"] if not one[1]], r.get("state", "")
  if do.get("state") in ("done", "look") and left and do["by"][0] != "@":
    sys.exit(f"{r['title']} stays open. Of these steps tick() has not said that they are done, or why not: {'; '.join(left)}")
  if do.get("state") == "open":
    r["again"] = r.get("again", 0) + (r.get("state") in ("done", "look"))
    for key in "result", "proof", "saw", "why", "by", "ended": r.pop(key, None)
  elif do.get("state") != "look" and "state" in do: r["ended"] = now
  r.update({key: value for key, value in do.items() if value != ""}, changed=now)
  id = r.pop("id", "t")[1:] or None
  id = db.execute("insert or replace into task values(?, ?)", (id, json.dumps(r))).lastrowid
  db.execute("commit")
  return {"id": f"t{id}", **r, "new": not old, "was": was}
