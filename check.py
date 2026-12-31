"""What the kit tasks holds, each with its planted fault."""
import concurrent.futures, pathlib, re
import kit, play

HERE = str(pathlib.Path(__file__).resolve().parent)
BLUE = "/# @ada\ntask('t1', 'Still blue')"
RED, ALL = "await task('Red door', 'It is red')", "print(await tasks('t1'))"

def outside(w, name, *words): return w.do_look("", next(iter(w.kits)), name, [*words])[0]

def sets(w, **given): w.load("tasks", pathlib.Path(w.kits["tasks"], "agent.py").read_text(), **given)
def compacts(w, first=""):
  w.go(first + "forget()")
  if w.heap.furb.me.anew: w.go("later = 1")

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
  """First comes what can begin, by its own weight or that of what waits for it. Nothing waits in a circle, and a title that nobody knows begins nothing. Words give the task in which they stand as they are, and a line for each of many"""
  w.go("await task('Lamp', 'Red, so it is', weight='90')\nawait task('Door', 'It is red', weight=10)\nawait task('Roof', 'It is blue', weight=95, needs=['door'])\nawait task('Lamp', weight='heavy')")
  assert re.search(r"Door \(t2.*\nLamp \(t1.*\nRoof \(t3.*waits for Door\)", got := w.go("print(await tasks())")), got
  assert "cannot wait" in w.go("await task('Door', needs=['Roof'])")
  assert "Near it: Door" in w.go("await task('Dor')")
  assert "\nIt is red" in (got := w.go("print(await tasks('is red'))")) and "Lamp" not in got and "so it is" not in w.go("print(await tasks('it'))"), got

def begins(w):
  """An agent begins with the task in hand whole, or one of 100, the titles of its next ones and a count of those of others, and only a title alone takes one of them"""
  w.go("+1")
  w.go("await task('Roof', 'It is blue')\nawait task('Roof')\nawait task('Door', 'It is red', weight=100)")
  for title in "Lamp", "Bell": outside(w, "change", title, {"make": True, "who": "roofer", "in": "2", "state": "open", "want": "It hangs"})
  compacts(w, "await task('Lamp', words=None, needs=[])\n")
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
  assert "(t1, done, main)" in w.go(ALL) and outside(w, "tasks", "door")[0]["again"] == 1

def rests(w):
  """An agent that rests gets what is next for it, each task once, also when its session got another name meanwhile"""
  w.go(RED + "\nawait task('Bell', 'It rings')\nsay('I paint it')")
  w.step("set", "me.name = 'door'")
  assert "is open: Red door (t1, open, door)\nIt is red" in (got := w.go("+3")), got
  w.go("say('It dries until noon')")
  assert "is open: Bell" in w.go("+3") and w.heap.furb.me.about == "Bell"
  w.go("say('It rings')")
  assert "is open" not in w.go("+3") and not w.replies()
  w.go("await task('Red door')")
  assert w.heap.furb.me.about == "Red door"

def held(w):
  """While a person holds the work the list wakes nobody, and once he lets go its agent goes on with what is next. He can turn off the question before a compact too"""
  sets(w, hold=True, true=False)
  assert w.heap.furb.kits["tasks"]["BEFORE"]() == ""
  assert "is open" not in w.go(RED + "\nsay('I paint it')") + w.go("+3")
  sets(w, hold=False)
  assert "is open: Red door" in w.go("+3")

def lost(w):
  """An agent whose last call showed nothing is woken each time, and none that chose to rest or passed. One that spoke is woken once, after ten minutes"""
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
  """What a person wants by /goal is no command. The one that shows it ends the task of that wish once no step is left, and is over when he opens it again"""
  assert "Work until that is so" in (got := w.go("@/goal It's red")), got
  w.go("await task('Red door', 'It is red', steps=['The bell'])\nawait goal('test -e red', 'Red door')\nawait task('Red door', weight=1)\nsay('I begin')")
  w.go("await bash('touch red')\nsay('It is painted')")
  assert "Round 2" in (got := w.go("+3")), got
  w.go("await tick('Red door', 'The bell')\nsay('It rings')")
  assert "The goal is reached" in (got := w.go("+3")) and "t2" not in w.go("print(await tasks('t'))"), got
  w.go("say('It is red')")
  w.go(BLUE)
  assert "is open: Red door" in (got := w.go("+3")) and "reached" not in got, got

def tells(w):
  """Its agent hears when people read nothing from it since long, and when the time that he gave is over, also over a compaction"""
  w.go("+1")
  w.go("await task('Red door', 'It is red', until=time.strftime('%F %T', time.localtime(loop.time() + 4000)))\nprint(1)")
  for last, times in ("await task('Red door', weight=1)", 1), ("say('It dries')", 0):
    w.go(f"await asyncio.sleep(1300)\n{last}\nprint(2)")
    got = w.go("+1300") + w.go("print(3)") + w.go("print(4)")
    assert got.count("since long") == times, got
  compacts(w)
  assert "he gave for Red door is over" in w.go("+2000")

def both(w):
  """Two sessions that write at once lose nothing"""
  w.go(RED)
  with concurrent.futures.ThreadPoolExecutor(8) as many: assert all([*many.map(lambda n: outside(w, "change", "t1", {"say": ["@ada", f"word {n}"]}), range(16))])
  assert all(f"word {n}\n" in w.go(ALL) + "\n" for n in (0, 1, 9, 15))

def names(w):
  """A task goes to any agent of the project, wherever he works, and to none of another"""
  w.furb = lambda line: [{"id": "2", "name": one, "project": one, "does": "works"} for one in ("project", "other") if "folder" not in line]
  assert "'other': project" in w.go("await task('Red door', 'It is red', to='project')\nawait task('Lamp', 'It hangs', to='other')")

LAWS = {
  names: [('"sessions"', '"sessions", "folder": 1'), ('s["project"] in own', "own")],
  typed: ("int(m[1]) <", "0 <"),
  order: [("-heavy(r) if", "0 if"), ("if old and {", "if None and {"), ("make=bool(want)", "make=True"), ("int(do[", "(do["), (" or holds(said) or", " or"), (" and len(rows) < 3 else", " else")],
  begins: [("== task.__defaults__", "!= 0"), ('(r.get("weight", 0) > 99, ', "("), (' and r["now"] else', " else")],
  ended: [("if len(fits) != 1", "if None"), ("if proof and out.code", "if proof and None"), ("and left and", "and not left and")],
  look: ('hand.get()[:1] == "@"', "None"),
  rests: [('me.tasks[r["id"]], me.about,', "_, me.about,"), ('me.about, _now', "_, _now"), ('if r["agent"] == me.name', "if 1")],
  held: [('me.tasks or settings["hold"]', "me.tasks"), (' * settings["true"]', "")],
  lost: [("if lost or me", "if me"), ("not new and _now", "None and _now"), ('r["title"], ("", -1)', 'r["title"], _now.lost')],
  stops: [("    me.tasks = {}\n", ""), ("if out.code: raise", "if out.code == 5: raise")],
  goals: [('text[:6] == "/goal "', "None"), ("except Refused as x: return", "except OSError as x: return"), ('* (was != "open")', "* 1")],
  tells: [('> settings["quiet"]', "> 9999"), ("me.quiet = 0; tell", "tell"), ("for one in me.until.items(): start(_over, *one)", "pass")],
  both: (' immediate")', '"); db.execute("select row from task").fetchall(); time.sleep(0.5)'),
}

def shows(says, steps, *fault, way="window 4"):
  """A story. OPEN stands for how most of them begin."""
  return f"tasks {way} | {says}\n" + steps.replace("OPEN", "open 90x40\nsee/60 model.py"), fault

STORIES = {
  "before": ("""tasks real 9 | Before a compact the list gets what he asked for and what is done, so nothing of it goes with the past
open
send Hello
see heard: Hello
send /compact
read make the list of tasks true""", ("def BEFORE", "def _before")),
  "list": shows("He sees in one place what waits for his look, how far the work is, what comes next, what that waits for, and what is done", r"""model await task("A lamp", "It hangs")\nawait end_task("A lamp", "It burns", "true")\nawait task("A bell", "It rings", weight=50)\nawait task("Fine door", "It shines", steps=["Sand it", "`Prime` it", "Paint it"])\nawait tick("Fine door", "Sand it")\nawait task("A roof", "It is blue", weight=90, needs=["Fine door"])\nawait task("Red door", "It is red")\nawait end_task("Red door", "Look at the door")\nawait asyncio.sleep(60)
open 130x40
see/60 model.py
send Make them
see/20 1 to review
see 1/3
send /tasks
size 90x40
name To review Red door (Look at the door) [\d:]+ Just done
see Just done A lamp It burns
see Open Fine door 1 of 3: Prime it main A bell It rings main A roof waits for Fine door main
see by main It is red""", "[*HEADS].index(how(r))", "-[*HEADS].index(how(r))"),
  "given": shows("Who gets a task while he does nothing reads it whole at once, else when what it waited for has ended", r"""begin roofer
model await task("Red door", "It is red")\nawait task("Blue roof", "It is blue", to="roofer", needs=["Red door"])\nawait task("Wall", "It is white", to="roofer")\nawait end_task("Red door", proof="true")
say Do both
holds/60 furb log roofer | grep -v 'You rest' | grep -oE '(Blue roof .t2|Wall .t3)' | sort -u | wc -l | grep 2""", '["frees"])', '["frees"][:0])', way="real 5"),
  "beside": shows("With one task open the sidebar shows its steps, and with no sidebar they stand over the input. Of long work he sees the step in hand, and how many are done before it and come after it", r"""model await task("Red door", "It is red", steps=[f"Coat `{n}`" for n in range(1, 11)])\nfor n in 1, 2, 3, 4, 7: await tick("Red door", f"Coat `{n}`")\nsay("It begins")
open 130x40
see/60 model.py
send Make it red
see/20 5/10
see ✓ Coat 4
see · Coat 5
size 70x40
gone Sessions
see Red door 5/10 ✓ 4 done · Coat 5 · Coat 6 ✓ Coat 7 · Coat 8 … 2 more
send /goal it's "red", at last
read/60 Work until that is so""", "if lo: rows[0]", "if None: rows[0]"),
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
  "reads": shows("A press on a task opens it and sends nothing. By a key he says who works on it, also when another one has it, and what he puts on the list stands in no talk as a program. A task whose session ended says so", r"""model say("The roof next")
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
key down
key enter
see/5 assigned to roofer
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
see enter reopen""", 's.sign = ENDS[r["state"]]', "pass"),
  "wishes": shows("What he asked for stays known until a run shows it done, also in the next session, with its images", r"""model await task("Red door", '''It is red, as on\n[image door.png]'''); say("Noted")
model say("Later")
say Paint the door red
see/60 Later
do {"do": "begin", "folder": "$P", "name": "next"}
model print(await tasks("door"))
model await end_task("Red door", "It is red", "touch red")
do {"do": "say", "in": "next", "text": "What is open?"}
read/60 It is red, as on [image door.png]
holds/20 test -e red && furb run main 'print(await tasks())' | grep 'No task is open'""", "    if name.casefold() in", '    if r.get("in") == SESSION and name.casefold() in', way="real 5")}

if __name__ == "__main__":
  kit.prove(HERE, LAWS)
  play.prove(HERE, STORIES)
