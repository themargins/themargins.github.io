---
title: Bed Potato
description: An app that notices when you've been lying in bed on your phone, and gently suggests getting up. The potato rots so you don't have to.
status: ongoing
started: December 2026
updated: December 31, 2026
---

You know the kind of morning. You wake up, reach for your phone, and some time later you're still there, in the same position, holding the same phone. The internet calls it *bed rot*.

**Bed Potato** is an anti-bed-rot app. The idea is that your phone notices you're lying in bed with it, and says something.

- **What:** a phone app that can tell lying in bed from sitting up, and sends a gentle prompt when you've been down too long.
- **Why:** to help people get out of bed rot, starting with noticing they're in it.
- **How:** the phone already knows which way is down. How you hold it says a lot about how you're lying.

## The potato

The app will have a potato in it. It starts out pristine and happy. As you lie there it sprouts, then bruises, then rots.

It's a nudge, not a lock. Bed Potato won't block your apps or shut your phone. You can always ignore a potato. You just have to watch what happens to it.

## Can a phone tell you're in bed?

Everything depends on this question, so I'm starting here, before drawing a single potato.

A phone can sense the direction of gravity. Lie on your back with it above your face, and the screen points at the floor. Lie on your side, and the phone usually turns with you. Sit up, and it leans back in your hand. Put it on a table, and it lies flat.

That gives a simple first guess: **on your back, on your side, upright** or **flat.** It has obvious holes. Someone sitting up and watching a video in landscape looks a lot like someone lying on their side. And a slouch on the couch could look like almost anything.

So the first version isn't the app at all. It's a logger. I tell it what I'm really doing (in bed on my back, in bed on my side, slouched on the couch, sitting, standing, or phone down), then use my phone as usual while it records how the phone is held, about twice a second. Then I can compare its guesses with the truth, and see whether the idea holds up.

## Staying awake in the background

The app has to notice you while you're using *other* apps, and an iPhone doesn't like that. Leave an app and iOS soon puts it to sleep, motion readings included.

The logger gets around this by keeping a location session open, which lets it stay awake. It ignores the locations and never stores them. It also shows the longest gap between two readings, so if iOS does pause it, I'll know.

That's fine for an experiment on my own phone. Whether it's right for an app other people use is an open question, and one reason the finished thing might end up on Android.

## From logger to potato

The logger has since grown into something closer to the app. Here are four versions of it, side by side.

![Versions 3, 5, 9 and 12. The numbers are made up for the screenshots.](evolution.png)

- **Version 3** has a potato, an emoji for now. Stay in bed on your phone and it starts to sprout, and the app sends a nudge. The logger's buttons are still there underneath.
- **Version 5** counts the time. It shows how long you've been in bed on your phone today, your daily average, and a chart of the last seven days. By now there's also an "I'm not in bed" button, for when it guesses wrong.
- **Version 9** adds the other side: your steps, with a daily target, charted against the time in bed.
- **Version 12** puts the two next to each other and asks one question: were you more active than rotting? Each minute in bed counts as 50 steps, unless you change it, so the taller bar wins the day. A check mark means you reached your step target. If rotting is ahead today, a light block shows how many steps it would take to catch up.

## Privacy

An app that knows when you're in bed had better keep it to itself. Recordings stay on the phone, and nothing leaves it unless you share a file yourself.

## What's next

- Record enough real mornings to know whether the guess is any good.
- Tune it, especially for the couch.
- Decide between iPhone and Android.
- Draw the potato, in all its stages.

## Stack

Swift and SwiftUI, with Core Motion for the readings and Core Location to stay awake.

## Updates

**Dec 31, 2026.** Added the progression from version 3 to version 12.

**Dec 25, 2026.** Started this page.
