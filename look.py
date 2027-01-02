"""The list of a project. In SQLite a kill or two who write at once lose nothing."""
import difflib, json, os, sqlite3, sys, time

SESSION = os.environ.get("FURB_SESSION", "")

def _list():
  folder = os.environ["FURB_PROJECT"]
  os.makedirs(folder, exist_ok=True)
  db = sqlite3.connect(folder + "/tasks", timeout=8, isolation_level=None)
  db.execute("create table if not exists task(id integer primary key, row text)")
  db.execute("begin immediate")
  return db, [{"id": f"t{id}", **json.loads(row)} for id, row in db.execute("select id, row from task order by id")]

def _behind(rows, id):
  got = [id]
  for one in got: got += [r["id"] for r in rows if one in r.get("needs", []) and r["id"] not in got]
  return got

def _ordered(rows):
  """waits names what has to end before one, now is what its agent has in hand: one of 100, the last that he began, else what he listed for himself."""
  opens = {r["id"]: r for r in rows if r["state"] == "open"}
  for r in rows: r.update(mine=r.get("in") == SESSION, now=False, waits=[opens[id]["title"] for id in r.get("needs", []) if id in opens])
  heavy = lambda r: max(opens[id].get("weight", 0) for id in _behind([*opens.values()], r["id"]))
  rows = sorted(rows, key=lambda r: (r["state"] != "open", bool(r["waits"]), -heavy(r) if r["id"] in opens else 0, not r.get("from"), r["at"]))
  for who in {r["in"] for r in opens.values() if "in" in r}:
    if his := [r for r in rows if r["id"] in opens and r.get("in") == who and not r["waits"] and (r.get("begun") or not {"begun", "of"} & {*r})]: max(his, key=lambda r: (r.get("weight", 0) > 99, r.get("begun", 0)))["now"] = True
  return rows

def _found(rows, name, make=False):
  for r in rows:
    if name.casefold() in (r["id"], r["title"].casefold()): return r
  near = difflib.get_close_matches(name, [r["title"] for r in rows if r["state"] in ("open", "look")], 3, 0.4)
  if not make: sys.exit(f"No task is called {name!r}. Near it: {', '.join(near) or 'nothing'}. A new one needs its want")

def tasks(words=None):
  """Those not over, or by title, id or words."""
  rows = _ordered(_list()[1])
  if words is None: return [r for r in rows if r["state"] in ("open", "look")]
  said, holds = words.casefold(), lambda *those: [r for r in rows if all(one in json.dumps(r, ensure_ascii=False).casefold() for one in those)]
  return [r for r in rows if said in (r["title"].casefold(), r["id"])] or holds(said) or holds(*said.split())

def _share(a, b): return any(f"{x}/".startswith(f"{y}/") or f"{y}/".startswith(f"{x}/") for x in a.get("files", ()) for y in b.get("files", ()))

def take(ids, live, name):
  """Give the first of these that nobody has in hand, nor a file of it."""
  db, rows = had = _list()
  opens = {r["id"]: r for r in rows if r["state"] == "open"}
  busy = [r for r in opens.values() if r.get("in") in {*live} - {SESSION} and r.get("begun") and r["changed"] > time.time() - 3600]
  for id, read in ids:
    r = opens.get(id)
    if r and abs(r["changed"] - read) < 0.001 and ("begun" not in r or r.get("in") not in live) and not any(_share(one, r) for one in busy): return change(r["id"], {"agent": name, "begun": time.time(), "of": r["agent"]}, had)

def change(name, do, had=None):
  """Change one task by its title or id. make lets a new one begin, which who has."""
  db, rows = had or _list()
  if do.get("weight"): do["weight"] = int(do["weight"])
  now, old, who = time.time(), _found(rows, name, do.pop("make", False)), do.pop("who", "")
  if old and not had and "begun" in do and "in" not in do and old.get("in") != SESSION and ("agent" not in do or old["state"] == "open" and "begun" in old): sys.exit(f"{old['agent']} works on {old['title']}. Ask him, or take it by task(title, to=me.name)")
  r = old or {"title": name, "want": "", "steps": [], "agent": "", "at": now}
  if not old and who: do.setdefault("agent", who)
  if "agent" in do and (to := do.pop("in", SESSION)) != r.get("in"):
    r["in"] = to
    if "begun" in r: r["begun"] = 0  # given: his alone, and not in hand yet
  if said := do.pop("say", None): r["want"] = "\n".join(filter(None, [r["want"], ":\n".join(said)]))
  if came := do.pop("from", None): r["from"] = [*dict.fromkeys([*r.get("from", []), *(one if ":" in one else f"{SESSION[:8]}:{one}" for one in came)])]
  if (needs := do.pop("needs", None)) is not None:
    r["needs"] = [_found(rows, one)["id"] for one in needs]
    if old and {*r["needs"]} & {*_behind(rows, r["id"])}: sys.exit(f"{r['title']} cannot wait for what waits for it: {', '.join(needs)}")
  if (plan := do.pop("steps", None)) is not None:
    came = [one for one in r["steps"] if one[1]]
    r["steps"] = came + [[text, "", 0] for text in plan if text not in [one[0] for one in came]]
  if tick := do.pop("tick", None):
    word, those = tick[0].casefold(), {one[0].casefold(): one for one in r["steps"]}
    fits = [word] * (word in those) or [one for one in those if one.startswith(word)]
    if len(fits) != 1: sys.exit(f"Of these steps {len(fits)} begin so: {'; '.join(those)}")
    those[fits[0]][1:] = tick[1] or "done", now
    if r.get("in") == SESSION: r["begun"] = now
  left, was = [one[0] for one in r["steps"] if not one[1]], r.get("state", "")
  if do.get("state") in ("done", "look") and left and do["by"][0] != "@":
    sys.exit(f"{r['title']} stays open. Its steps left for tick(): {'; '.join(left)}")
  if do.get("state") == "open":
    r["again"] = r.get("again", 0) + (was in ("done", "look"))  # for lessons
    for key in ["result", "why", "by"] + ["proof", "saw", "begun", "of"] * (was != "open"): r.pop(key, None)
  elif do.get("state") != "look" and "state" in do: r["ended"] = now
  if do.get("begun") == 0: do["begun"] = r.get("begun", 0)
  r.update({key: value for key, value in do.items() if value != ""}, changed=now)
  id = r.pop("id", "t")[1:] or None
  r["id"] = f"t{db.execute('insert or replace into task values(?, ?)', (id, json.dumps(r))).lastrowid}"
  rows = _ordered(rows if old else [*rows, r])
  db.execute("commit")
  for key in "want", "steps": r[key] = r.pop(key)  # the log of a window cuts what comes after 8 KB
  ready = [one for one in rows if one["state"] == "open" and not one["waits"]]
  return {"was": was, **r, "beside": [one["title"] for one in ready if "begun" not in one and _share(one, r)], "frees": [one for one in ready if was == "open" and r["id"] in one.get("needs", []) and "in" in one]}
