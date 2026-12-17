import json
import os
import subprocess
import sys

root = os.path.join(sys.prefix, "Library") if sys.platform == "win32" else sys.prefix
manifest_dir = os.path.join(root, "share", "onnxruntime", "ep_plugins")

env = dict(os.environ)
env.pop("ORT_EP_PLUGIN_PATH", None)
env.pop("ORT_DISABLE_EP_PLUGIN_DISCOVERY", None)
if sys.platform == "win32":
    env_vars = os.path.join(sys.prefix, "etc", "conda", "env_vars.d", "onnxruntime.json")
    with open(env_vars) as f:
        value = json.load(f)["ORT_EP_PLUGIN_PATH"]
    assert os.path.normcase(os.path.normpath(value)) == os.path.normcase(manifest_dir), (value, manifest_dir)
    env["ORT_EP_PLUGIN_PATH"] = value

os.makedirs(manifest_dir, exist_ok=True)
manifest = os.path.join(manifest_dir, "conda-forge-recipe-test.json")
with open(manifest, "w") as f:
    json.dump({"registration_name": "conda_forge_recipe_test", "library_path": "missing"}, f)
try:
    result = subprocess.run(
        [sys.executable, "-c", "import onnxruntime as ort; print(ort.get_available_providers())"],
        env=env, capture_output=True, text=True, check=True,
    )
finally:
    os.remove(manifest)
stderr = result.stderr.replace("\x00", "")
print(result.stdout, stderr)
assert "conda-forge-recipe-test.json" in stderr, "the manifest directory was not searched"
