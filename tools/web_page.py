"""Turns Godot's web export (build/web) into build/page, for hosts that refuse .pck files."""
import base64, pathlib, shutil
root = pathlib.Path(__file__).resolve().parent.parent
src, out = root / "build/web", root / "build/page"
shutil.rmtree(out, ignore_errors=True)
out.mkdir(parents=True)
for name in ("index.js", "index.wasm", "index.audio.worklet.js", "index.audio.position.worklet.js"):
    shutil.copy(src / name, out / name)
pack = base64.b64encode((src / "index.pck").read_bytes()).decode()
half = len(pack) // 2   # hosts take no more than 32 MB in one file
for name, part in (("pack.js", pack[:half]), ("pack2.js", pack[half:])):
    (out / name).write_text('window.GAME_PACK=(window.GAME_PACK||"")+"%s";' % part)
page = (root / "tools/page.html").read_text()
(out / "index.html").write_text(page.replace("WASM_SIZE", str((src / "index.wasm").stat().st_size)))
