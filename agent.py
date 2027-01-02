"""tasks: what people want and one reply cannot end stands on one list that they see, through each compact and for each session here, until a run shows it done. Leave those of others."""
import datetime
async def NOW():
  if await my_tasks(): yield "# My tasks\n(open_tasks := await my_tasks())"
vars(me).update({"tasks": {"": None}, "until": {}, "quiet": 0, "scope": {}} | vars(me))  # scope: the files that it may write, for the kit crew. tasks: its own, each with the change for which it was woken, none once somebody stopped all
_now = types.SimpleNamespace(sent=None, lost=("", -1))  # sent: after which reply it rested. lost: whose call ended last since, at which length of the past, -1 once it spoke

async def task(title: str, want="", to="", weight="", needs=None, steps=None, words="", until="", files=None, can=None):
  """List what a person wants, by a title of 2 to 7 plain words, before you work on it. want says in short, clear instructions what he then has, with his measure, his case and his reason: never how, and no copy of his message but the line of an image. The list keeps which message it was: his last one, or the one that holds words, and None adds none. With its title alone you begin a task, and read it whole. to="core" gives it to that agent, who reads it there: tell him nothing more. needs are the titles that come before it, and a weight orders the rest: 100 goes before what he has in hand. steps are the parts of long work, or all points of a report of his: given again they replace those that are left. until="2026-12-26 07:40" is the time that he gave: then you are asked to tell him how it stands. files are what it changes, from the top of the project: who has begun it may write there, also in the part of another owner. can names others who could do it beside the owners of its files: one who is free, or only waits for a run, takes it over."""
  title = " ".join(title.split()).rstrip(".")
  if not 0 < len(title) <= 60: raise Refused("A title has 2 to 7 plain words, and 60 letters at most")
  begins = (want, to, weight, needs, steps, words, until, files, can) == task.__defaults__
  needs, steps, files, can = ([x] if x and isinstance(x, str) else x for x in (needs, steps, files, can))
  said = re.findall(r"\b(?:[0-9a-f]{8}|wish|old-\w+):\d+", words or "")
  if not said and words is not None and (want or words):
    said = _read(words)
    if words and not said: raise Refused(f"You read no message of a person that holds {words!r}. Give other words of it, or None when nobody asked")
  has = {"agent": me.name, "begun": loop.time()} if begins else {}
  if files and not to and want and "crew" in kits and (those := _owners(files)) and me.name not in those: to = max(those, key=those.count)
  if to or can:
    own = await bash("echo $FURB_PROJECT")
    all_ = {s["name"]: s for s in await call("furb", {"do": "sessions"}) if s["project"] in own}
    if wrong := [one for one in [to or me.name, *(can or ())] if one not in all_]: raise Refused(f"No agent here is called {wrong[0]!r}: {', '.join(all_)}")
    if to: has = {"agent": to, "in": all_[to]["id"], "of": False}
  r = await _change(title, make=bool(want), who=me.name, state="open", want=want, weight=weight, needs=needs, steps=steps, files=files and [*map(normpath, files)], can=can, until=until and datetime.datetime.fromisoformat(until).timestamp(), **{"from": said}, **has)
  if until: me.until[r["id"]] = r["until"]; start(_over, r["id"], r["until"])
  if r["mine"]: me.tasks.setdefault(r["id"]); _now.sent = None; start(_rests)
  if begins: me.about = r["title"]; tell("tasks", _told(r), program.get())  # a question of a stuck agent names it
  if not r["waits"] and (r.get("weight", 0) > 99 or to and all_[to]["does"] != "works"): _gives(r)

async def tick(title: str, step: str, no=""):
  """A step is done, or it will not be and no says why."""
  await _quiet(title, tick=[step, no])

async def end_task(title: str, result="", proof=""):
  """End a task by proof, a command that shows it on the real thing. result says in one sentence what he can try now. With no proof it stands there for his look, and you go on."""
  out = proof and await bash(proof, ok=None)
  if proof and out.code: raise Refused(f"{title} stays open: its proof ended with {out.code}:\n{shorten(out, 4000)}")
  await _quiet(title, state="done" if proof or _who()[0] == "@" else "look", by=_who(), result=result, proof=proof, saw=_last(out))

async def drop_task(title: str, why: str):
  """Take back what a person wants no more, with his words as why."""
  await _quiet(title, state="dropped", by=_who(), why=why)

async def goal(command: str, title: str):
  """Work until a command ends well, such as goal("cargo test", "The tests pass") for the task of that title: it runs each time you rest, and wakes you with what it wrote."""
  out = await bash(command, ok=None)
  if out.code in (0, 126, 127): raise Refused(f"`{command}` cannot run:\n{out}" if out.code else f"`{command}` ends well already. Name one that fails until the work is done")
  await _round({"id": title, "proof": command, "cwd": me.cwd}, repr(out))

async def tasks(about=""):
  """The open tasks in their order, a line for each, or whole the few that hold these words, also when they are over."""
  rows = await _tasks(about or None)
  return ("\n\n".join(map(_told, rows)) if about and len(rows) < 3 else "\n".join(map(_line, rows))) or "No task is open"

def BEFORE(): return ("Doubt what you changed since the last cut. A fault that people meet in normal use or that loses words, files or money, and a part of a wish that you left out, are each a task() with weight=99, words=None and what one does, sees and should see. A rarer case gets no task and is not sought. Then make the list true: task() each wish of a person that no task names, tick() and end_task() what is done, drop_task() what he wants no more. Your answer leaves out what stands there.") * settings["true"]

def _own(rows): return [r for r in rows if r["mine"] and r["state"] == "open"]
async def my_tasks():
  """Your open ones, else some of others."""
  rows = [r for r in await _tasks() if r["state"] == "open"]
  shown = [r for r in rows if r["mine"]] or rows[:12]
  return {r["id"]: (_told if r["mine"] and r["now"] else _line)(r) for r in shown} | {"more": f"{n} of others, by print(await tasks())" for n in [len(rows) - len(shown)] if n}

if "sets_up" not in __builtins__: FIRST = {"open_tasks": my_tasks}  # furb 0.5

def _who(): return hand.get() if hand.get()[:1] == "@" else me.name
def _last(text): return str(text).strip().rpartition("\n")[2][:200]
def _read(words):
  """The row of the last message of a person with these words that this program had read."""
  for who, line in reversed(transcript):
    if who[:1] == "@" and words in line and (m := re.search(r"said(\d+) := ", line)) and int(m[1]) < int(re.search(r"\d+$", program.get())[0]): return [m[1]]
async def _change(name, **do): return _has(await call("look", __name__, "change", [name, {key: value for key, value in do.items() if value is not None}]))
def _has(r):
  me.scope.pop(r["id"], None)
  if r["mine"] and r["state"] == "open" and r.get("begun"): me.scope[r["id"]] = r.get("files") or []
  return r
def _owners(files): return [who for one in files for who in kits["crew"]["_of"](join(me.top, one))] if "crew" in kits else []
def _tasks(words=None): return call("look", __name__, "tasks", [words])
async def _quiet(name, **do): _gives(*(await _change(name, **do))["frees"])
def _gives(*rows):
  """Who can begin one of these reads it whole, unless a person holds the work."""
  for r in rows:
    if not r["mine"] and not settings["hold"]: say(_told(r), r["in"], r["title"])

def _line(r):
  marks = r["id"], "waits for the look of a person" if r["state"] == "look" else r["state"], r["agent"], r.get("weight") and f"weight {r['weight']}", r["waits"] and f"waits for {', '.join(r['waits'])}"
  return f"{r['title']} ({', '.join(filter(None, marks))})"
def _told(r):
  rows = [_line(r), *filter(None, [r["want"]])]
  rows += [f"[{'x' if how == 'done' else '-' if how else ' '}] {text}{f': {how}' * (how not in ('', 'done'))}" for text, how, at in r["steps"]]
  return "\n".join(rows + [f"{key}: {r[key]}" for key in ("result", "proof", "saw", "why") if r.get(key)] + [f"{key}: {', '.join(r[key])}" for key in ("files", "can") if r.get(key)] + [f"from: {' '.join(r.get('from') or ['an agent, no person asked for it'])}"] * bool(r["want"]))

@on("say")
def _given(who, text, *_):
  """Who speaks takes back a stop, and what he wants by /goal is no command."""
  me.tasks = me.tasks or {"": None}
  if who[:1] == "@" and text[:6] == "/goal ": tell("tasks", "Work until that is so: list it by task() with each measure in it, then `await goal(command, title)` with one command that fails until all of them hold")

async def _over(id, at):
  await asyncio.sleep(max(0, at - loop.time()))
  if me.until.get(id) != at: return
  del me.until[id]
  [r] = await _tasks(id)
  how = f"The time that he gave for {r['title']} is over: say() what is done, what is left and when he has it"
  if r["state"] == "open": tell("tasks", how, "reply") if r["mine"] else say(how, r["in"])

@on("begin")
def _again(*_):
  for one in me.until.items(): start(_over, *one)
  if settings["hold"]: me.tasks = {"": None}
  start(_rests)

@on("done")
async def _rests(*_):
  """The laws rests, lost and meanwhile say what wakes an agent."""
  if not me.tasks or settings["hold"]: return
  while (own := [one for id, one in running.items() if id[:3] != "run"]) and not _runs(): await asyncio.wait(own)
  sent = me.sent
  await asyncio.sleep(1)  # what ended here wakes it first
  if over := _runs(): await asyncio.sleep(60)
  if _now.sent == sent or not _idles(sent) or over != _runs() or running and "reply" in str(over or running): return
  _now.sent, me.quiet, (lost, at) = sent, me.quiet * bool(over), _now.lost
  if over or sent > at or "settled()" in source(lost): lost = ""
  every = await _tasks()
  rows = [r if r["agent"] == me.name else await _change(r["id"], agent=me.name) for r in _own(every)]
  me.tasks = {"": None} | {r["id"]: me.tasks.get(r["id"]) for r in rows}
  me.scope = {id: files for id, files in me.scope.items() if id in me.tasks}
  if over and sum(r.get("begun", 0) > max(0, loop.time() - 3600) for r in rows) > 2: every = rows = []
  for r in rows * (not over): "proof" in r and await _goes(r, sent)
  free = [r for r in rows if "proof" not in r and r.get("weight", 0) > -1 and not r["waits"] and not (over and r.get("begun"))]
  new = [r for r in free if lost or me.tasks[r["id"]] != r["changed"]]
  took = not lost and await _takes(every, new[0].get("weight", 0) if new else -1)
  if not (took or new):
    await asyncio.sleep(600)  # "Now the tests" ends a reply too, and others list what this one can do
    if me.sent != sent: return
    if over or _runs() or not _idles(sent) or not (new := free * bool(_now.lost[0])): _now.sent = None; return start(_rests)
  began = not took and new[0].get("begun")
  try: r = took or await _change(new[0]["id"], begun=loop.time())  # so nobody else takes it
  except Refused: _now.sent = None; return start(_rests)
  me.tasks[r["id"]], me.about, _now.lost = r["changed"], r["title"], ("", -1)
  how = f"{' and '.join(over)} may take long, and this can begin" if over else f"{f'You saw nothing of what {lost} ran. ' * bool(lost)}You rest, and this is open"
  also = "; ".join(r["beside"])
  tell("tasks", f"{how}{f', which you take over from {of}' if (of := r.get('of')) else ''}: {r['title'] if began and not of else _told(r)}\n{f'Take along what changes the same place: {also}. ' * bool(also and (of or over))}Go on with it, end_task() when it is done, or say() what keeps you from it. When you just said that, `pass`.", "reply")
def _idles(sent): return me.sent == sent and me.tasks and not (asks or "" in held)
def _runs(): return [a.id for a in calls.values() if a.program[:3] not in ("", "run") and not a.done()]
def _can(r): return not r["mine"] and me.name in [*(r.get("can") or ()), *_owners(r.get("files") or ())]
async def _takes(every, least):
  if any(r.get("of") and not r["waits"] for r in _own(every)): return
  his = {r["id"]: r for r in every if _can(r) and r["state"] == "open" and not r["waits"] and r.get("weight", 0) > least}
  if took := his and await call("look", __name__, "take", [[[r["id"], r["changed"]] for r in his.values()], [s["id"] for s in await call("furb", {"do": "sessions"})], me.name]):
    if "begun" not in (r := his[took["id"]]) and "in" in r: say(f"{me.name} begins {r['title']}. Tell him where it stands if you changed something for it, else `pass`.", r["in"], r["title"])
    return _has(took)

async def _goes(r, sent):
  out = await call("bash", r["proof"], "", 600, r["cwd"], None, made=Out)
  if me.sent != sent or r["id"] not in me.tasks: return
  try:
    if out.code: raise Refused(repr(out))
    await _quiet(r["id"], state="done", by=me.name, result=f"`{r['proof']}` ends well", saw=_last(out))
  except Refused as x: return await _round(r, str(x))
  me.tasks.pop(r["id"], None)
  tell("tasks", f"The goal is reached: `{r['proof']}` ends well")
async def _round(r, said):
  r = await _change(r["id"], state="open", agent=me.name, proof=r["proof"], cwd=r["cwd"], rounds=r.get("rounds", 0) + 1, saw=_last(said))
  me.tasks.setdefault(r["id"])
  tell("tasks", f"Round {r['rounds']}. Work until `{r['proof']}` ends well, and end your reply to have it run again. Change neither it nor what it tests. Now it says:\n{said}", "reply")

@on("call")
async def _hears(kind, name="", *_):
  if kind == "say":
    _now.lost = _now.lost[0], -1
    if name[:1] in ("", "@"): me.quiet = loop.time()
  if kind == "resume": _now.sent = None; await _rests()
  if kind == "stop" and not name and me.tasks:
    me.tasks = {}
    for r in _own(await _tasks()):
      if "proof" in r: await _change(r["id"], why="Stopped until somebody speaks")

@on("done")
def _silent(id, *_):
  if id[:5] != "reply":
    if (a := calls.get(id)) and a.program[:5] == "reply" and id[:4] != "look": _now.lost = a.program, len(transcript)
    return
  me.quiet = me.quiet or loop.time()
  if any(me.tasks) and loop.time() - me.quiet > settings["quiet"]: me.quiet = 0; tell("tasks", "People have read nothing since long: say() in a sentence or two what changed or what holds it up, and tick() or end_task() what is done")

_again()
