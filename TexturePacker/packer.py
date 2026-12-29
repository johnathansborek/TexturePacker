#Created by Johnthan Borek 

'''
Goals for 1.1.0
    -Build the Bulk Mode system 
        -Build the libary for the defult packing names 
        
    -Build the converter for converting a normal from DX to OpenGL
        -this will need to change the custom mode to know what is the normal map

    -Update the custom mode to have dropdowns for tags on channels 
        -Base Color, Normal RGB, ORM, AO, Roughness/Smoothness, Metalic  
        -need to update the save presets layout

'''

# --- Imports ---
import json
import re
from pathlib import Path
import os

import cv2 as cv
import numpy as np

# --- Settings ---
APP_DIR = Path(os.getenv("APPDATA", Path.home())) / "TexturePacker"
APP_DIR.mkdir(parents=True, exist_ok=True)
PRESET_FILE = APP_DIR / "presets.json"
CHANNEL_INDEX = {"R": 2, "G": 1, "B": 0, "A": 3}       
CONSTANTS = {"Black": 0.0, "White": 1.0}               

# --- Built-in preset ---
# "default" is the R, G, B, A used if you override a missing texture (0 to 1)
DEFAULT_PRESETS = {
    "Opaque (2 Textures)": {
        "inputs": {
            "BC":  {"name": "Base Color", "default": [1.0, 1.0, 1.0, 1.0]},
            "NM":  {"name": "Normal",     "default": [0.5, 0.5, 1.0, 1.0]},
            "ORM": {"name": "ORM",        "default": [1.0, 0.5, 0.0, 1.0]},
        },
        "outputs": [
            {"name": "Packed_BaseColor", "channels": ["BC_R", "BC_G", "BC_B", "ORM_R"],
             "roughness": [False, False, False, False]},
            {"name": "Packed_Normal",    "channels": ["NM_R", "NM_G", "ORM_G", "ORM_B"],
             "roughness": [False, False, True, False]},
        ],
    },
    "Masked (2 Textures)": {
        "inputs": {
            "BC":  {"name": "Base Color", "default": [1.0, 1.0, 1.0, 1.0]},
            "NM":  {"name": "Normal",     "default": [0.5, 0.5, 1.0, 1.0]},
            "ORM": {"name": "ORM",        "default": [1.0, 0.5, 0.0, 1.0]},
        },
        "outputs": [
            {"name": "Packed_BaseColor", "channels": ["BC_R", "BC_G", "BC_B", "BC_A"],
             "roughness": [False, False, False, False]},
            {"name": "Packed_Normal",    "channels": ["NM_R", "NM_G", "ORM_R", "ORM_G"],
             "roughness": [False, False, False, True]},
        ],
    },
     "ORM": {
        "inputs": {
            "Ambient Occlusion": {
                "name": "Ambient Occlusion", "default": [1.0, 1.0, 1.0, 1.0]},
            "Roughness": {
                "name": "Roughness/Smoothness", "default": [0.5, 0.5, 0.5, 1.0]},
            "Metallic": {
                "name": "Metallic","default": [0.0, 0.0, 0.0, 1.0]}
        },
        "outputs": [
            {"name": "ORM", "channels": ["Ambient Occlusion_R", "Roughness_R", "Metallic_R", "White"],
             "roughness": [False, True, False, False]}
        ] 
     },
}


# --- Error for missing textures, so the UI can offer an override ---
class MissingInputs(Exception):
    def __init__(self, names):
        super().__init__("Missing textures: " + ", ".join(names))


# --- Preset loading and saving ---
def load_presets():
    if not PRESET_FILE.exists(): 
        write_presets(DEFAULT_PRESETS)

    try:
        return json.loads(PRESET_FILE.read_text(encoding="utf-8"))
    except ValueError:
        PRESET_FILE.replace(PRESET_FILE.read_text(encoding="utf-8"))
        write_presets(DEFAULT_PRESETS)
        return load_presets()


def write_presets(presets):
    PRESET_FILE.write_text(json.dumps(presets, indent=4), encoding="utf-8")


def save_preset(name, preset):
    presets = load_presets()
    presets[name] = preset
    write_presets(presets)


# --- Image loading ---
def load_image(path, size):
    img = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Could not read image: {path}")
    if img.dtype not in (np.uint8, np.uint16):
        raise ValueError(f"Only 8-bit and 16-bit images are supported: {path}")

    # Scale to 0-1 so 8-bit and 16-bit inputs can be mixed
    img = img.astype(np.float32) / np.iinfo(img.dtype).max

    # Force 4 channels
    if img.ndim == 2:
        img = cv.cvtColor(img, cv.COLOR_GRAY2BGRA)
    elif img.shape[2] == 3:
        img = cv.cvtColor(img, cv.COLOR_BGR2BGRA)

    shrinking = size < max(img.shape[:2])
    method = cv.INTER_AREA if shrinking else cv.INTER_LINEAR
    return cv.resize(img, (size, size), interpolation=method)


#--- image conversion---
def cvt_roughness(img):
    return 1.0 - img
def cvt_normal(img):
    return 1.0 - img

# --- Packing ---
def pack(preset, paths, size, sixteen_bit=False, allow_missing=False, smoothness=False):
    inputs, outputs = preset["inputs"], preset["outputs"]

    # Find which inputs the outputs actually use
    used = {ref.rsplit("_", 1)[0]
            for out in outputs for ref in out["channels"] if ref not in CONSTANTS}
    missing = [inputs[k]["name"] for k in inputs if k in used and not paths.get(k)]
    if missing and not allow_missing:
        raise MissingInputs(missing)

    # Load each used texture, or build a flat one from its default
    images = {}
    for key in used:
        if paths.get(key):
            images[key] = load_image(paths[key], size)
        else:
            r, g, b, a = inputs[key]["default"]
            images[key] = np.full((size, size, 4), (b, g, r, a), dtype=np.float32)

    # Returns one single channel, such as "ORM_G"
    def channel(ref):
        if ref in CONSTANTS:
            return np.full((size, size), CONSTANTS[ref], dtype=np.float32)
        key, letter = ref.rsplit("_", 1)
        return images[key][:, :, CHANNEL_INDEX[letter]]

    # Build each output, inverting roughness channels if asked
    dtype = np.uint16 if sixteen_bit else np.uint8
    results = {}
    for out in outputs:
        flags = out.get("roughness", [False] * 4)
        channels = []
        for ref, is_rough in zip(out["channels"], flags):
            data = channel(ref)
            if smoothness and is_rough:
                data = cvt_roughness(data)
                
            channels.append(data)

        r, g, b, a = channels
        merged = cv.merge([b, g, r, a])
        results[out["name"]] = np.rint(merged * np.iinfo(dtype).max).astype(dtype)
    return results


# --- Saving ---
def output_path(folder, base_name, output_name):
    file_name = re.sub(r'[<>:"/\\|?*]', "_", f"{base_name}_{output_name}.png")
    return Path(folder) / file_name


def save_png(path, image):
    ok, data = cv.imencode(".png", image)
    if not ok:
        raise ValueError(f"Could not encode: {path}")
    data.tofile(path)
