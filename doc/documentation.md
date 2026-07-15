# CADlite documentation

Everything in this document refers to `CADlite.html` — the complete application in
one file. Python features are provided by **CadPy**, the embedded Python 3.13
runtime (Brython) with a CAD object model bound to the scene.

---

## 1. The Python console

* Open with `` Ctrl+` ``, the 🐍 toolbar button, **Tools ▸ Python console**, or the
  **Python** workbench.
* `Enter` runs, `Shift+Enter` inserts a newline, `↑`/`↓` walk the history.
* It is a real REPL: expressions echo their value, `_` holds the last result.
* `↺` resets the console namespace; `🗑` clears the output.
* The console namespace is pre-seeded — `part`, `doc`, `view`, `ui`, `app`, `Obj`
  are available without imports. `import cad` also works (`from cad import part`).
* The full standard library is available: `math`, `json`, `re`, `random`,
  `itertools`, `dataclasses`, …

## 2. Macros

Four ways to run a `.py` file:

1. **▶ run .py** button in the console header (file picker).
2. **Macro editor** (`Ctrl+Shift+M`): write, `Ctrl+Enter` to run, save/open `.py`,
   built-in examples in the dropdown.
3. **Drag & drop** a `.py` file anywhere onto the window.
4. **URL parameters**:
   * `CADlite.html?macro=<url>` — fetch a macro over HTTP and run it,
   * `CADlite.html?pyrun=<urlsafe-base64>` — run inline source.

Macros run in a fresh namespace with `__name__ == '__main__'`.

### The external tool

```bash
python3 cadlite_tool.py macro.py              # serve + open browser + run
python3 cadlite_tool.py --pick                # file-manager dialog
python3 cadlite_tool.py macro.py --headless   # print macro output to stdout
python3 cadlite_tool.py macro.py --watch      # headless, re-run on file change
python3 cadlite_tool.py macro.py --app /path/to/CADlite.html
```

---

## 3. CadPy API reference

### 3.1 `part` — create and combine solids

```python
part.make(type, size=20, at=None, name=None, color=None,
          rot=None, dims=None, hole=False)   # → Obj
```

`type` ∈ `cube · sphere · cylinder · cone · pyramid · roof · roofarc ·
halfsphere · tube · wedge`. Options: `at=(x, y, z)` position (mm; omit for
automatic non-colliding placement), `rot=(rx, ry, rz)` degrees,
`dims=(w, h, d)` bounding dimensions, `color="#rrggbb"`, `hole=True` marks a
CSG subtraction volume.

Convenience constructors (all return `Obj`, all accept the same keywords):

```python
part.box(w, h, d)          part.cube(size)          part.sphere(r)
part.cylinder(r, h)        part.cone(r, h)          part.tube(ro, ri, h)
part.pyramid(size)         part.wedge(size)         part.roof(size)
part.text("Hello", size=20, depth=5)
```

Boolean operations — **asynchronous** (Manifold runs in WebAssembly workers).
The result object arrives in the callback:

```python
part.cut(target, *tools, on_done=None)     # target − tools
part.union(*objects, on_done=None)         # also: part.fuse(...)
part.intersect(*objects, on_done=None)

def done(res):                             # res is the new Obj (or None)
    res.name = "Bracket"
part.cut(plate, hole1, hole2, on_done=done)
```

`app.csg_ready` (bool) tells whether the engine is booted;
`app.when_csg_ready(fn)` defers `fn()` until it is.

Patterns:

```python
part.array(obj, count, dx=0, dy=0, dz=0)      # linear — returns [obj, clones…]
part.polar(obj, count, radius=None, cx=0, cz=0)  # circular around (cx, cz)
```

### 3.2 `Obj` — a scene object handle

Returned by `part.*` and `doc.get`. Transform methods chain.

```python
o.name       o.pos        o.rot        o.dims      # read/write properties
o.color      o.opacity    o.visible    o.hole
o.info()                        # dict snapshot of everything above

o.move(dx, dy, dz)              # relative translate (mm)
o.move_to(x, y, z)              # absolute
o.rotate(rx, ry, rz)            # relative, degrees
o.rotate_to(rx, ry, rz)
o.dim(w, h, d)                  # set world-axis bounding dims
o.scale(1.5)                    # uniform scale
o.drop()                        # rest on the ground plane
o.clone()                       # → new Obj
o.delete()
o.select(add=False)
o.fit()                         # zoom the camera onto this object
```

### 3.3 `doc` — the document

```python
doc.objects()        # [Obj, …]           len(doc), iteration, doc[ref] work too
doc.names()          # ['Cube_1', …]
doc.get("Cube_1")    # by name or id → Obj (LookupError if missing)
doc.selection()      # currently selected [Obj, …]
doc.select(a, b)     # set the selection
doc.clear()          # delete everything (undo-able)
doc.new()            # new project
doc.save()           # download .nas project file
doc.export("stl")    # stl | stlascii | obj | 3mf | glb | ply
```

### 3.4 `view` — camera and display

```python
view.set("top")          # top | front | right | persp | home  (animated)
view.fit()               # frame all objects
view.shot()              # PNG screenshot download
view.xray()              # toggle X-ray
view.grid()              # toggle grid
view.theme("light")      # light | dark
view.viewports(4)        # 1 | 2 | 4 viewport layout
view.paper(True)         # whitepaper sketch mode on/off
```

### 3.5 `ui` — edit the interface (Qt-bindings equivalent)

```python
h = ui.button("⚙ Tool", fn, tooltip="…")      # toolbar button    → handle
h = ui.menu("Tools", "My entry…", fn, key="Ctrl+Alt+X")   # menubar item
d = ui.dock("Panel title", "<b>any html</b>") # floating panel    → Dock
d.set("<p>new content</p>")                   # replace panel HTML
d.bind("button.go", "click", fn)              # wire events inside the panel
d.close()

ui.dialog("Parameters",                        # modal form
          [("Width", 20), ("Height", 10)],
          lambda vals: print(vals))            # vals is a dict of strings

ui.msg("Done!")                                # notification
name = ui.ask("Part name?", "Bracket")         # blocking prompt (str | None)
h = ui.css("#tbx { opacity: .9 }")             # inject a CSS override
h.remove()                                     # every handle can be removed

ui.workbench("draft")                          # switch workbench
ui.console(True)                               # show/hide the Python console
```

Python callables are passed directly as event handlers — exceptions inside them
are printed to the Python console.

### 3.6 `app`

```python
app.version          # version string
app.log("msg")       # write to the CADlite log
app.after(ms, fn)    # run fn after a delay
app.csg_ready        # bool — Manifold worker pool booted
app.when_csg_ready(fn)
```

---

## 4. Workbenches

Select in the top-left dropdown. Each workbench has its own toolbar.

### Part Design
The original modelling bench: primitives, screws/threads library, CSG buttons,
3-D text, import/export.

### Sketcher
`▦ Top / ▤ Front / ▥ Side` starts a sketch on that plane. Line, rectangle,
circle, arc, polygon, eraser; grid + vertex snapping. `✔ Pad` extrudes to a
solid (editable later — double-click or ✎). `Esc` cancels, `Enter` finishes.

### Draft 2D
2-D drafting that produces **flat wire objects** (thin solids — they save,
undo, export and participate in CSG like any other object).
`✏ New draft` opens the ground-plane editor (same drawing tools as the
Sketcher), `✔ Finish wire` converts the drawing. Combine with **whitepaper
mode** (`W` or the ▤ button) for a drawing-board environment.

### Annotation
Distance dimensions, leader labels, auto-dimensions — persisted in the project.

### Materials
Pick a preset (steel, aluminium, titanium, brass, copper, PLA, ABS, PETG, oak,
glass, rubber, concrete) → `✓ Apply` to the selection. Sets appearance *and*
density; `⚖ Mass` opens the volume/mass report (per-object and totals,
computed from the actual mesh volume). Assignments persist in the project file.

### Robot
`🤖 New arm` builds a parametric 5-axis arm (base yaw, shoulder, elbow, wrist
pitch, hand roll). `🎚 Joints` opens the controller dock — drag sliders for
live forward kinematics; `⌂ Home` and `🎲 Pose` included. The parts are regular
objects: pose them, save them, CSG them.

### Python
Shortcut bench: console, macro editor, run-file.

---

## 5. Viewports & whitepaper mode

* **View ▸ 2 viewports** adds a live *Top* inset; **4 viewports** adds
  *Top / Front / Right* (or use the ⊞ toolbar button).
* Each inset: **drag** = orbit, **Shift+drag** = pan, **wheel** = zoom,
  header-drag moves it, corner-drag resizes it, `⇄` swaps it with the main
  camera, `✕` closes it.
* **Whitepaper mode** (`W`, ▤, or View menu): white drafting-paper background
  with a millimetre grid, solids ghosted, camera to top, a sketch starts
  automatically. Press `W` again to restore the previous theme and camera.

## 6. Movable / resizable UI

* **Combo view** (model tree + properties): drag its right edge to resize,
  double-click the tab bar to collapse to a strip. Width persists.
* **Toolbar**: drag the `⠿` grip to move it anywhere; double-click the grip to
  reset. Position persists.
* **Python console**: drag its top edge to resize.
* **Docks** (macro editor, robot controller, `ui.dock` panels): drag the title
  bar, resize from the corner.
* **View ▸ Reset UI layout** restores everything.

## 7. Headless / automation

CADlite runs fully headless for CI or batch work:

```bash
chromium --headless=new --no-sandbox --enable-unsafe-swiftshader \
  --virtual-time-budget=45000 --dump-dom \
  "file:///path/CADlite.htm?nowelcome&pyrun=<urlsafe-b64>" \
  | grep -o '<div id="py-autorun-out"[^>]*>.*</div>'
```

`print()` output of an autorun macro is mirrored into the hidden
`#py-autorun-out` element — `cadlite_tool.py --headless` wraps exactly this.

Notes for headless runs: IndexedDB-based features (undo journal) and the CSG
worker pool may not initialise under `--virtual-time-budget`; everything else
(geometry, Python, UI DOM) behaves normally.

## 8. URL parameters

| Parameter | Effect |
|---|---|
| `?nowelcome` | skip the welcome screen |
| `?palette` | open the command palette on startup |
| `?macro=<url>` | fetch + run a Python macro |
| `?pyrun=<b64>` | run base64-encoded Python source |

## 9. Architecture (for hackers)

`CADlite.htm` is organised as a core app plus append-only extension modules,
each a self-contained `<style>/<script>` block before `</body>`:

| Module | Contents |
|---|---|
| core | three.js r128, Manifold CSG worker pool, geometry pool, primitives, import/export |
| 1–2 | model tree, layers, parametric expressions, patterns, flat theme |
| 3 | menubar, workbench selector, docked combo view |
| 4 | sketcher, annotations, nav cube, V2 theme |
| 5 | branding, command palette, welcome screen |
| **6** | **CadPy: Brython runtime + `cad` API + console/editor/macro system + `ui` bindings** |
| **7** | **multi-viewport, movable/resizable UI, whitepaper mode** |
| **8** | **workbench registry + Draft 2D + Materials + Robot** |
| **9** | **re-implemented core routines (placement, STL/OBJ parsers, camera tweens, colours)** |

Python↔JS bridge: the JS side exposes `window.CADJS` (creation, transforms,
selection, CSG, view, UI factory); the Python side (`cl_py_boot`) wraps it in
the `cad` module. Structured data crosses the bridge as JSON strings; Python
callables cross directly as JS functions.
