# gui/rule_editor.py
from PyQt5.QtWidgets import (
    QDialog, QFormLayout, QComboBox, QSpinBox, QDialogButtonBox, QLabel
)
from engine.config import TacticalRule
from gui.settings_dialog import TRIGGER_LABELS

class RuleEditorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Tactical Rule")
        self.rule = None
        layout = QFormLayout(self)

        self.cmb_trigger = QComboBox()
        for key, label in TRIGGER_LABELS.items():
            self.cmb_trigger.addItem(label, key)
        layout.addRow("Trigger:", self.cmb_trigger)

        self.spin_value = QSpinBox()
        self.spin_value.setRange(1, 99)
        self.spin_value.setValue(1)
        layout.addRow("N (goals / matches):", self.spin_value)

        self.spin_minute = QSpinBox()
        self.spin_minute.setRange(0, 120)
        layout.addRow("Minute:", self.spin_minute)

        self.cmb_score = QComboBox()
        self.cmb_score.addItems(["", "losing", "winning", "drawing"])
        layout.addRow("Score state (for time_and_score):", self.cmb_score)

        self.cmb_formation = QComboBox()
        self.cmb_formation.addItems(["A", "B", "C", "default"])
        layout.addRow("Switch to formation:", self.cmb_formation)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self._accept)
        btns.rejected.connect(self.reject)
        layout.addRow(btns)

    def _accept(self):
        trigger = self.cmb_trigger.currentData()
        score = self.cmb_score.currentText() or None
        self.rule = TacticalRule(
            trigger=trigger,
            value=self.spin_value.value(),
            minute=self.spin_minute.value() if self.spin_minute.value() > 0 else None,
            score=score,
            formation=self.cmb_formation.currentText(),
        )
        self.accept()
