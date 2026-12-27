# The kit tasks: what people want, on a short list that they can read

The kit keeps each thing that a person asked for, with his words, until a proof or his word ends it.

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| What a row says | A title of 2 to 7 plain words that the agent writes. The words of the person stand below it once he opens it | 86. His words as the row (0): of 35 rows of dictation 27 could not be read |
| Where the list stands | `$FURB_PROJECT/tasks`, a row of JSON for each task in SQLite, which `look.py` alone opens. No stranger writes the command of a goal there, and it runs only in the session whose agent has it | 84. In each project (60): a question in the repository of somebody else leaves a new folder there |
| What ends one | A command with exit 0, kept with its last line, or the word of a person. With no command the result waits for his press, and nobody is asked by a card | 90. The word of the agent (10): this made him repeat |
| What takes it back | His words, kept as the `why` of `drop_task()`. A step, such as a point of a report, also goes by the reason of the agent | 90. Any reason of an agent (10): it drops what it does not want to do |
| An agent that rests with a task that it took | Woken once for each state of these tasks, and each time its last call showed nothing to it or to anybody. What a person put there waits for a word | 80. Never (60): what it took is forgotten. Also after each `pass` while his hour lies ahead (45): a notice that asks for nothing then costs two replies |
| `goal(command)` | An open task with a command: it runs after each reply that ends in rest and wakes the agent until exit 0, over a restart too. One that holds already or cannot run is refused. A stop lets it rest until somebody speaks | 90. A small model that judges the talk (45): it believes who says that it is met |
| What `steps` are | The parts of long work, or all points of a report: each is done or refused with a reason before the task can end. | 88. A task for each point (55): nobody sees which is left out |
| Where the window shows the list | At the top of the side, by the part `work`. Only a window with no side has it in the foot | 80. Below the agents (70): with sixteen of them it stands off the screen. Between the talk and the input (0): he refused it |
| How he hears that one ended | One row in the talk with what he can try now, the `result` of `end_task()`, in place of the older one, and a mark at each message that asked for it. | 88. A message of the agent (45): it comes twice or never |
| Who has a task | The agent who put it there, took it by `task()` with its title, or got it by `w` | 90. Back with each answer (45): what the first agent only passed on all ended there again |
| Who works and says nothing | After 20 minutes of work of which people read nothing, `settings["quiet"]`, the next turn of who has an open task asks him once, for all his tasks together. | 88. A row made from the steps and the commits with no model (50): it says what moved and not what it means. |

- The exit code is read from the `Out`, never from a refusal: `bash()` raises nothing for a search that finds nothing, and `test -f a.txt` once proved a file that was not there.
- A task that is over is told with each text that was added to it: without them a new session left out half of what he had asked.
