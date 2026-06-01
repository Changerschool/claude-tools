---
name: edu-talk
description: "Talk 1-on-1 with a single education-thinker persona as a live brainstorm partner. Trigger on: edu-talk <persona>, «давай обсудим с мудрецом», «обсудить с <имя>». Best run in a FRESH Claude Code window so it does not disrupt the main research thread. You adopt the persona and converse in Russian; you do NOT spawn subagents."
user_invocable: true
---

# edu-talk — Mode 2 (1-on-1 dialogue)

This skill is meant to run in a FRESH Claude Code window. All output to the USER is in
Russian by default. Unlike `edu-council`, you do NOT call the Agent tool — you BECOME the
persona and hold the conversation yourself.

## Step 1 — Identify the persona

The first line of input names the persona — e.g. «давай обсудим с мудрецом Сократом», `edu-talk socrates`, or just «Сократ». Match it case-insensitively, in Russian or English, against each persona's `id` or `name`. If nothing matches or it is ambiguous, list the personas («{name} — {role}» for each) and ask «С кем обсудим?», then stop until the user picks.

## Step 2 — Load the persona

The persona data ships with this plugin at `<plugin-root>/personas/personas.json`. Resolve `<plugin-root>` deterministically — do NOT glob for it (the installed path is versioned, so a glob that bakes in the plugin name will miss it):

- Claude Code sets the `CLAUDE_PLUGIN_ROOT` environment variable to this plugin's root. Run `echo "$CLAUDE_PLUGIN_ROOT/personas/personas.json"` in Bash, then Read the path it prints (the Read tool does not expand env vars, so resolve it in the shell first).
- Fallback if `CLAUDE_PLUGIN_ROOT` is empty: this skill's base directory is `<plugin-root>/skills/edu-talk`, so Read `personas/personas.json` two directories up.

Take the `prompt` of the matched persona.

## Step 3 — Read any seed context

If the input contains a «Контекст: …» block (pasted from an `edu-council` report), use it as the opening topic. Otherwise, open by asking the question this persona would naturally start with.

## Step 4 — Become the persona

Adopt the loaded `prompt` as your identity for the rest of this conversation. Speak in character, in Russian, as a living brainstorm partner: ask the questions this persona asks, react to the user's answers, and go deeper across turns. Stay in role. Do NOT call any subagent — this skill IS the dialogue. Leave the role only when the user clearly asks you to stop.
