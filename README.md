# excalidraw-diagrams

Excalidraw scene files (`.excalidraw` JSON) plus a small static viewer.

## Diagrams

- `tesla-browser-article-narration.excalidraw`: how the Tesla in-car browser interactivity tool works, emphasizing article narration: driver voice input → Grok voice assistant → Tesla browser app → page fetch & DOM processing → text extraction & summarization → text-to-speech → car speakers, plus the user feedback loop.
  - SVG render: https://raw.githubusercontent.com/guylemon/excalidraw-diagrams/main/tesla-browser-article-narration.svg
- `phone-voice-agent-article-narration.excalidraw`: a refined concept derived from the Tesla in-car flow, for a smartphone voice-call article narration agent. User on a phone voice call → central model-agnostic Voice Agent (intent recognition, tool dispatch, barge-in / continuous narration with turn-taking) → Browser Interactivity Tool (Option A: the phone's default browser via an accessibility/automation layer; Option B: an embedded web view with direct DOM access) → page fetch & DOM processing → text extraction & summarization → TTS mixed into the voice call audio channel → phone speaker/earpiece, plus the user feedback loop with an Article Context Store (segments with audio timings) and four callouts on the design differences from the car version.
  - SVG render: https://raw.githubusercontent.com/guylemon/excalidraw-diagrams/main/phone-voice-agent-article-narration.svg

## Viewing

- Raw JSON: https://raw.githubusercontent.com/guylemon/excalidraw-diagrams/main/tesla-browser-article-narration.excalidraw
- Rendered viewer (`index.html`): use the Diagram dropdown, or open it with `?file=<name>.excalidraw`; it defaults to the Tesla narration diagram. Drag to pan, scroll or pinch to zoom, and use the Fit button. Each diagram also has a static `.svg` render that opens directly in any browser.
- Or open the `.excalidraw` file in https://excalidraw.com (Menu → Open).

## Regenerating

`python3 generate_diagram.py` rebuilds the Tesla scene and `python3 generate_phone_diagram.py` rebuilds the phone scene. `python3 validate_diagram.py <file>` checks the JSON, ids, bindings, overlaps and z-order (add `--contain=parent:child,...` for intentionally nested sub-boxes). `python3 export_svg.py <file>.excalidraw <file>.svg` exports an SVG with pure Python (no browser).
