"""tasks: what people want and one reply cannot end stands on a list that they see, through each compact and in each session here, until a run shows it done. open_tasks holds yours and the last 12 of others: go on with those in your name, and each other one waits for a word of people. print(await tasks()) gives the words of all."""
import datetime
COMMANDS = {"tasks": "What waits for your look, what is in work and what is done", "goal": "Work until a command ends well. It runs each time the agent comes to rest"}
FIRST = {"open_tasks": lambda: _open()}
vars(me).update({"tasks": {}, "until": {}, "quiet": 0, "typed": []} | vars(me))  # tasks: those of this agent, each with the state for which it was woken. until: when the time of each is over. quiet: since when people read nothing. typed: their last messages, since a kit adds to history in their name
_now = types.SimpleNamespace(waits=False, sent=None, read={}, lost=("", -1))  # sent: the reply after which it rested already. lost: whose call ended last, at which length of the past. read: for each reply that a message met at work, what people had typed before it

async def task(title: str, words="", steps=None, until="", faults=""):
  """List what a person wants, by a title of 2 to 7 plain words, before you work on it. His last message goes with it, or the one that holds words. steps are the parts of long work, or all points of a report of his: he reads and changes them before they come. Called again it adds words, and steps take the place of those that have not come. until="2026-12-26 07:40" is the time that he gave: then you are asked to tell him how it stands. faults=2 says how many broken things he names that none of you had found."""
  title = " ".join(title.split()).rstrip(".")
  if not 0 < len(title) <= 60: raise Refused("A title has 2 to 7 plain words, and 60 letters at most")
  said = next(([name, text] for name, text in _now.read.get(program.get(), me.typed)[::-1] if words in text), [_who(), words] if words else None)
  r = await _change(title, make=True, state="open", agent=me.name, steps=steps, faults=faults, until=until and datetime.datetime.fromisoformat(until).timestamp(), **{"say" if words else "first": said})
  if until: me.until[r["id"]] = r["until"]; start(_over, r["id"], r["until"])
  me.tasks.setdefault(r["id"]); _now.sent = None; start(_rests)

def tick(title: str, step: str, no=""):
  """A step is done, or it will not be and no says why."""
  return _quiet(_change(title, tick=[step, no]))

async def end_task(title: str, result="", proof=""):
  """End a task by proof, a command that shows it on the real thing. result says in one sentence what he can try now. With no proof it stands there for his look, and you go on."""
  out = proof and await bash(proof, ok=None)
  if proof and out.code: raise Refused(f"{title} stays open, since its proof ended with {out.code}:\n{shorten(out, 4000)}")
  await _change(title, state="done" if proof or _who()[0] == "@" else "look", by=_who(), result=result, proof=proof, saw=_last(out))

def drop_task(title: str, why: str):
  """Take back what a person wants no more, with his words as why."""
  return _quiet(_change(title, state="dropped", by=_who(), why=why))

async def goal(command: str):
  """Work until a command ends well, such as goal("cargo test"): it runs each time you rest, and wakes you with what it wrote."""
  out = await bash(command, ok=None)
  if out.code in (0, 126, 127): raise Refused(f"`{command}` cannot run, so nothing would reach it:\n{out}" if out.code else f"`{command}` ends well already, so it shows nothing. Name one that fails until the work is done")
  r = await _change(_short(command), make=True, state="open", agent=me.name, goal=_round(command, me.cwd, 0, out))
  me.tasks[r["id"]] = None
  if _who()[0] == "@": tell("tasks", f"{_who()} gave you the goal {r['id']}. {_GOAL.format(command)}\n{out!r}", "reply")

async def tasks(about=""):
  """The open tasks with all that people said, or each one that holds these words, also when it is over."""
  return "\n\n".join(map(_told, await _tasks(about or None))) or "No task is open"

async def _open():
  rows = [r for r in await _tasks() if r["state"] == "open"]
  me.tasks = {r["id"]: me.tasks.get(r["id"]) for r in rows if _mine(r)}
  far = lambda steps: {"steps": f"{sum(bool(one[1]) for one in steps)} of {len(steps)}"} if steps else {}
  return {r["id"]: {"title": r["title"], "agent": r["agent"]} | far(r["steps"]) for r in [r for r in rows if not _mine(r)][-12:] + [r for r in rows if _mine(r)]}

_GOAL = "Work until `{}` ends well, and end your reply to have it run again. Change neither it nor what it tests. What only a person can decide you ask him. Now it says:"

def _who():
  """The person whose command this is, or this agent, whatever its reply begins with."""
  return hand.get() if hand.get()[:1] == "@" else me.name
def _short(text): return text if len(text) <= 60 else text[:60].rpartition(" ")[0] + " .."
def _last(text): return ([row.strip()[:200] for row in str(text).splitlines() if row.strip()] or [""])[-1]
def _mine(r): return r["agent"] == me.name and r["state"] == "open"
def _round(command, cwd, rounds, out, why=""): return {"command": command, "cwd": cwd, "rounds": rounds, "at": loop.time(), "last": _last(out), "why": why}
def _change(name, **do): return call("look", __name__, "change", [name, do])
def _tasks(words=None): return call("look", __name__, "tasks", [words])
async def _quiet(change): await change

def _told(r):
  """A task as an agent reads it. A line that names an image stands alone, so he sees the image."""
  rows = [f"{r['title']} ({r['id']}, {'waits for the look of a person' if r['state'] == 'look' else r['state']}{', ' * bool(r['agent'])}{r['agent']})", *(f"{who}:\n{text}" for who, text in r["words"])]
  rows += [f"[{'x' if how == 'done' else '-' if how else ' '}] {text}{f': {how}' * (how not in ('', 'done'))}" for text, how, at in r["steps"]]
  return "\n".join(rows + [f"{key}: {r[key]}" for key in ("result", "proof", "saw", "why") if r.get(key)] + ([f"goal: {r['goal']}"] if "goal" in r else []))

@on("say")
def _types(who, text, *_):
  if who[0] == "@": _now.read, me.typed = {id: _now.read.get(id, me.typed) for id in running}, [*me.typed[-40:], [who, text]]

async def _over(id, at):
  """When the time that he gave is over he hears how it stands, with no question of his."""
  await asyncio.sleep(max(0, at - loop.time()))
  if me.until.get(id) != at: return
  del me.until[id]
  for r in await _tasks():
    if r["id"] == id and _mine(r): tell("tasks", f"The time that he gave for {r['title']} is over: say() how it stands, what is done, what is left and when he has it", "reply")

@on("begin")
def _again(*_):
  for one in me.until.items(): start(_over, *one)
_again()

@on("done")
async def _rests(*_):
  """An agent that rests goes on with its goal, and is woken once for each state of its other tasks, or when its last call showed nothing."""
  if _now.waits or not me.tasks: return
  _now.waits = True
  while running: await asyncio.wait([*running.values()])
  _now.waits, sent = False, me.sent
  await asyncio.sleep(1)  # what ended here wakes it first
  if me.sent != sent or _now.sent == sent or asks or "" in held or any(a.program and not a.done() for a in calls.values()): return
  _now.sent, me.quiet, new, (lost, at) = sent, 0, [], _now.lost
  if sent > at or "settled()" in source(lost): lost = ""
  rows = [r for r in await _tasks() if _mine(r)]
  me.tasks = {r["id"]: me.tasks.get(r["id"]) for r in rows}
  for r in rows:
    state = [len(r["words"]), len(r["steps"]), sum(bool(one[1]) for one in r["steps"])]
    if "goal" in r: await _goes(r, sent)
    elif lost or me.tasks[r["id"]] != state:
      me.tasks[r["id"]] = state
      new.append(r["title"])
  saw = f"You saw nothing of what {lost} ran{''.join(f', {one}' for one in re.findall(r'(?m)^(\w+) = ', source(lost)))}. " if lost else ""
  if new: tell("tasks", f"{saw}You rest, and these are open: {'; '.join(new)}. Go on with them, end_task() what is done, or say() what keeps you from it. When you just said that, `pass`.", "reply")

async def _goes(r, sent):
  """One round of a goal. Once four replies brought nothing new, furb itself asks a person."""
  one, id = r["goal"], r["id"]
  if id in held or one.get("off"): return
  out = await call("bash", one["command"], "", 600, one["cwd"], None, made=Out)
  if me.sent != sent: return
  if not out.code:
    me.tasks.pop(id)
    await _change(id, state="done", by=me.name, result=f"`{one['command']}` ends well", proof=one["command"], saw=_last(out))
    return tell("tasks", f"The goal is reached: `{one['command']}` ends well")
  await _change(id, goal=_round(one["command"], one["cwd"], one["rounds"] + 1, out))
  tell("tasks", f"Round {one['rounds'] + 1}. {_GOAL.format(one['command'])}\n{out!r}", "reply")

@on("call")
async def _hears(kind, name="", *_):
  if kind == "say":
    _now.lost = "", -1
    if name[:1] in ("", "@"): me.quiet = loop.time()
  if kind == "resume": _now.sent = None; await _rests()
  if kind == "stop":
    if not name: _now.sent = me.sent
    for r in await _tasks() if name in ("", *me.tasks) and me.tasks else []:
      if _mine(r) and "goal" in r and name in ("", r["id"]): await _change(r["id"], goal=r["goal"] | {"why": "Somebody stopped it" if name else "Stopped until somebody speaks", "off": bool(name)})

@on("done")
def _silent(id, *_):
  if id[:5] != "reply":
    if (a := calls.get(id)) and a.program[:5] == "reply" and id[:4] != "look": _now.lost = a.program, len(transcript)
    return
  if not me.tasks: return
  if not me.quiet: me.quiet = loop.time()
  elif loop.time() - me.quiet > settings["quiet"]:
    me.quiet = loop.time()
    tell("tasks", "You work on what people asked for, and they have read nothing since long: say() in one or two sentences what changed or what holds it up")
