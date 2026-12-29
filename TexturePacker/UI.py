#note this code has some Ai asisted parts to assit with the UI layout

# --- Imports ---
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFileDialog, QFormLayout, QFrame,
    QGroupBox, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QScrollArea, QSpinBox, QTabWidget, QVBoxLayout,
    QWidget,QDialog, QGridLayout,
)

import packer

IMAGE_TYPES = (".png", ".jpg", ".jpeg", ".tga", ".bmp", ".tif", ".tiff")


# --- Drag-and-drop box for one texture (click it to browse instead) ---
class DropSlot(QFrame):
    def __init__(self, title):
        super().__init__()
        self.path = None
        self.setAcceptDrops(True)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setMinimumSize(160, 190)

        layout = QVBoxLayout(self)
        self.heading = QLabel(title)
        self.thumb = QLabel("Drop image here\nor click")
        self.caption = QLabel()
        for label in (self.heading, self.thumb, self.caption):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(label)

    # Store the file and show a thumbnail
    def set_path(self, path):
        if not path.lower().endswith(IMAGE_TYPES):
            QMessageBox.warning(self, "Unsupported file", "Please use an image file.")
            return
        self.path = path
        self.caption.setText(Path(path).name)
        pixmap = QPixmap(path)
        if pixmap.isNull():
            self.thumb.setText("(no preview)")
        else:
            self.thumb.setPixmap(pixmap.scaled(
                128, 128, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))

    # Accept the drag only if it contains files
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        path = event.mimeData().urls()[0].toLocalFile()
        if path:
            self.set_path(path)
            event.acceptProposedAction()

    def mousePressEvent(self, event):
        pattern = " ".join("*" + ext for ext in IMAGE_TYPES)
        path, _ = QFileDialog.getOpenFileName(self, "Pick a texture", "", f"Images ({pattern})")
        if path:
            self.set_path(path)

class EditableDropSlot(DropSlot):
    def __init__(self, title, on_rename, on_delete):
        super().__init__(title)
        self.heading.hide()

        self.name_button = QPushButton(title)
        self.name_button.setFlat(True)
        self.name_button.setToolTip("Click to rename")
        self.name_button.clicked.connect(lambda _checked=False: on_rename(self))
        
        close = QPushButton("X")
        close.setFixedSize(24,24)
        close.setToolTip("Delete this input")
        close.clicked.connect(lambda _checked=False: on_delete(self))

        header = QHBoxLayout()
        header.addWidget(self.name_button, 1)
        header.addWidget(close)
        self.layout().insertLayout(0, header)

# --- Base class: every mode is one tab ---
# To add a mode: subclass this, then add it to the list in MainWindow
class Mode(QWidget):
    title = "Mode"
    can_pack = True

    def get_preset(self):  
        raise NotImplementedError

    def get_paths(self):    
        return {key: slot.path for key, slot in self.slots.items()}

    def refresh(self):    
        pass


# --- Standard mode: pick a preset, drop images, pack ---
class StandardMode(Mode):
    title = "Standard"

    def __init__(self):
        super().__init__()
        self.presets = {}
        self.slots = {}
        layout = QVBoxLayout(self)
        self.combo = QComboBox()
        self.slot_row = QGridLayout()
        layout.addWidget(QLabel("Preset"))
        layout.addWidget(self.combo)
        layout.addLayout(self.slot_row)
        layout.addStretch()
        self.combo.currentTextChanged.connect(self.build_slots)
        self.refresh()

    # Reload presets from the JSON file, keeping the current choice
    def refresh(self):
        current = self.combo.currentText()
        self.presets = packer.load_presets()
        self.combo.blockSignals(True)
        self.combo.clear()
        self.combo.addItems(self.presets)
        if current in self.presets:
            self.combo.setCurrentText(current)
        self.combo.blockSignals(False)
        self.build_slots()

    # Make one drop box per input in the preset
    def build_slots(self):
        old_paths = self.get_paths()
        for slot in self.slots.values():
            self.slot_row.removeWidget(slot)
            slot.deleteLater()
        self.slots = {}
        preset = self.get_preset()
        inputs = preset["inputs"] if preset else {}
        for index, (key, info) in enumerate(inputs.items()):
            slot = DropSlot(info["name"])
            if old_paths.get(key):
                slot.set_path(old_paths[key])
            self.slots[key] = slot
            row, column = divmod(index, 4)  # 4 boxes per row
            self.slot_row.addWidget(slot, row, column)

    def get_preset(self):
        return self.presets.get(self.combo.currentText())

# --- Help page: text sections only ---
class HelpMode(Mode):
    title = "Help"
    can_pack = False

    # (heading, text) pairs: add a line here to add a section
    SECTIONS = [
        ("Getting started",
         "Pick a preset, drop your textures into the boxes (or click a box "
         "to browse), set the output size and file name, then press Pack textures. "
         "For more info please read README.txt"),
        ("Custom mode",
         "Add your inputs, then add outputs and choose where each of the "
         "R, G, B and A channels comes from. Save it as a preset to reuse it in standard mode."),
        ("Advanced Settings",
         "Save 16-bit PNG: saves the exported textures as 16-bit.\n"
         "Invert roughness ↔ smoothness: converts one into the other."),
        ("Check for Updates",
         "<a href='https://github.com/johnathansborek/TexturePacker/releases'>Get the latest version</a>"),
        ("",
         "Copyright (c) 2026 Johnathan Borek."),
    ]

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)

        for heading, text in self.SECTIONS:
            box = QGroupBox(heading)
            box_layout = QVBoxLayout(box)

            label = QLabel(text)
            label.setWordWrap(True) 
            label.setOpenExternalLinks(True)
            box_layout.addWidget(label)

            layout.addWidget(box)
        
        # del all presets 
        self.del_presets= QPushButton("Restore to Defult Presets")
        self.del_presets.clicked.connect(self.del_all_presets) 
        layout.addWidget(self.del_presets)

        layout.addStretch() 

        #del functionality
    def del_all_presets(self, checked=False):
        answer = QMessageBox.question(self, "Are You Sure?", "This action can not be undone.")
        if answer == QMessageBox.StandardButton.Yes:
            packer.PRESET_FILE.unlink(missing_ok=True)
            return


# --- Custom mode: choose your own channel routing and save it ---
class CustomMode(Mode):
    title = "Custom"

    def __init__(self):
        super().__init__()
        self.inputs = {}    
        self.slots = {}    
        self.outputs = []  

        layout = QVBoxLayout(self)
        self.slot_row = QHBoxLayout()
        self.output_column = QVBoxLayout()
        layout.addLayout(self.slot_row)

        input_buttons = QHBoxLayout()
        self.add_button(input_buttons, "Add input", self.ask_input)
        #self.add_button(input_buttons, "Remove last input", self.remove_input)
        layout.addLayout(input_buttons)
        layout.addLayout(self.output_column)

        self.add_button(layout, "Add output", lambda: self.add_output())
        self.add_button(layout, "Save as preset", self.save)
        layout.addStretch()

    def add_button(self, layout, text, action):
        button = QPushButton(text)
        button.clicked.connect(lambda _checked=False: action())
        layout.addWidget(button)

    # --- Inputs ---
    def add_input(self, key, info):
        self.inputs[key] = info
        self.slots[key] = EditableDropSlot(info["name"], self.rename_input, self.remove_input)
        self.slot_row.addWidget(self.slots[key])
        self.update_choices()

    def key_of(self,slot):
        return next(key for key, s in self.slots.items() if s is slot)

    def rename_input(self, slot):
        old = self.key_of(slot)
        new, ok = QInputDialog.getText(self, "Rename input", "Input Name", text=old)
        new = new.strip()
        if not ok or not new or new == old:
            return
        if new in self.inputs:
            QMessageBox.warning(self, "Name in use", f"'{new}' already exists")
            return
        
        self.inputs = {new if k == old else k: v for k, v in self.inputs.items()}
        self.slots = {new if k == old else k: v for k, v in self.slots.items()}
        self.inputs[new]["name"] = new
        slot.name_button.setText(new)
        self.update_choices((old, new))

    def remove_input(self, slot):
        key = self.key_of(slot)
        del self.inputs[key]
        del self.slots[key]
        self.slot_row.removeWidget(slot)
        slot.deleteLater()
        self.update_choices()


    def ask_input(self):
        name, ok = QInputDialog.getText(self, "Add input", "Input name:")
        name = name.strip()
        if ok and name and name not in self.inputs:
            self.add_input(name, {"name": name, "default": [0.0, 0.0, 0.0, 1.0]})


    # --- Outputs ---
    def choices(self):
        refs = [f"{key}_{c}" for key in self.inputs for c in "RGBA"]
        return refs + list(packer.CONSTANTS)

    def add_output(self):
        box = QGroupBox("Output")
        form = QFormLayout(box)
        name = QLineEdit(f"Output{len(self.outputs) + 1}")
        form.addRow("File suffix", name)
        combos = []
        tag_combo= []
        tags = ["None", "Base Color", "Normal Map", "ORM", "Ambient Occlusion", "Roughness/Smoothness", "Metallic"]
        #Button to enable the use of tags
        use_tags = QCheckBox("Use tags")
        form.addRow(use_tags)
        use_tags.setToolTip("Use tags for conversions and use in bulk mode")


        for letter in "RGBA":
            combo = QComboBox()
            combo.addItems(self.choices())
            combo.setCurrentText("White" if letter == "A" else "Black")
            form.addRow(f"{letter} comes from", combo)
            combos.append(combo)

            #Combo box for Tags
            tag = QComboBox()
            tag.addItems(tags)
            tag.setCurrentText("None")   
            form.addRow("   Channel tag:", tag)
            form.setRowVisible(tag, False)     
            tag_combo.append(tag)
        
        #should the tag dropdown be visable 
        def toggle_tags(checked):
            for t in tag_combo:
                form.setRowVisible(t, checked)
        use_tags.toggled.connect(toggle_tags)

        entry = (box, name, combos, tag_combo, use_tags)
        remove = QPushButton("Remove this output")
        remove.clicked.connect(lambda _checked=False: self.remove_output(entry))
        form.addRow(remove)
        self.outputs.append(entry)
        self.output_column.addWidget(box)

    def remove_output(self, entry):
        self.outputs.remove(entry)
        self.output_column.removeWidget(entry[0])
        entry[0].deleteLater()

    # Keep dropdowns in step with the inputs
    def update_choices(self, renamed=None):
        for _, _, combos, _, _ in self.outputs:
            for combo in combos:
                current = combo.currentText()
                if renamed and current[: -2] == renamed[0]:
                    current = renamed[1] + current[-2:]                            
                combo.clear()
                combo.addItems(self.choices())
                fallback = list(packer.CONSTANTS)[0] #this is black
                combo.setCurrentText(current if current in self.choices() else fallback)

    # --- Preset ---
    def get_preset(self):
        names = [entry[1].text().strip() for entry in self.outputs]
        if not names or "" in names or len({n.lower() for n in names}) != len(names):
            raise ValueError("Add at least one output and give each a unique suffix.")

        outputs = []
        for n, (_, _, combos, tag_combos, use_tags) in zip(names, self.outputs):
            tags = [
                t.currentText() if use_tags.isChecked() and t.currentText() != "None" else None
                for t in tag_combos
            ]
            outputs.append({
                "name": n,
                "channels": [c.currentText() for c in combos],
                "tags": tags,
            })

        return {"inputs": dict(self.inputs), "outputs": outputs}

    def save(self):
        try:
            preset = self.get_preset()
            name, ok = QInputDialog.getText(self, "Save preset", "Preset name:")
            name = name.strip()
            if not ok or not name:
                return
            if name in packer.load_presets():
                answer = QMessageBox.question(self, "Replace preset?", f"Replace '{name}'?")
                if answer != QMessageBox.StandardButton.Yes:
                    return
            packer.save_preset(name, preset)
        except (ValueError, OSError) as error:
            QMessageBox.critical(self, "Could not save", str(error))


# --- Bulk mode: placeholder for later ---
class BulkMode(Mode):
    title = "Bulk"
    can_pack = False

    def __init__(self):
        super().__init__()
        self.slots = {}
        QVBoxLayout(self).addWidget(QLabel("Bulk mode is coming later."))


# --- Main window: mode tabs plus the shared output settings ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Texture Packer")
        self.resize(700, 750)
        self.setMinimumSize(600, 650)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Mode tabs (scrollable)
        self.tabs = QTabWidget()
        self.modes = [StandardMode(), CustomMode(), BulkMode(), HelpMode()]
        for mode in self.modes:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(mode)
            self.tabs.addTab(scroll, mode.title)
        layout.addWidget(self.tabs)

        # Output settings
        form = QFormLayout()

        #image sizes 
        IMAGE_SIZES = (256, 512, 1024, 2048, 4096, 8192)
        self.img_size = QComboBox()
        for size in IMAGE_SIZES:
            self.img_size.addItem(str(size),size)
        self.img_size.setCurrentText("512")


        self.base_name = QLineEdit("Texture")
        form.addRow("Output size (px)", self.img_size)
        form.addRow("File name", self.base_name)
        layout.addLayout(form)

#---Advanced options---
        
        self.advanced = QGroupBox("Advanced")
        adv_features = QHBoxLayout(self.advanced)

        #16 bit option
        self.sixteen_bit = QCheckBox("Save 16-bit PNG")
        self.sixteen_bit.setToolTip("Saves the exported textures as 16-bit")
        adv_features.addWidget(self.sixteen_bit)

        #Convert between Roughness and smoothness
        self.smoothness = QCheckBox("Convert roughness ↔ smoothness")
        self.smoothness.setToolTip("Converts the channel marked as roughness/smoothness. Use it to turn roughness into smoothness, or smoothness into roughness.")
        adv_features.addWidget(self.smoothness)

        #convert between Normals
        self.normal = QCheckBox("Convert OpenGl ↔ DirectX")
        self.normal.setToolTip("Converts the channel marked as normal G. Use it to convert between OpenGL and DiretX.")
        adv_features.addWidget(self.normal)

        layout.addWidget(self.advanced)

        #pack textures
        self.pack_button = QPushButton("Pack textures")
        self.pack_button.clicked.connect(self.run_pack)
        layout.addWidget(self.pack_button)
        self.tabs.currentChanged.connect(self.mode_changed)

    def current_mode(self):
        return self.modes[self.tabs.currentIndex()]

    def mode_changed(self):
        mode = self.current_mode()
        mode.refresh()
        self.pack_button.setEnabled(mode.can_pack)
        self.advanced.setVisible(isinstance(mode, StandardMode))

    # Pack, offering the override if textures are missing, then save
    def run_pack(self):
        mode = self.current_mode()
        try:
            preset = mode.get_preset()
            args = (preset, mode.get_paths(), self.img_size.currentData(),
                    isinstance(mode, StandardMode) and self.sixteen_bit.isChecked())
            invert = isinstance(mode, StandardMode) and self.smoothness.isChecked()
            
            try:
                results = packer.pack(*args, smoothness=invert)
            except packer.MissingInputs as error:
                answer = QMessageBox.warning(
                    self, "Missing textures",
                    f"{error}\n\nContinue using default values?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No)
                if answer != QMessageBox.StandardButton.Yes:
                    return
                results = packer.pack(*args, allow_missing=True, smoothness=invert)

            folder = QFileDialog.getExistingDirectory(self, "Save to folder")
            if not folder:
                return
            files = {packer.output_path(folder, self.base_name.text(), name): image
                     for name, image in results.items()}

            # Ask before overwriting anything
            if any(path.exists() for path in files):
                answer = QMessageBox.question(self, "Overwrite?", "Replace existing files?")
                if answer != QMessageBox.StandardButton.Yes:
                    return
            for path, image in files.items():
                packer.save_png(path, image)
            QMessageBox.information(self, "Done", f"Saved {len(files)} file(s).")
        except Exception as error:  # Show any problem instead of failing silently
            QMessageBox.critical(self, "Packing failed", str(error))


# --- Start the app ---
def run():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run()