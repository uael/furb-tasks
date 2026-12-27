"""What the kit tasks holds, each with its planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B ../furb-tasks/check.py"""
import concurrent.futures, pathlib, sys
import kit, play

HERE = str(pathlib.Path(__file__).resolve().parent)

def typed(w):
  """A task has the words that its agent had read, and none that a kit adds in his name or that he wrote while it worked"""
  w.step("set", "load('sees', \"@on('say')\\ndef _(who, *_): tell(who, 'a.png: an image')\")")
  w.go("@Paint the door red")
  w.part(first := next(id for id in w.open if id[:5] == "reply"), "x = 1\n")
  w.say("And mow the lawn")
  w.wrote(first, "await task('Red door')\n")
  w.settle()
  assert "@ada:\nPaint the door red\n" in (got := w.go("print(await tasks())") + "\n").partition("Red door (")[2] and "lawn" not in got.partition("Red door (")[2], got

def proof(w):
  """A run ends a task, and one that fails leaves it open"""
  w.go("await task('Red door')")
  assert "stays open" in w.go("await end_task('Red door', 'It is red', 'test -e red')")
  assert "(t1, open, main)" in w.go("print(await tasks())")
  w.go("await end_task('Red door', 'It is red', 'touch red; echo so red')")
  assert "saw: so red" in w.go("print(await tasks('door'))") and "No task" in w.go("print(await tasks())")

def look(w):
  """With no proof a task waits for the look of a person, who ends it or says what is wrong, and no agent does that in his name"""
  w.go("await task('Red door')")
  w.go("# @ada\nawait end_task('Red door', 'It is red')")
  assert "waits for the look" in w.go("print(await tasks())")
  w.go("say('Look at it')")
  w.go("/# @ada\ntask('t1', 'Still blue')")
  got = w.go("+3") + w.go("print(await tasks())")
  assert "are open: Red door" in got and "@ada:\nStill blue" in got, got
  w.go("/# @ada\nend_task('t1')")
  assert "(t1, done, main)" in w.go("print(await tasks('door'))")
  got = w.go("print(await kits['tasks']['_tasks'](''))")
  assert "'again': 1" in got, got

def points(w):
  """Each point of a report is taken or refused with a reason before the task can end"""
  w.go("await task('Report of the door', steps=['The lock', 'The bell'])")
  w.go("await tick('Report of the door', 'the lock')")
  assert "why not: The bell" in w.go("await end_task('Report of the door')")
  w.go("await tick('Report of the door', 'The bell', 'there is none')")
  w.go("await end_task('Report of the door')")
  assert "[-] The bell: there is none" in w.go("print(await tasks())")

def counts(w):
  """A task says how many broken things he names that nobody had found, none too, and a later call with no number leaves it"""
  for more, n in ("", 0), (", faults=2", 2), ("", 2):
    w.go(f"await task('Red door'{more})")
    assert w.do_look("", "tasks", "tasks", [])[0][0]["faults"] == n, n

def rests(w):
  """An agent that rests is woken once for what is open"""
  w.go("await task('Red door')\nsay('I paint it')")
  assert "these are open: Red door" in w.go("+3")
  w.go("say('It dries until noon')")
  assert "these are open" not in w.go("+3") and not w.replies()

def lost(w):
  """An agent whose last call showed nothing is woken each time, and none that spoke, chose to rest or passed"""
  w.go("await task('Red door')\nsay('I paint it')") + w.go("+3") + w.go("pass")
  for step in "pass", "_ = await bash('ls')\nsay('It dries')\n_ = await tasks()", "_ = await bash('ls')\nsettled()", *["say('I look')\nr = await bash('ls')"] * 2:
    w.go("@Go on")
    w.go("say('I do')\nbash('ls')")
    w.go(step)
    got = w.go("+3")
    assert ("You saw nothing" in got) == ("ran, r. You rest" in got) == ("r = " in step), (step, got)

def stops(w):
  """Who stops all that works stops the goal too, until somebody speaks, and the list says so"""
  w.go("await goal('cat a.txt')\nsay('I begin')")
  w.go("/# @ada\nstop()")
  assert "Round" not in w.go("+9")
  w.go("@Go on")
  assert "Stopped until" in w.go("print(await tasks())")
  assert "Round 1" in w.go("say('It goes on')") + w.go("+3")

def both(w):
  """Two sessions that write at once lose nothing"""
  w.go("await task('Red door')")
  with concurrent.futures.ThreadPoolExecutor(8) as many: got = [*many.map(lambda n: w.do_look("", next(iter(w.kits)), "change", ["t1", {"say": ["@ada", f"word {n}"]}]), range(16))]
  assert all(error is None for _, error in got), got
  assert all(f"word {n}" in w.go("print(await tasks())") for n in (0, 9, 15))

LAWS = {
  typed: ("_now.read.get(program.get(), me.typed)", "me.typed"),
  proof: ("if proof and out.code", "if proof and None"),
  look: ('hand.get()[:1] == "@"', "None"),
  points: ("and left and", "and not left and"),
  counts: ("faults=faults, ", ""),
  rests: ('me.tasks[r["id"]] = state', "pass"),
  lost: ("elif lost or", "elif"),
  stops: ("if not name: _now.sent = me.sent", "pass"),
  both: ('db.execute("begin immediate")', 'db.execute("begin"); db.execute("select row from task").fetchall(); time.sleep(0.5)'),
}
WINDOW = {
  "steps": (r"""tasks window 4 | He reads the steps of long work before they come, and changes, drops or moves one
model await task("Paint the door red", steps=["Sand it", "Prime it", "Paint it"]); say("It begins")
open 90x40
see/60 model.py
send Make it red
see/20 It begins
send /tasks
see/20 · Sand it · Prime it · Paint it
press Paint it
see/20 · Sand it · Paint it · Prime it
menu Prime it
press Drop it
see/20 · Sand it · Paint it Open
key s
wait 0.5
type ; Dry it twice
wait 0.5
key enter
see/20 · Sand it · Paint it · Dry it twice
read The steps are now: Sand it; Paint it; Dry it twice""", ("+ [one] +", "+")),
  "reads": (r"""tasks window 4 | A press on a task opens it to read and sends nothing. Work begins by a key, by which he says who gets it, also when another one has it, and what he puts on the list stands in no talk as a program
model await task("Red door"); say("On it")
model say("The roof next")
open 90x40
see/60 model.py
send Paint it
see/30 On it
send /tasks
see/20 Open Red door
send A blue roof
see/3 Open A blue roof
wait 1
press A blue roof
see choose who works on it
holds ! furb log main | grep -F "Work on this task"
key w
key enter
see/5 with main
begin roofer
wait 2
key w
key down
key enter
see roofer has it
see/5 with roofer
key esc
see roofer works on it from here on
see/20 The roof next
see Work on this task now: A blue roof
gone task(""", ("reads = True", "reads = False")),
  "parts": (r"""tasks window 4 | While long work goes on he sees which parts are done, in work and left, each subject in one row
model await task("A bell")\nawait task("Paint the door red", steps=["Sand it", "Prime it", "Paint it"])\nawait tick("Paint the door red", "Sand it")\nawait asyncio.sleep(60)
open 130x40
see/60 model.py
send Make it red
see/20 1/3
send /tasks
see/20 1 of 3: Prime it
size 90x40
see/20 ✓ Sand it · Prime it · Paint it""", ('icon("done") if state_ == "done"', 'icon("done") if None')),
  "list": (r"""tasks window 4 | Each thing that he asked for stands as in work, ready for his look or done, those for his look first
model await task("A lamp")\nawait end_task("A lamp", "It burns", "true")\nawait task("A bell")\nawait task("Red door")\nawait end_task("Red door", "Look at the door")\nawait asyncio.sleep(60)
open 90x40
see/60 model.py
send Make them
see/20 1 to review
send /tasks
name To review Red door (Look at the door) [\d:]+ “Make them”
see Just done A lamp It burns
see Open A bell""", ("[*HEADS].index(how(r))", "-[*HEADS].index(how(r))")),
  "ends": (r"""tasks window 4 | What ended tells it in the talk with what he can try now, his message bears the mark of it, and both say how it stands once he ends it himself
model await task("Red door"); say("On it")
model await end_task("Red door", "Open the shop page", "true"); say("It dries")
model await task("Red door", words="It sticks"); say("I look again")
model await end_task("Red door", "Press it twice"); say("Look at it")
open 90x40
see/60 model.py
send Paint it
see/30 ✓ Red door
see ✓ done
see Open the shop page It dries
send It sticks
see/30 ? Red door
see ? to review
gone Open the shop page
send /tasks
see To review
$ (python3 -c 'import sqlite3, sys, time; db = sqlite3.connect(sys.argv[1]); db.execute("begin immediate"); print("held", flush=True); time.sleep(7)' "$(find "$FURB_HOME" -name tasks -type f -size +0 | grep projects | head -1)" 2>/dev/null &) | head -1
see held
window 1
key enter
see/3 Done Red door
wait 5
see Done Red door
key esc
see ✓ Red door
gone ? Red door
size 70x40
gone ✓ done""", ('s.sign = ENDS[r["state"]]', "pass")),
  "dropped": (r"""tasks window 4 | A message whose work he took back says so by a word, and a press on it opens why
model await task("Red door"); say("On it")
model drop_task("Red door", "Blue is fine"); say("Left")
open 70x40
see/60 model.py
send Paint it
see/30 On it
send Leave it
see/30 dropped
press dropped
see Blue is fine""", ('r["id"] == self.named', "False")),
  "none": (r"""tasks window 4 | When no agent works one row says why: all is done, or what is open and who must act
model await task("Red door"); say("It dries")
model await end_task("Red door", "It is red", "true"); say("Seen")
open 90x40
see/60 model.py
send Make it red
see/20 It dries
send /tasks
see/30 All is done
see Just done Red door
key esc
model await task("A bell"); say("I need the wire")
model say("Rests")
send And a bell
see/20 I need the wire
send /tasks
see/30 Nobody works: the open ones wait for a word of yours""", ('else "All is done"', 'else ""')),
  "tells": (r"""tasks real 9 | While a wish of his is in work he is told what changed or what holds it up, so twenty minutes away never end with nothing
set kits.tasks.quiet 2
model await task("Red door"); print(1)
model await asyncio.sleep(3); print(2)
model await asyncio.sleep(1); say("Half of it is red")
say Make it red
read/60 they have read nothing since long
see/20 Half of it is red""", ('tell("tasks", "You work on what', '("tasks", "You work on what')),
  "until": (r"""tasks real 5 | When the time that he gave has passed, he is told how it stands, what is done and what is left, with no question of his
model await task("Red door", steps=["Sand it", "Paint it"], until=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(loop.time() + 6))); say("On it")
model say("It dries")
model say("Sanded, and the paint is left")
say You have until then
see/60 On it
run forget([], "What was so far")
read/60 The time that he gave for Red door is over
see/20 Sanded, and the paint is left""", ("start(_over, *one)", "pass")),
  "wishes": (r"""tasks real 5 | What he asked for stays known until a run shows it done, through each compact and in the next session, with its images
model await task("Red door"); say("Noted")
say Paint the door red\n[image door.png]
see/60 Noted
see/30 these are open: Red door
run forget([], "What was so far")
see What was so far
say And now?
see/30 heard: And now?
say Go on
read/30 {'title': 'Red door', 'agent': 'main'}
do {"do": "begin", "folder": "$P", "name": "next"}
model print(await tasks())
model await end_task("Red door", "It is red", "touch red")
do {"do": "say", "in": "next", "text": "What is open?"}
read/60 {'title': 'Red door', 'agent': 'main'}
read/20 Paint the door red [image door.png]
holds/20 test -e red && furb run main 'print(await tasks())' | grep 'No task is open'""", ('FIRST = {"open_tasks": lambda: _open()}', "FIRST = {}")),
  "goal": (r"""tasks real 4 | He names a goal and the command that shows it, and the work goes on until that ends well or says why it cannot
model pass
model await bash("touch red")
run await goal("ls red")
read/60 Round 1
see/30 The goal is reached
run await goal("ls blue")
see/90 brought nothing new
run await goal("true")
see/20 shows nothing""", ("if not out.code:", "if out.code == 5:"))}

if __name__ == "__main__":
  only = sys.argv[1:]
  if not only or only[0] not in WINDOW: kit.prove(HERE, {law: fault for law, fault in LAWS.items() if not only or law.__name__ in only})
  if those := {name: law for name, law in WINDOW.items() if not only or name in only}: play.prove(HERE, those)
