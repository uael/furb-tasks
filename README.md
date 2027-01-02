# Tasks

Keeps what you ask for on one list. A task is done when a command proves it, or when you say so.

<img src="window.webp" width="760" alt="/tasks with open tasks and one to review">

It's a kit for [furb](https://github.com/uael/furb). In a session, type:

```
/install tasks
```

## Ask for several things

The agent lists what takes more than one reply, with steps if the work is long.

To finish a task, the agent names a command that shows the result, such as your tests. furb runs it, and if it fails, the task stays open. When no command can show it, it waits under `To review` until you've looked.

When several agents work on a project, a task can name who else could do it. An agent that is free, or only waits for a long run, takes over the most important one that nobody has started.

Every session in the project sees the same list. `/tasks` opens it. To add a task yourself, type it and press enter.

## Set a goal

```
/goal the tests pass within a minute
```

The agent picks a command that fails until the goal is reached. Each time it stops, furb runs it again. After four replies with nothing new, furb asks you.

## What it costs

Open tasks keep the agent working, and each reply asks the model. Esc twice stops the work until you write again. `/config` can pause the list.

## Limits

- The agent picks the proof, and a weak one proves little.
- It can drop a task. The list says why.
