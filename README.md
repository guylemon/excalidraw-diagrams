# excalidraw-diagrams

Excalidraw scene files (`.excalidraw` JSON) plus a small static viewer.

## Diagrams

- `tesla-browser-article-narration.excalidraw` — how the Tesla in-car browser interactivity tool works, emphasizing article narration: driver voice input → Grok voice assistant → Tesla browser app → page fetch & DOM processing → text extraction & summarization → text-to-speech → car speakers, plus the user feedback loop.

## Viewing

- Raw JSON: https://raw.githubusercontent.com/guylemon/excalidraw-diagrams/main/tesla-browser-article-narration.excalidraw
- Rendered viewer (`index.html`): open it with `?file=<name>.excalidraw` to pick a scene; it defaults to the Tesla narration diagram. Drag to pan, scroll or pinch to zoom, and use the Fit button.
- Or open the `.excalidraw` file in https://excalidraw.com (Menu → Open).

## Regenerating

`python3 generate_diagram.py` rebuilds the Tesla scene; `python3 validate_diagram.py` checks the JSON, ids, bindings, overlaps and z-order.
