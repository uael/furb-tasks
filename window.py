"""tasks in the window: what waits for your look, what is in work and what is done, in the side and whole in /tasks."""
own = state("tasks", id="", how="", text="", caret=0)  # what he writes there: how is add, title or steps
HEADS = {"look": "To review", "new": "Just done", "open": "Open", "done": "Done", "dropped": "Dropped"}
STANDS = {"asks": "waits for your answer", "paused": "is paused", "halted": "cannot go on"}
ASKS = {"add": "Say what is still wrong, or add to it", "title": "Its title", "steps": "The steps to come, with ; between them"}

fresh = {}  # each task that he put there or changed, as it is then: a list that was read before comes later on a full machine
def those():
  rows = {r["id"]: r for r in look("tasks", "tasks", "") or []}
  return [*(rows | {id: max(r, rows.get(id, r), key=lambda one: one["changed"]) for id, r in fresh.items()}).values()]
def of(id): return next((r for r in those() if r["id"] == id), None)
ENDS = {"look": "asks", "done": "done", "dropped": "drop", "open": "todo"}

def agents(): return [s for s in stands.values() if s["project"] == view.talk.state.get("project") and s["does"] != "ended"]
def seen(): return f"tasks.{view.talk.state.get('project')}"  # when he last closed the list
def seen_until(): return me.notes.get(seen()) or me.now - 86400
def how(r): return "new" if r["state"] == "done" and r["ended"] > seen_until() and r["by"] != me.who else r["state"]
def worker(r): return next((s for s in agents() if s["name"] == r["agent"]), None)
def in_work(r): return r["state"] == "open" and (worker(r) or {}).get("does") in ("works", "waits")
def sorted_(): return sorted(those(), key=lambda r: ([*HEADS].index(how(r)), not in_work(r), how(r) == "new" and not r["steps"] and len(r.get("result", "")) <= 100, -r["changed"]))
def left(r): return [one[0] for one in r["steps"] if not one[1]]
def far(r, of_): return f"{len(r['steps']) - len(left(r))}{of_}{len(r['steps'])}"

def due(r):
  """When it should be done: for each step that is left the middle of what the others took."""
  at = [r["at"], *sorted(one[2] for one in r["steps"] if one[1])]
  took = sorted(b - a for a, b in zip(at, at[1:]))
  return max(me.now, at[-1]) + len(left(r)) * took[len(took) // 2] if took[1:] and left(r) else 0

def about(r):
  """What matters of it now, in one line."""
  if r["state"] == "dropped": return r["why"]
  if r.get("result"): return r["result"]
  if goal := r.get("goal"): return goal["why"] or f"Round {goal['rounds']}, {clock(goal['at'])}: {goal['last']}"
  if r["steps"]: return far(r, " of ") + "".join(f": {one}" for one in left(r)[:1]) + (f", done about {clock(due(r))}" if in_work(r) and due(r) else "")
  return next((said for _, said in r["words"]), "")

def tally():
  n = collections.Counter(map(how, those()))
  return [(f"{n[kind]} {HEADS[kind].lower()}", look_) for kind, look_ in (("look", "warn"), ("new", ""), ("open", "faint")) if n[kind]]

def rests_since():
  """Why nobody works, or nothing while somebody does."""
  if any(s["does"] in ("works", "waits") for s in agents()): return ""
  why = [f"{s['name']} {STANDS[s['does']]}{': ' * bool(s.get('why'))}{s.get('why', '')}" for s in agents() if s["does"] in STANDS]
  kinds = [*map(how, those())]
  if "look" in kinds: why.append("your look is next")
  return "Nobody works: " + ", ".join(why or ["the open ones wait for a word of yours"]) if why or "open" in kinds else "All is done"

@still
def named_by():
  """By the key of each message what became of the tasks that it asked for. Of messages with the same words the last one before that counts."""
  said, got = collections.defaultdict(list), collections.defaultdict(list)
  for s in view.talk.log:
    if isinstance(s, Said) and s.who[:1] == "@": said[s.who, s.text[:2000]].append(s)
  for r in those():
    for who, words in r["words"] if r["state"] != "open" else ():
      if at := [s for s in said[who, words[:2000]] if s.at <= r["changed"]]: got[at[-1].key].append(r)
  return got

@draws("marks")
def marks(below, s):
  """A message says what became of its tasks, in a narrow window by the sign alone. What he took back has the word alone, since its sign is that of a button."""
  if not (rows := named_by().get(s.key)): return below()
  kind = next(k for k in ENDS if any(r["state"] == k for r in rows))
  n, on_ = sum(r["state"] == kind for r in rows), "tasks" if rows[1:] else f"task {rows[0]['id']}"
  return [*[(*icon(ENDS[kind]), on_)] * (kind != "dropped"), *[(f"{n} " * (n > 1) + HEADS[kind].lower() + "  ", "dim", on_)] * (me.width >= 80 or kind == "dropped"), *below()]

@on("row")
def ends(t, r):
  """What an agent ended or took up again he reads in the talk. What he did himself he knows."""
  a = t.acts.get(r.get("name"))
  if not a or a.kind != "look" or a.words[:2] != ["tasks", "change"] or not isinstance(a.value, dict): return
  new, by = a.value, t.acts.get(a.by)
  fresh[new["id"]] = new
  if new["state"] == new["was"] or new["state"] == "open" and not new["was"] or by and by.who == me.who: return
  emit("finished", t, a.last, new["changed"], f"task {new['id']}", {"dropped": "Dropped: ", "open": "Open again: "}.get(new["state"], "") + new["title"], new["words"][-1][1] if new["state"] == "open" and new["words"] else new.get("result", ""), ENDS[new["state"]])

@draws("ended")
def ended(below, s):
  """Its sign is that of now, also once he ended it himself."""
  if r := of(s.on[5:]): s.sign = ENDS[r["state"]]
  return below()

@draws("work")
def work(below, wide):
  rows = [r for r in sorted_() if how(r) in ("look", "new", "open")]
  if not those(): return below()
  def one(r):
    at = far(r, "/") if r["steps"] and how(r) == "open" else clock(r["ended"]) if how(r) == "new" else ""
    name = short(r["title"], wide - 5 - len(at))
    yield text(*(shine(name) if in_work(r) else [(name, "dim" if how(r) == "open" else "")]), lead="  " if how(r) == "open" else icon(ENDS[r["state"]]), right=(at, "faint"), cut=True, on=f"task {r['id']}")
    if in_work(r) and left(r): yield text((left(r)[0], "faint"), lead="    ", cut=True, on=f"task {r['id']}")
  more, why = [text((f"{len(rows) - 5} more", "faint"), lead="  ", on="tasks")] * (len(rows) > 5), rests_since()
  return column("", text(("Tasks", "bold"), *[(f"  {said}", look_) for said, look_ in tally()[:2]], cut=True, on="tasks"), *[node for r in rows[:5] for node in one(r)], *more, *[text((why, "faint"), lead="  ")] * bool(why), below())

@draws("standing")
def standing(below):
  """In the foot, where no side shows."""
  return [*(below() or []), *[(said, look_, "tasks") for said, look_ in tally()[:1]]] if me.wide == me.width else below()

def changes(r, said="", **do):
  """Change a task at once, with no agent between. Who works on it reads what he said of it."""
  def comes(got, why):
    fresh.pop(r["id"], None)
    if why: notice(why, "bad")
    else: fresh[got["id"]] = got
  steps = [one for one in r["steps"] if one[1]] + [[one, "", 0] for one in do["steps"]] if "steps" in do else r["steps"]
  fresh[r["id"]] = r | do | {"steps": steps, "changed": me.now}
  send("look", then=comes, kit="tasks", name="change", words=[r["id"], do])
  if said and worker(r): send("say", worker(r)["id"], text=said, about=r["title"])

def ordered(r, steps): changes(r, f"The steps are now: {'; '.join(steps)}", steps=steps)
def writes(r, how_): own.update(id=r["id"], how=how_, text={"title": r["title"], "steps": "; ".join(left(r))}.get(how_, "")); own.caret = len(own.text); show_view("Tasks", at=r["id"])

def step_acts(rest):
  """A step that is left goes to another place, or away."""
  id, n = rest.split()
  r, n = of(id), int(n)
  steps = left(r); one = steps.pop(n)
  to = lambda at: lambda: ordered(r, steps[:at] + [one] + steps[at:])
  return [["do it sooner", to(max(0, n - 1))], ["do it later", to(n + 1)], ["drop it", lambda: ordered(r, steps)], ["change the steps", lambda: writes(r, "steps")]]

def takes():
  r, how_, said, own.how = of(own.id), own.how, own.text.strip(), ""
  if how_ == "steps": ordered(r, [one.strip() for one in said.split(";") if one.strip()])
  elif said and how_ == "title": changes(r, title=said)
  elif said: changes(r, said, state="open", say=[me.who, said])

def gives(r, id):
  """The task goes to a session. Who had it hears of that."""
  name = stands[id]["name"]
  if r["agent"] != name: changes(r, f"{name} works on it from here on", agent=name)
  send("say", id, text=f"Work on this task now: {r['title']}")
  notice(f"{name} has it", "good")

def acts(r):
  """What he can do with a task: a key, its words and the act."""
  add, drop, title = lambda: writes(r, "add"), ("d", "drop it", lambda: changes(r, state="dropped", by=me.who, ended=me.now, why=f"{me.who} dropped it")), ("t", "title", lambda: writes(r, "title"))
  done = lambda: changes(r, state="done", by=me.who, ended=me.now)
  if r["state"] == "look": return [("enter", "it is done", done), ("a", "say what is wrong", add), drop, title]
  if r["state"] != "open": return [("enter", "open it again", add), title]
  whom = [(s["id"], s["name"]) for s in sorted(agents(), key=lambda s: (s["name"] != r["agent"], s["id"] != view.id))]
  works = ("w", "choose who works on it", lambda: (show_view("Tasks", at=r["id"]), one("Tasks").asks("Who works on it", lambda id: gives(r, id), those=whom)))
  return [("enter", "add to it", add), works, ("s", "change the steps", lambda: writes(r, "steps")), ("f", "it is done", done), drop, title]

def quotes(r):
  """All that people said of it, its steps, and what a run or an agent says, but for what its row holds."""
  for who, said in r["words"]:
    if said != about(r): yield text((f"“{short(re.sub(r'.image [^]]*.', '⊡ image', said), 600)}”", "dim"))
  for step, state_, _ in r["steps"]: yield text((step, "" if step in left(r)[:1] else "dim"), *[(f"  not done: {state_}", "faint")] * (state_ not in ("", "done")), lead=icon("done") if state_ == "done" else [("– " if state_ else "· ", "faint")], on="" if state_ else f"step {r['id']} {left(r).index(step)}")
  if r.get("goal"): yield text(("Goal  ", "faint"), (r["goal"]["command"], "string"), (f"  {about(r)}", "dim"))
  if r.get("proof"): yield text(("Proof  ", "faint"), (r["proof"], "string"), (f"  {r.get('saw', '')}", "dim"), cut=True)
  yield text((f"{r['state'].capitalize()} {clock(r['ended'])} by {r['by']}" if "ended" in r else f"Waits for your look since {clock(r['changed'])}" if r["state"] == "look" else f"Open since {clock(r['at'])}" + f", with {r['agent']}" * bool(r["agent"]) + (f", until {clock(r['until'])}" if r.get("until") else ""), "faint"))

class Tasks(Sheet):
  reads = True
  named = ""  # the one that he pressed, also when it is over
  empty = "What outlives a reply stands here until a run shows it done. Type what you want, and enter adds it"
  def rows(self):
    got, head = [], ""
    over = [r["id"] for r in sorted_() if how(r) == "done"][5:] + [r["id"] for r in those() if how(r) == "dropped"]
    for r in [r for r in sorted_() if self.sought or r["id"] == self.named or r["id"] not in over]:
      if how(r) != head and not self.sought: head = how(r); got.append(item("", (HEADS[head], "warn" if head == "look" else "dim")))
      name = shine(r["title"]) if in_work(r) else [(r["title"], "bold" if how(r) in ("look", "new") else "")]
      got.append(item(r["id"], [*name, (f"   {short(about(r), 2000)}", "dim")], (clock(r.get("ended") or r["changed"]), "faint"), acts(r), lambda r=r: [*quotes(r)], " ".join(said for _, said in r["words"])))
    why = rests_since()
    return [item("", (why, "faint"))] * bool(why and got) + got + [item("adds", (f"Add “{self.sought}”", ""), does=[("enter", "add", self.adds)])] * bool(self.sought)
  def adds(self):
    said, self.sought = " ".join(self.sought.split()).rstrip("."), ""
    title = short(said, 60)
    changes({"id": title, "title": title, "words": [], "steps": [], "agent": "", "at": me.now}, make=True, state="open", **({"say": [me.who, said]} if title != said else {}))
  def head(self):
    if not own.how: return super().head()
    to = own.how != "title" and worker(of(own.id))
    said = ASKS[own.how] + (f", for {to['name']}" if to else "") + "  "
    return row(text((said, "dim"), w=len(said) + 2, left=2), edit(own.text, own.caret, grow=True))
  def keys(self): return [("enter", "send", takes), ("esc", "back", lambda: own.update(how=""))] if own.how else super().keys()
  def type(self, name, said):
    if not own.how: return super().type(name, said)
    own.text, own.caret = edit_by(own.text, own.caret, name, said)
  def ends(self):
    """Who closes the list has seen what was new."""
    if not self.sought: send("note", name=seen(), value=me.now)
    super().ends()

@command
def tasks():
  """What waits for your look, what is in work and what is done"""
  show_view("Tasks")
press("tasks", tip="click to open the list")(lambda _: tasks())
press("task", tip=lambda id: short(" · ".join(said for _, said in (of(id) or {"words": []})["words"]), 300) or "click to open it")(lambda id: show_view("Tasks", at=id, named=id))
menu("task")(lambda id: [*[[word, does] for _, word, does in acts(of(id))], ["copy it", lambda: copy(f"{of(id)['title']}: {about(of(id))}")]])
press("step", tip="click to do it sooner, the right button has more")(lambda rest: step_acts(rest)[0][1]())
menu("step")(step_acts)
