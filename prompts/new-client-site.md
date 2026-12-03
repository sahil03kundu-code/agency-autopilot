# Build agent prompt (optional, uses your existing Claude plan, no extra cost)

Paste this into Claude (claude.ai or Claude Code) after a client call. It only writes a short YAML file,
so it uses very few tokens. The template does the design.

---
Read `clients/example-clinic/site.yaml` for the format. Using my call notes below, write
`clients/<short-name>/site.yaml` for the new client. Rules: use only facts from the notes, write
"CHANGE-ME" where something is missing, keep the headline under 8 words, 3 to 6 services with prices
if given, plain friendly English. Do not write HTML. Then run `python agents/build.py clients/<short-name>`.

Call notes:
<paste notes here>
