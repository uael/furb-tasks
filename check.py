"""What the kit tasks holds, each with its planted fault."""
import concurrent.futures, pathlib, re
import kit, play

HERE = str(pathlib.Path(__file__).resolve().parent)
BLUE = "/# @ada\ntask('t1', 'Still blue')"
RED, ALL = "await task('Red door', 'It is red')", "print(await tasks('t1'))"

def outside(w, name, *words): return w.do_look("", "tasks", name, words)[0]

def roofs(w, title, **more): outside(w, "change", title, {"make": True, "who": "roofer", "in": "2", "state": "open", "want": "It hangs", **more})

def sets(w, **given): w.load("tasks", pathlib.Path(w.kits["tasks"], "agent.py").read_text(), **given)

def typed(w):
  """A task names the message that its agent had read, and none that he wrote while it worked"""
  w.go("@Paint the door red")
  w.part(first := next(id for id in w.open if id[:5] == "reply"), "x = 1\n")
  w.say("And mow the lawn")
  w.wrote(first, RED + "\n")
  w.settle()
  row = next(re.search(r"said(\d+)", line)[1] for who, line in w.heap.furb.transcript if "Paint the door" in line)
  assert f"from: 1:{row}\n" in (got := w.go(ALL) + "\n"), got

def order(w):
  """First comes what can begin, by its own weight or that of what waits for it. Nothing waits in a circle, a title that nobody knows begins nothing, and words find a task"""
  roofs(w, "Attic")
  w.go("await task('Lamp', 'Red, so it is', weight='90')\nawait task('Door', 'It is red', weight=10)\nawait task('Roof', 'It is blue', weight=95, needs=['door'])\nawait task('Hut', 'It is dry')\nawait task('Lamp', weight='heavy')")
  assert re.search(r"Door .*\nLamp .*\nHut .*\nAttic .*\nRoof .*waits for Door\)", got := w.go("print(await tasks())")), got
  assert "cannot wait" in w.go("await task('Door', needs='Roof')")
  assert "Near it: Door" in w.go("await task('Dor')")
  assert "\nIt is red" in (got := w.go("print(await tasks('is red'))")) and "Lamp" not in got and "so it is" not in w.go("print(await tasks('it'))"), got

def ends(w, *titles): w.go("\n".join(f"await end_task({one!r}, 'It is', 'true')" for one in titles) + "\nsay('Done')")

def begins(w):
  """An agent begins with the task in hand whole, or one of 100, its next titles and a count of those of others, and only a title alone takes one of them"""
  w.go("+1")
  w.go("await task('Roof', 'It is blue')\nawait task('Roof')\nawait task('Door', 'It is red', weight=100)")
  for title in "Lamp", "Bell": roofs(w, title)
  w.go("await task('Lamp', words=None, needs=[])\nforget()")
  got = w.past()
  assert all(one in got for one in ("Door (t2, open, main, weight 100)\nIt is red", "Roof (t1", "2 of others")) and "It is blue" not in got, got

def ended(w):
  """A run ends a task once each point of it is taken or refused with a reason, and one that fails leaves it open. It says when no person asked for it"""
  w.go("await task('Red door', 'It is red', steps=['The lock', 'The bell'], words=None)\nawait tick('Red door', 'the l')")
  assert "steps 2 begin" in w.go("await tick('Red door', 'the')")
  assert "tick(): The bell" in w.go("await end_task('Red door')")
  w.go("tick('Red door', 'The bell', 'there is none')")
  assert "stays open" in w.go("await end_task('Red door', proof='test -e red')")
  w.go("await end_task('Red door', 'It is red', 'touch red; echo so red')")
  got = w.go(ALL) + w.go("print(await tasks())")
  assert all(one in got for one in ("[-] The bell: there is none", "saw: so red", "from: an agent", "No task")), got

def look(w):
  """With no proof a task waits for the look of a person, who ends it or says what is wrong, and no agent does that in his name"""
  w.go(RED)
  w.go("# @ada\nawait end_task('Red door', 'It is red')")
  assert "waits for the look" in w.go(ALL)
  w.go("say('Look at it')")
  w.go(BLUE)
  got = w.go("+3") + w.go(ALL)
  assert "is open: Red door" in got and "\nStill blue" in got, got
  w.go("/# @ada\nend_task('t1')")
  assert "(t1, done, main)" in w.go(ALL)

def rests(w):
  """An agent that rests begins what is next for it, each task once, also under a new name, and no rare case"""
  w.go(RED + "\nawait task('Bell', 'It rings')\nawait task('Rare', 'Odd', weight=-1)\nsay('I paint it')")
  w.step("set", "me.name = 'door'")
  assert "is open: Red door (t1, open, door)\nIt is red" in (got := w.go("+3")) and outside(w, "tasks", "door")[0]["begun"], got
  w.go("say('It dries until noon')")
  assert "is open: Bell" in w.go("+3") and w.heap.furb.me.about == "Bell"
  w.go("say('It rings')")
  assert "is open" not in w.go("+3") and not w.replies()

def held(w):
  """While a person holds the work the list wakes nobody, and then its agent goes on. He can turn off the question before a compact too"""
  sets(w, hold=True, true=False)
  assert w.heap.furb.kits["tasks"]["BEFORE"]() == ""
  assert "is open" not in w.go(RED + "\nsay('I paint it')") + w.go("+3")
  sets(w, hold=False)
  assert "is open: Red door" in w.go("+3")

def lost(w):
  """An agent whose last call showed nothing is woken each time, none that passed, and one that spoke once, after ten minutes"""
  w.go(RED + "\nsay('I paint it')") + w.go("+3") + w.go("pass")
  for step in "pass", "_ = await bash('ls')\nsay('It dries')\n_ = await tasks()", "_ = await bash('ls')\nsettled()", *["say('I look')\nr = await bash('ls')"] * 2:
    w.go("@Go on")
    w.go("say('I do')\nbash('ls')")
    w.go(step)
    got = w.go("+3")
    assert ("You saw nothing" in got) == ("ran. You rest" in got) == ("r = " in step), (step, got)
  w.go("_ = await bash('ls')\nsay('Now the door')")
  assert "is open" not in w.go("+500") and "is open: Red door" in w.go("+120")
  assert "is open" not in w.go("say('It dries')") + w.go("+700")

def stops(w):
  """Who stops all that works stops the goal too, until somebody speaks, and the list says so"""
  w.go(RED + "\nawait goal('cat a.txt', 'Red door')\nsay('I begin')")
  w.go("/# @ada\nstop()")
  assert "Round" not in w.go("+9")
  w.go("@Go on")
  assert "Stopped until" in w.go(ALL)
  assert "Round 2" in w.go("say('It goes on')") + w.go("+3")

def goals(w):
  """What a person wants by /goal is no command. The one that shows it ends its task once no step is left"""
  assert "Work until that is so" in (got := w.go("@/goal It's red")), got
  w.go("await task('Red door', 'It is red', steps=['The bell'])\nawait goal('test -e red', 'Red door')\nawait task('Red door', weight=1)\nsay('I begin')")
  w.go("await bash('touch red')\nsay('It is painted')")
  assert "Round 2" in (got := w.go("+3")), got
  w.go("await tick('Red door', 'The bell')\nsay('It rings')")
  w.most = 1; w.step("run", "await bash('sleep 9')", "@ada")
  assert "The goal is reached" in (got := w.go("+3")) and "t2" not in w.go("print(await tasks('t'))"), got
  w.go("say('It is red')")
  w.go(BLUE)
  assert "is open: Red door" in (got := w.go("+3")) and "reached" not in got, got

def tells(w):
  """Its agent hears when people read nothing from it since long, and when the time that he gave is over, also behind a cut"""
  w.go("+1")
  w.go("await task('Red door', 'It is red', until=time.strftime('%F %T', time.localtime(loop.time() + 4000)))\nprint(1)")
  for last, times in ("await task('Red door', weight=1)", 1), ("say('It dries')", 0):
    w.go(f"await asyncio.sleep(1300)\n{last}\nprint(2)")
    got = w.go("+1300") + w.go("print(3)") + w.go("print(4)")
    assert got.count("since long") == times, got
  w.go("forget()")
  assert "he gave for Red door is over" in w.go("+2000")

def takes(w):
  """An agent with nothing heavier of his own takes over what he can do and nobody has in hand, or a session that ended, one at a time"""
  w.furb = lambda line: [{"id": "2"}]
  w.heap.furb.kits["crew"], w.heap.furb.me.top = {"_of": lambda path: ["main"]}, "/room"
  for title, weight, more in ("Lamp", 50, {"can": ["main"], "files": ["hall"]}), ("Bell", 20, {"can": ["ada"], "files": ["hall"]}), ("Roof", 95, {}), ("Hut", 5, {"can": ["main"], "of": "main", "begun": 5}):
    roofs(w, title, weight=weight, **more)
  w.go("await task('Red door', 'It is red', weight=60)\nsay('I paint it')")
  assert "is open: Red door" in (got := w.go("+3")), got
  w.go("say('It is red')")
  assert "take over from roofer: Lamp (t1, open, main, weight 50)\nIt hangs" in (got := w.go("+3")) and "same place: Bell" in got, got
  assert "main begins Lamp" in str(w.said)
  w.go("say('It hangs')")
  assert "Bell" not in w.go("+3")
  ends(w, "Lamp")
  assert "take over from roofer: Bell" in (got := w.go("+3")), got
  assert "roofer works on Hut" in w.go("await task('Hut')")
  assert "roofer works on Roof" in w.go("await call('look', 'tasks', 'change', ['Roof', {'begun': 1}])")
  ends(w, "Bell", "Red door"); w.go("+9")
  outside(w, 'change', 'Bell', {'state': 'open', 'agent': 'roofer', 'in': '2', 'begun': 0, 'weight': 99})
  assert "take over" not in w.go("+1300") and not outside(w, 'tasks', 'Bell')[0]['now']
  gives_ = lambda **do: outside(w, 'change', 'Bell', {'agent': 'roofer', 'in': '2'} | do)
  gives_(begun=5)
  assert gives_(begun=0)["begun"]
  assert not (got := gives_(**{'in': '3'}, steps=['Cast', 'Hang']))['begun'] and not got['now']
  w.go("await tick('Bell', 'Cast')")
  assert "roofer works on Bell" in w.go("await task('Bell')") and not outside(w, 'tasks', 'Bell')[0]['begun']
  ends(w, 'Hut')
  assert not {'begun', 'of'} & {*outside(w, 'change', 'Hut', {'state': 'open'})}
  gives_(begun=5, state='done', by='@ada')
  assert not gives_(state='open', begun=0)['begun']

def meanwhile(w):
  """An agent that only waits for a run begins the next one after a minute, and three in an hour at most"""
  w.most = 1
  w.go("+9")
  w.go("\n".join(f"await task('Wall {n}', 'It is white', weight={n + 1})" for n in range(5)) + "\nawait task('Wall 4')")
  w.say("Go on")
  w.settle()
  w.part(first := w.last(), "await bash('true')\nx = await bash('sleep 9')\n")
  w.settle()
  assert "can begin" not in w.go("+90")
  w.wrote(first, "x\n")
  w.settle()
  assert "can begin" not in w.go("+40")
  assert "may take long, and this can begin: Wall 3" in (got := w.go("+40")), got
  for n in 3, 2, 1: w.go(f"await task('Wall {n}')"); got = w.go("say('That one too')") + w.go("+90")
  assert "can begin" not in got, got

def scope(w):
  """Works that share a file go together, and who has begun one may write in them"""
  w.furb = lambda line: [{"id": "2"}]
  for title, weight, file in ("Bell", 50, "door"), ("Lock", 9, "door/lock.txt"):
    roofs(w, title, weight=weight, can=["main"], files=[file])
  w.go("await task('Red door', 'It is red', words=None)\nsay('I paint it')")
  assert "take over from roofer: Bell" in (got := w.go("+3")) and "files: door\n" in got and "same place: Lock." in got, got
  assert w.heap.furb.me.scope == {"t1": ["door"]}
  ends(w, "Bell")
  assert not w.heap.furb.me.scope

def both(w):
  """Two sessions that write at once lose nothing"""
  w.go(RED)
  with concurrent.futures.ThreadPoolExecutor(8) as many: assert all([*many.map(lambda n: outside(w, "change", "t1", {"say": ["@ada", f"word {n}"]}), range(16))])
  assert all(f"word {n}\n" in w.go(ALL) + "\n" for n in (0, 1, 9, 15))

def given(w):
  """Who has a task reads it whole once what it waited for has ended"""
  w.go(RED)
  roofs(w, "Lamp", needs=["Red door"])
  ends(w, "Red door")
  assert "It hangs" in str(w.said)

def wishes(w):
  """What he asked for stays known until a run shows it done, also in the next session, with its images"""
  roofs(w, "Red door", want="It is red, as on\n[image door.png]")
  assert "as on\n[image door.png]" in w.go("print(await tasks('door'))")
  w.go("await end_task('Red door', 'It is red', 'touch red')")
  assert "No task is open" in w.go("print(await tasks())")

def alone(w):
  """Of agents that choose at one moment each gets a task of its own, and none one in the files of another, also after the clock went back"""
  for title in "Lamp", "Bell": roofs(w, title, files=["hall"], begun=9e9, **{"in": "9"})
  roofs(w, "Idle", files=["yard"])
  outside(w, "change", "Loft", {"make": True, "state": "open"})
  def takes_(who, late=0):
    w.env["FURB_SESSION"] = who
    return outside(w, "take", sorted([r["id"], r["changed"] - late] for r in outside(w, "tasks")), ["2", "7", "8"], who)
  assert not takes_("7", late=1)
  assert (got := [takes_(who)["title"] for who in "7887"]) == ["Lamp", "Idle", "Loft", "Bell"], got

def names(w):
  """A task goes to any agent of the project, wherever he works, and to none of another"""
  w.furb = lambda line: [{"id": "2", "name": one, "project": one, "does": "rests"} for one in ("project", "other") if "folder" not in line]
  assert "'other': project" in w.go("await task('Red door', 'It is red', to='project')\nawait task('Lamp', 'It hangs', to='other')") and "It is red" in str(w.said)

LAWS = {
  takes: [("*_owners(r.get(", '*(r.get("can") or _owners)(r.get('), ('say(f"{me.name} begins', 'str(f"{me.name} begins'), ('r.get("weight", 0) > least', "1"), ('if any(r.get("of")', 'if None and any(r.get("of")'), (' or old["state"] == "open" and "begun" in old', ""), ('if r.get("in") == SESSION: r["begun"]', 'r["begun"]'), ('r["begun"] = 0  #', 'del r["begun"]  #'), ('if do.get("begun") == 0', "if 0"), ('(r.get("begun") or not {', "(1 or {"), ('"agent" not in do or ', ""), (', "begun", "of"]', "]")],
  scope: [("_share(one, r)]", "1]"), ('  me.scope.pop(r["id"], None)\n', "")],
  meanwhile: [('or running and "reply" in str(over or running): return', ": return"), ("asyncio.sleep(60)", "asyncio.sleep(0)"), ("for r in rows) > 2", "for r in rows) > 9"), ("if over := _runs()", "if over := []"), ("]) and not _runs()", "])")],
  alone: [('abs(r["changed"] - read) < 0.001', "1"), ("and not any(_share(one, r)", "and not any(None"), ("- {SESSION}", ""), ('r.get("in") not in live)', "0)"), ('"begun" not in r or', "0 or")],
  names: [('"sessions"', '"sessions", "folder": 1'), ('s["project"] in own', "own")],
  typed: ("int(m[1]) <", "0 <"),
  order: [("-heavy(r) if", "0 if"), (' not r.get("from"),', ""), ("if old and {", "if None and {"), ("make=bool(want)", "make=True"), ("int(do[", "(do["), (" or holds(said) or", " or"), (" and len(rows) < 3 else", " else")],
  begins: [("== task.__defaults__", "!= 0"), ('(r.get("weight", 0) > 99, ', "("), (' and r["now"] else', " else")],
  ended: [("if len(fits) != 1", "if None"), ("if proof and out.code", "if proof and None"), ("and left and", "and not left and")],
  look: ('hand.get()[:1] == "@"', "None"),
  wishes: ("    if name.casefold() in", '    if r.get("in") == SESSION and name.casefold() in'),
  given: ('["frees"])', '["frees"][:0])'),
  rests: [(' and r.get("weight", 0) > -1', ""), (', begun=loop.time())  #', ')  #'), ('if r["agent"] == me.name', "if 1")],
  held: [('me.tasks or settings["hold"]', "me.tasks"), (' * settings["true"]', "")],
  lost: [("if lost or me", "if me"), ("free * bool(_now.lost[0])", "[]"), ('r["title"], ("", -1)', 'r["title"], _now.lost')],
  stops: [("    me.tasks = {}\n", ""), ("if out.code: raise", "if out.code == 5: raise")],
  goals: [('text[:6] == "/goal "', "None"), ("except Refused as x: return", "except OSError as x: return"), ('* (was != "open")', "* 1"), ('[:3] not in ("", "run")', "")],
  tells: [('> settings["quiet"]', "> 9999"), ("me.quiet = 0; tell", "tell"), ("for one in me.until.items(): start(_over, *one)", "pass")],
  both: (' immediate")', '"); db.execute("select row from task").fetchall(); time.sleep(0.5)'),
}

def shows(says, steps, *fault, way="window 4"):
  """A story. OPEN stands for how most of them begin."""
  return f"tasks {way} | {says}\n" + steps.replace("OPEN", "open 90x40\nsee/60 model.py"), fault

STORIES = {
  "list": shows("He sees in one place what waits for his look, how far the work is, what comes next, what that waits for, and what is done", r"""model await task("A lamp", "It hangs")\nawait end_task("A lamp", "It burns", "true")\nawait task("A bell", "It rings", weight=50)\nawait task("Fine door", "It shines", steps=["Sand it", "`Prime` it", "Paint it"])\nawait tick("Fine door", "Sand it")\nawait task("A roof", "It is blue", weight=90, needs=["Fine door"])\nawait task("Red door", "It is red")\nawait end_task("Red door", "Look at the door")\nawait asyncio.sleep(60)
open 130x40
see/60 model.py
send Make them
see/20 1 to review
press 1 to review
see A bell
key esc
send /tasks
size 90x40
name To review Red door (Look at the door) [\d:]+ ▾ Just done
see Just done A lamp It burns
see Open Fine door 1 of 3: Prime it main A bell It rings main A roof waits for Fine door main
see by main It is red
size 130x40
key enter
key esc
gone/2 1 to review""", "[*HEADS].index(how(r))", "-[*HEADS].index(how(r))"),
  "beside": shows("The steps of the task in hand stand over the input, with a sidebar too: the one in hand, how many before and after", r"""model await task("Red door", "It is red", steps=[f"Coat `{n}`" for n in range(1, 11)])\nfor n in 1, 2, 3, 4, 7: await tick("Red door", f"Coat `{n}`")\nsay("It begins")
open 130x40
see/60 model.py
send Make it red
see/20 It begins
press ow  ▸
see 1 open task
see Red door 5/10
size 70x40
see Red door 5/10 … 4 earlier · Coat 5 · Coat 6 ✓ Coat 7 · Coat 8 … 2 more""", "if now: rows", "if None: rows"),
  "steps": shows("He reads the steps of long work before they come, and changes, drops or moves one", r"""model await task("Red door", "It is red", steps=["Sand it", "`Prime` it", "Paint it"]); say("It begins")
OPEN
send Make it red
see/20 It begins
send /tasks
see/20 · Sand it · Prime it · Paint it
press Paint it
see/20 · Sand it · Paint it · Prime it
menu · Prime it
press Remove
see/20 · Sand it · Paint it Open
key s
wait 0.5
type Dry it twice
key enter
see/20 · Sand it · Paint it · Dry it twice
key v
gone Type to find
see It is red
key esc
see Type to find
read The steps are now: Sand it; Paint it; Dry it twice""", "+ [*said] +", "+"),
  "reads": shows("A press on a task opens it and sends nothing. By a key he says who works on it, and what he puts on the list stands in no talk as a program. A task whose session ended says so", r"""model say("The roof next")
OPEN
send /tasks
see No tasks yet
send A blue roof
see/3 Open A blue roof
press A blue roof
see w assign
holds ! furb log main | grep -F "Work on this task"
key w
key enter
see/5 assigned to main
begin roofer
wait 2
key w
key enter
holds/20 furb log roofer | grep "Work on this task now"
do {"do": "end", "in": "roofer"}
window 1
see/20 assigned to roofer, whose session ended
key esc
see roofer works on it from here on
see/20 The roof next
gone task(""", "reads = True", "reads = False"),
  "ends": shows("What ended tells it in the talk with what he can try now, his message says by a word how it stands, and both change once he ends it himself. A press on that word opens why", r"""model await task("Red door", "It is red " * 999); say("On it")
model await end_task("Red door", "Open the shop page", "true"); say("It dries")
model await task("Red door", words="It sticks"); say("I look again")
model await end_task("Red door", "Press it twice"); say("Look at it")
OPEN
send Paint it
see/30 ✓ Red door
see Paint it done
see Open the shop page
send It sticks
see/30 ? Red door
see It sticks to review
gone Open the shop page
send /tasks
see To review
key enter
see/20 Done Red door
key esc
see ✓ Red door
size 70x40
see It sticks done
press done
see enter reopen""", 's.sign = ENDS[r["state"]]', "pass")}

if __name__ == "__main__":
  kit.prove(HERE, LAWS)
  play.prove(HERE, STORIES)
