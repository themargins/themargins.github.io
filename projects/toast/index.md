---
title: TOAST
description: A small scheduler that spends the AI usage I'd otherwise lose on my own to-do list, just before the weekly limit resets.
status: ongoing
started: December 2026
updated: December 25, 2026
---

My Claude plan comes with a weekly limit. Whatever I haven't used when the week resets is gone. It doesn't roll over. It's toast.

**TOAST** stands for *Token Optimizer And Scheduler for Tasks*. I keep a list of small coding jobs, and when the reset is close and there's enough left over, it works through the next few.

- **What:** two small Python scripts. One reads how much of my plan is used and when it resets. The other keeps the list and runs it.
- **Why:** I've already paid for the capacity, and there is always a test to write or a docstring missing somewhere.
- **How:** it runs my own signed-in Claude Code, on my own repositories, one task at a time.

## How it works

1. I add a task whenever I think of one: a folder, and a sentence about what to do.
2. Near the end of the week I run it. It reads my usage and tells me whether it would run or wait, and why.
3. If it would run, it shows me the next tasks, up to five, and asks once.
4. Each task gets its own temporary copy of the repository, and its result lands on its own branch. I review it, then keep it or throw it away.

```
python3 toastq.py add ~/path/to/repo "Write tests for the parser"
python3 toastq.py        # would anything run right now?
python3 toastq.py run    # show the next tasks, ask once, then go
```

### A reserve that shrinks

The hard part isn't spending what's left. It's not spending what I was about to need.

So TOAST always keeps some back, and how much depends on the clock. Twelve hours before the reset, the earliest it will start, it leaves 20% of the week untouched. At six hours, 10%. At three, 5%. It never goes below 3%. The closer the reset, the less likely I am to miss what it uses.

There's a shorter five-hour limit too, and that reserve doesn't shrink, so I can still sit down and use Claude myself. Usage is read again before every task, not just at the start.

## Letting it work without watching

Handing a list to something and walking away takes some trust, so most of the code is about what it can't do.

- **It can't touch my working folder.** It works in a copy, made from my last commit.
- **It can only read and edit files.** No shell, no web.
- **It never pushes or merges.** That part stays mine.
- **Every task has a cap,** on both time and usage.
- **My yes covers only what was on the screen.** If I add a task halfway through, it waits for the next run.
- **If it can't read my usage, the answer is no.** A missing number is never treated as zero.

## Where it is now

Early. It began under the name Quotient, and one of its first jobs was on itself: writing the docstrings missing from its own code.

Single tasks have run for real. Runs of several in a row have only been tested against a simulated Claude so far.

## Stack and links

Python 3 and git, with no other libraries, plus [Claude Code](https://code.claude.com/docs). TOAST is a personal project and isn't affiliated with Anthropic.

## Updates

**Dec 25, 2026.** Started this page.
