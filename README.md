# Antigravity Transcript to Markdown

A small Python command-line utility for turning a local Antigravity transcript into a readable Markdown handoff. It grew out of a workflow for moving selected conversations between research assistants.

## Try it

Run with Python 3.10 or later. The included transcript contains synthetic example messages.

```bash
python convert_transcript.py sample.jsonl -o conversation.md
```

The resulting file contains the user prompt and the latest assistant reply, in step order. You can also omit `-o` to print the Markdown to your terminal.

## Use with your own transcript

Pass a local `transcript.jsonl` file from an Antigravity conversation. Google documents the transcript location in its [Hooks documentation](https://antigravity.google/docs/hooks#hook-payloads). On Windows, the desktop app stores it under `%USERPROFILE%\.gemini\antigravity\brain\<conversation-id>\.system_generated\logs\transcript.jsonl`.

The utility exports user prompts and assistant text. It keeps the newest entry for each step, marks source-truncated text, and wraps messages in literal Markdown blocks. Use a new output filename for each export.
