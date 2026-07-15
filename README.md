# CADlite

**A full parametric CAD application in a single HTML file — with embedded Python.**

![](assets/sparedemo.png)
![making pipe](assets/demoPipe.png)

By **Gabrial Alex**. CADlite extends NASSCAD (an open-source CSG CAD core by
NassLab) with a from-scratch Python scripting engine, a FreeCAD-style shell, a
sketcher, and several new workbenches — all original work layered on top of
NASSCAD's rendering/CSG core. See [Licensing](#licensing) for the attribution
this depends on.

CADlite runs entirely in the browser from one file: `CADlite.html`. No install, no
server, no network. Open it in any Chromium-based browser (Firefox works too) and
you get a FreeCAD-style modelling environment with real CSG booleans (Manifold,
in WebAssembly workers), a sketcher, workbenches — and a genuine **Python 3
interpreter** built in.

```
double-click CADlite.html            → the whole CAD app
python3 cadlite_tool.py macro.py    → run a Python macro from the CLI
```

## Highlights

| Area | What you get |
|---|---|
| **Python (CadPy)** | Full Python 3.13 in-app (Brython). Console (`` Ctrl+` ``), macro editor (`Ctrl+Shift+M`), `.py` file runner, drag-and-drop macros, `?macro=` / `?pyrun=` URL autorun |
| **Clean CAD API** | `part.make("cube", 12)`, `part.cut(a, b)`, `doc.objects()`, `view.fit()` — clearer than the FreeCAD equivalents, chainable objects |
| **UI editing from Python** | Qt-bindings-style: `ui.button`, `ui.menu`, `ui.dock`, `ui.dialog`, `ui.css` restyle any part of the interface at runtime |
| **Workbenches** | Part Design · Sketcher · **Draft 2D** · Annotation · **Materials** (density, mass/volume report) · **Robot** (5-axis FK arm) · **Python** |
| **Viewports** | 1 / 2 / 4 live viewports — each orbitable, zoomable, resizable, swappable with the main view |
| **Whitepaper mode** | One key (`W`): paper-white drafting board, model ghosting, auto top-view sketch |
| **Movable UI** | Resizable/collapsible combo view, draggable toolbar, floating dockable panels, persistent layout |
| **Modelling core** | Manifold CSG (union/subtract/intersect) in a worker pool, parametric primitives, screws/threads library, sketch → pad, patterns, annotations |
| **Import / export** | STL (binary+ASCII) · OBJ · PLY · 3MF · glTF/GLB · SVG sections |

## Python in 30 seconds

Press `` Ctrl+` `` and type:

```python
from cad import part, doc, view, ui

plate = part.box(120, 8, 60, name="Plate")
for x in (-45, -15, 15, 45):
    part.cylinder(4, 30, at=(x, 4, 0), hole=True)

part.cut(plate, *doc.objects()[1:], on_done=lambda r: print("done:", r))
view.fit()
```

Add your own tools to the interface:

```python
def greet():
    ui.msg("Hello from my tool!")

ui.button("🔧 My tool", greet)
ui.menu("Tools", "My tool…", greet, key="Ctrl+Alt+G")
ui.css("#tbx .vb-btn { border-radius: 10px; }")   # restyle anything
```

Full API reference: **[doc/documentation.md](doc/documentation.md)**

## The external macro tool

`cadlite_tool.py` (Python 3 stdlib only) runs macros like FreeCAD runs `.FCMacro`
files:

```bash
python3 cadlite_tool.py my_macro.py             # opens the app, runs the macro
python3 cadlite_tool.py --pick                  # choose the file in a dialog
python3 cadlite_tool.py my_macro.py --headless  # no window, prints macro output
python3 cadlite_tool.py my_macro.py --watch     # headless, re-runs on save
```

## Keyboard shortcuts (new)

| Key | Action |
|---|---|
| `` Ctrl+` `` | Python console |
| `Ctrl+Shift+M` | Python macro editor |
| `Ctrl+K` | Command palette |
| `W` | Whitepaper sketch mode |
| `H` / `Shift+H` / `I` / `F` | Hide / show / isolate / zoom object |

## Repository layout

```
CADlite.html          the entire application (three.js + Manifold + fonts +
                     Brython Python runtime + all workbenches, self-contained)
cadlite_tool.py      external CLI/file-manager macro runner
doc/documentation.md full user & API documentation
```

## Licensing

CADlite is © Gabrial Alex. The Python engine & CadPy API, viewports, workbenches,
sketcher, FreeCAD-style shell, and UI system are original code written for this
project.

The rendering/CSG core is inherited from NASSCAD by NassLab and used under its
**CC BY-NC 4.0** license: free for non-commercial use with attribution retained;
commercial use requires agreement with NassLab for that portion. Because the
inherited core is still part of the combined file, the CC BY-NC terms govern
CADlite as distributed here as a whole — attribution to NassLab is kept in-app
(Help → About) and here in this README.
