# The kit tasks: what people want, on a short list that they can read

Nobody should have to ask twice. The kit keeps each thing that a person asked for, with his words, until a proof or his word ends it.

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| What a row says | A title of 2 to 7 plain words that the agent writes. The words of the person stand below it once he opens it | 86. His words as the row (0): of 35 rows of dictation 27 could not be read |
| Which messages become a task | Those that outlive a reply, by the judgment of the agent, with no sorting | 84. Each message is sorted (10): it cost text and replies, and people turned the list off |
| Where the list stands | `$FURB_PROJECT/tasks`, a row of JSON for each task in SQLite, which `look.py` alone opens. Two who write at once lose nothing | 84. In each project (60): who asks one question in the repository of somebody else finds a new folder there |
| What may stand there | Words that a person said, found in what the agent read. A person is a name with `@` | 90. What the agent makes of them (35) |
| What ends one | A command with exit 0, kept with its last line, or the word of a person. With no command the result waits for his press, and nobody is asked by a card | 90. The word of the agent (10): this made him repeat |
| What a press on a task does | It opens it to read. Work begins by `w`, which names who gets it. What he adds or changes goes to `look.py`, and a message to who works on it | 86. A program in his name (30): it stands in the talk as code |
| What takes it back | His words, kept as the `why` of `drop_task()`. A step, such as a point of a report, also goes by the reason of the agent | 90. Any reason of an agent (10): it drops what it does not want to do |
| An agent that rests with a task that it took | Woken once for each state of these tasks. What a person put there waits for a word | 80. Never (60): what it took is forgotten |
| `goal(command)` | An open task with a command: it runs after each reply that ends in rest and wakes the agent until exit 0, over a restart too. One that holds already or cannot run is refused. A stop lets it rest until somebody speaks | 90. A small model that judges the talk (45): it believes who says that it is met |
| Which command of a goal runs | That of the list, and only in the session whose agent has it. The list stands with furb and in no project, so no stranger writes one | 88. The command from a list in the project, with a yes for each (45) |
| A goal that does not move | After four replies that brought nothing new, numbers aside, furb itself asks a person | 84. A bound on rounds (50): it stops a good night |
| How far long work is | `steps` of `task()` and `tick()` of who works on it, kept with the task. The first step that is not done stands lit in the side while its agent works. No agent is told of it anew | 85. The mean (60): one night moves it by days |
| What waits for his look | What ended with no proof, and what is new since he last closed `/tasks` | 84. Seen after two seconds on the screen (50) |
| Where the window shows the list | At the top of the side, by the part `work`. Only a window with no side has it in the foot | 80. Below the agents (70): with sixteen of them it stands off the screen. Between the talk and the input (0): he refused it |
| How he hears that one ended | One row in the talk with what he can try now, the `result` of `end_task()`, in place of the older one, and a mark at each message that asked for it. Both say how it stands now. It asks no model, and what he ended himself makes no row | 88. A message of the agent (45): it comes twice or never |
| When the time that he gave is over | `until` of `task()`, a date and an hour on his clock, which stands with the task. Then who works on it is woken once and says how it stands. It holds over a compact and each new text of the kit | 84. A line in `schedule()` that says to do so (62): a task that ended in time still wakes its agent, and the list does not show the time. |
| Who changes the steps | He too, in `/tasks` by a click or `s`, for those that have not come. Who works on it reads the new order at once, as a word of his | 86. A message in his words (50) |
| Who has a task | The agent who put it there, took it by `task()` with its title, or got it by `w` | 90. Back with each answer (45): what the first agent only passed on all ended there again, 11 asks of it at once. |
| Who works and says nothing | After 20 minutes of work of which people read nothing, `settings["quiet"]`, the next turn of who has an open task asks him once, for all his tasks together. It brings no reply of its own | 88. A row made from the steps and the commits with no model (50): it says what moved and not what it means. |
| Work from outside, such as an issue that a kit takes in | The kit `issues` puts it there by `change` of `look.py`, with its number in the title | 88. As words of a person here (0): nobody said these words here. |
| A report that he hands over | One task whose `steps` are all its points: each is done or refused with a reason before the task can end | 88. A task for each (55): nobody sees which one was left out |

- The exit code is read from the `Out`, never from a refusal: `bash()` raises nothing for a search that finds nothing, and `test -f a.txt` once proved a file that was not there.
- A task that is over is told with each text that was added to it: without them a new session left out half of what he had asked.
