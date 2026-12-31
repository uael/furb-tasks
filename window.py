"""The list in the side, and whole in /tasks."""
HEADS = {"look": "To review", "new": "Just done", "open": "Open", "done": "Done", "dropped": "Dropped"}

fresh = {}  # each task that he changed, as it is then: a list that was read before can come later
def those():
  rows = {r["id"]: r for r in look("tasks", "tasks", "") or []}
  return [*(rows | {id: max(rows.get(id, r), r, key=lambda one: one["changed"]) for id, r in fresh.items()}).values()]
def of(id): return next((r for r in those() if r["id"] == id), None)
ENDS = {"look": "asks", "done": "done", "dropped": "drop", "open": "todo"}

def agents(): return [s for s in stands.values() if s["project"] == view.talk.state.get("project") and s["does"] != "ended"]
def seen(): return f"tasks.{view.talk.state.get('project')}"
def how(r): return "new" if r["state"] == "done" and r["changed"] > (me.notes.get(seen()) or me.now - 86400) and r["by"] != me.who else r["state"]
def worker(r): return next((s for s in agents() if s["id"] == r.get("in")), None)
def in_work(r): return r["state"] == "open" and r.get("now") and (worker(r) or {}).get("does") in ("works", "waits")
def titled(r, look_=""): return shine(unmarked(r["title"])) if in_work(r) else [(unmarked(r["title"]), look_)]
def sorted_(): return sorted(those(), key=lambda r: ([*HEADS].index(how(r)), not in_work(r), r["state"] != "open" and -r["changed"]))
def left(r): return [one[0] for one in r["steps"] if not one[1]]
def far(r, of_): return f"{len(r['steps']) - len(left(r))}{of_}{len(r['steps'])}"

def about(r):
  if said := r.get("why") or r.get("result"): return said
  if r.get("waits"): return f"waits for {', '.join(r['waits'])}"
  if r["state"] == "open" and r.get("proof"): return f"Check {r['rounds']}, {clock(r['changed'])}: {r['saw']}"
  if r["steps"]: return far(r, " of ") + "".join(f": {one}" for one in left(r)[:1])
  return r["want"]

def tally():
  n = collections.Counter(map(how, those()))
  return [(f"{n[kind]} {HEADS[kind].lower()}", look_) for kind, look_ in (("look", "warn"), ("new", ""), ("open", "faint")) if n[kind]]

@still
def asked():
  """By the key of a message what became of the tasks that it asked for."""
  got = collections.defaultdict(list)
  for r in those():
    for one in r.get("from", []) * (r["state"] != "open"): got[one].append(r)
  return got

@draws("marks")
def marks(below, s):
  """A word and no sign, since that of what he took back is a button elsewhere."""
  if not (rows := asked().get(f"{view.talk.id[:8]}:{s.row}")): return below()
  r = min(rows, key=lambda r: [*ENDS].index(r["state"]))
  return [(HEADS[r["state"]].lower() + "  ", "warn" if r["state"] == "look" else "dim", f"task {r['id']}"), *below()]

@on("row")
def ends(t, r):
  """What an agent ended or took up again he reads in the talk. What he did himself he knows."""
  a = t.acts.get(r.get("name"))
  if not a or a.words[:2] != ["tasks", "change"] or not isinstance(a.value, dict): return
  new, by = a.value, t.acts.get(a.by)
  if new["state"] == new["was"] or new["state"] == "open" and not new["was"] or by and by.who == me.who: return
  on_, title = f"task {new['id']}", {"dropped": "Dropped: ", "open": "Reopened: "}.get(new["state"], "") + new["title"]
  what = new["want"] if new["state"] == "open" else new.get("result", "")
  had = [s for s in t.log if is_a("task end", s) and s.on == on_]
  if any(s.row >= a.last for s in had): return
  for s in had: t.log.remove(s)  # its newest row alone stays, so one task never says two
  t.log.append(Said(t, a.last, new["changed"], "", title, sort="task end", more=what, sign=ENDS[new["state"]], on=on_))

@draws("task end")
def ended(below, s):
  if r := of(s.on[5:]): s.sign = ENDS[r["state"]]
  return column("", text((unmarked(s.text), "dim"), lead=icon(s.sign), right=(clock(s.at), "faint"), cut=True, left=2, inset=2, on=s.on), *[text(short(unmarked(s.more), 600), lead="  ", most=2, left=2, inset=2, on=s.on)] * bool(s.more))

def sign_of(how_): return icon("done") if how_ == "done" else ("– " if how_ else "· ", "faint")
def next_steps(r, most):
  """Its steps, from the last one before the step in hand."""
  steps, on_ = r["steps"], f"task {r['id']}"
  now = next((n for n, one in enumerate(steps) if not one[1]), len(steps))
  lo = max(0, min(now - 1, len(steps) - most)); more = len(steps) - lo - most
  rows = [text((unmarked(step), "" if n == now else "faint"), lead=[("  ", ""), sign_of(state_)], cut=True, on=on_) for n, (step, state_, _) in enumerate(steps)][lo:lo + most]
  if lo: rows[0] = text((f"{lo + 1} done", "faint"), lead=[("  ", ""), icon("done")], on=on_)
  if more > 0: rows[-1] = text((f"{more + 1} more", "faint"), lead=[("  ", ""), ("… ", "faint")], on=on_)
  return rows

@draws("work")
def work(below, wide):
  if not those(): return below()
  rows = [r for r in sorted_() if how(r) in ("look", "new", "open")]
  alone = sum(r["state"] == "open" for r in rows) == 1
  def one(r):
    open_, on_ = r["state"] == "open", f"task {r['id']}"
    at = far(r, "/") if r["steps"] and open_ else clock(r["changed"]) if how(r) == "new" else ""
    yield text(*titled(r, "dim" * open_), lead="  " if open_ else icon(ENDS[r["state"]]), right=(at, "faint"), cut=True, on=on_)
    if open_ and alone: yield from next_steps(r, 8)
    elif in_work(r) and left(r): yield text((unmarked(left(r)[0]), "faint"), lead="    ", cut=True, on=on_)
  return column("", text(("Tasks", "bold"), *[(f"  {said}", look_) for said, look_ in tally() if look_], cut=True, on="tasks"), *[node for r in rows[:5] for node in one(r)], below())

class Steps(View):
  """With no sidebar the steps of the task in hand stand over the input."""
  def of(self): return next((r for r in those() if r["state"] == "open" and r.get("now") and r.get("in") == view.id and left(r)), None) if me.wide == me.width and not questions() else None
  def stands(self): return bool(self.of())
  def draw(self):
    r = self.of()
    return column("", text(*titled(r), right=(far(r, "/"), "faint"), cut=True, left=2, inset=2, on=f"task {r['id']}"), column(*next_steps(r, min(8, max(3, me.height // 6))), inset=2), "")

@draws("standing")
def standing(below):
  return [*(below() or []), *[(said, look_, "tasks") for said, look_ in tally()[:1] if look_ != "faint" or not one("Steps").stands()]] if me.wide == me.width else below()

def changes(r, said="", **do):
  def comes(got, why):
    fresh.pop(r["id"], None)
    if why: return notice(why, "bad")
    fresh[got["id"]] = got
    for one in [got] * ("in" in do) + got["frees"] * (not settings["hold"]): send("say", one["in"], text=f"Work on this task now: {one['title']}")
  steps = [one for one in r["steps"] if one[1]] + [[one, "", 0] for one in do["steps"]] if "steps" in do else r["steps"]
  fresh[r["id"]] = r | do | {"steps": steps, "changed": me.now}
  send("look", then=comes, kit="tasks", name="change", words=[r["id"], do])
  if said and worker(r): send("say", worker(r)["id"], text=said, about=r["title"])

def ordered(r, steps): changes(r, f"The steps are now: {'; '.join(steps)}", steps=steps)
def fills(r, said, then, *text, **those):
  show_view("Tasks", at=r["id"]); one("Tasks").asks(said, lambda got: got.strip() and then(got.strip()), *text, **those)
def adds(r): fills(r, "Say what's still wrong, or add details" + (f", for {worker(r)['name']}" if worker(r) else ""), lambda said: changes(r, said, state="open", say=[me.who, said]), "")

def step_acts(rest):
  id, n = rest.split()
  r, n = of(id), int(n)
  steps = left(r); step = steps.pop(n)
  to = lambda at, *said: lambda: ordered(r, steps[:at] + [*said] + steps[at:])
  return [["move up", to(max(0, n - 1), step)], ["move down", to(n + 1, step)], ["edit", lambda: fills(r, "Step", lambda said: to(n, said)(), step)], ["remove", to(n)]]

def gives(r, id): changes(r, f"{stands[id]['name']} works on it from here on" * (r.get("in") != id), agent=stands[id]["name"], **{"in": id})

def acts(r):
  add, drop, page = lambda: adds(r), ("d", "drop", lambda: changes(r, state="dropped", by=me.who, why=f"{me.who} dropped it")), ("v", "read", lambda: show_view("Whole", named=r["id"], title=unmarked(r["title"]), place=seen(), back=keys.on == "Tasks"))
  done = lambda: changes(r, state="done", by=me.who)
  if r["state"] == "look": return [("enter", "mark as done", done), page, ("a", "say what's wrong", add), drop]
  if r["state"] != "open": return [("enter", "reopen", add), page]
  works = ("w", "assign", lambda: fills(r, "Assign to", lambda id: gives(r, id), those=[(s["id"], s["name"]) for s in sorted(agents(), key=lambda s: (s is not worker(r), s["id"] != view.id))]))
  return [("enter", "say more", add), page, works, drop, ("s", "add step", lambda: fills(r, "New step", lambda said: ordered(r, [*left(r), said]), "")), ("f", "done", done)]

def quotes(r, row=None):
  """The list cuts its end, so what is left stands first and what is done last. row: what its row there holds whole."""
  steps = lambda over: [text(*inline(step, "" if step in left(r)[:1] else "dim"), *[(f"  skipped: {unmarked(state_)}", "faint")] * (state_ not in ("", "done")), lead=sign_of(state_), on="" if state_ else f"step {r['id']} {left(r).index(step)}") for step, state_, _ in r["steps"] if bool(state_) == over]
  says = lambda said: [text(*inline(re.sub(r"^.image [^]]*.$", "⊡ image", line), "dim")) for line in said.splitlines()] * (said != row)
  yield from says(r.get("why") or r.get("result") or "") + steps(False)
  if r.get("proof"): yield text(("Proof  ", "faint"), (r["proof"], "string"), ("  " + r.get("saw", ""), "dim"), cut=row is not None)
  who = f"by {r['by']}" if "by" in r else r["agent"] and f"assigned to {r['agent']}" + ", whose session ended" * (not worker(r))
  yield text((", ".join(filter(None, [f"{HEADS[r['state']]} since {clock(r['at' if r['state'] == 'open' else 'changed'])}", who, r.get("until") and f"due {clock(r['until'])}", r.get("weight") and f"weight {r['weight']}"])), "faint"))
  for those_ in says(r["want"]), steps(True): yield from [""] * bool(those_) + those_

class Whole(Page):
  named = place = back = ""
  def stands(self): return super().stands() and self.place == seen() and of(self.named)
  def body(self): return [box(column(*quotes(of(self.named))), edge="none", left=2, inset=2)]
  def ends(self): show_view("Tasks", at=self.named, named=self.named) if self.back else super().ends()

class Tasks(Sheet):
  reads = True
  named = ""  # the one that he pressed, also when it is over
  empty = "No tasks yet. Type what you want done, and press enter to add it"
  def rows(self):
    got, head = [], ""
    over = [r["id"] for r in sorted_() if how(r) == "done"][5:] + [r["id"] for r in those() if how(r) == "dropped"]
    for r in [r for r in sorted_() if self.sought or r["id"] == self.named or r["id"] not in over]:
      if how(r) != head and not self.sought: head = how(r); got.append(item("", (HEADS[head], "warn" if head == "look" else "dim")))
      got.append(item(r["id"], [*titled(r, "bold" * (how(r) in ("look", "new"))), (f"   {short(unmarked(about(r)), 2000)}", "dim")], (r["state"] == "open" and (worker(r) or {}).get("name") or clock(r["changed"]), "faint"), acts(r), lambda r=r: [*quotes(r, about(r) * (len(r["title"] + about(r)) < 60))], r["want"]))
    return got + [item("adds", (f"Add “{self.sought}”", ""), does=[("enter", "add", self.adds)])] * bool(self.sought)
  def adds(self):
    said, self.sought = " ".join(self.sought.split()).rstrip("."), ""
    title = short(said, 60)
    changes({"id": title, "title": title, "want": "", "steps": [], "agent": "", "at": me.now}, make=True, state="open", **({"say": [me.who, said]} if title != said else {}))
  def ends(self):
    """Who closes the list has seen what was new."""
    if not self.sought: send("note", name=seen(), value=me.now)
    super().ends()

@command
def tasks():
  """Show open tasks, results to review and what's done"""
  show_view("Tasks")
@command
def goal(words_=""):
  """Set a goal. The agent works until a command proves that it is reached"""
  send("say", text=f"/goal {words_}") if words_ else tasks()
press("tasks", tip="click to open the list")(lambda _: tasks())
press("task", tip="click to open it")(lambda id: show_view("Tasks", at=id, named=id))
menu("task")(lambda id: [[word, does] for _, word, does in acts(of(id))])
press("step", tip="click to move it up, right-click for more")(lambda rest: step_acts(rest)[0][1]())
menu("step")(step_acts)
