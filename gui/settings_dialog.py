from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox,
    QTimeEdit, QSpinBox, QListWidget, QPushButton, QGroupBox,
    QFormLayout, QDialogButtonBox, QListWidgetItem, QMessageBox
)
from PyQt5.QtCore import QTime, Qt
from engine.config import ConfigManager, TacticalRule, SchedulerConfig

TRIGGER_LABELS = {
    "score_losing":       "Losing by N goals",
    "score_winning":      "Winning by N goals",
    "score_drawing":      "Score is drawing",
    "score_equalised":    "Score just equalised (was winning → drawing)",
    "time_reached":       "Minute >= X",
    "halftime":           "Half-time start",
    "extra_time_start":   "Extra time starts",
    "overtime_start":     "Minute >= 90",
    "penalty_shootout":   "Penalty shootout",
    "time_and_score":     "Minute >= X AND score state",
    "session_match_n":    "Session match number N",
    "session_streak_loss":"N consecutive losses",
    "session_streak_win": "N consecutive wins",
    "match_start":        "Match start (reset formation)",
}

class SettingsDialog(QDialog):
    def __init__(self, config_mgr: ConfigManager, parent=None):
        super().__init__(parent)
        self.config_mgr = config_mgr
        self._rules = list(config_mgr.config.tactical_rules)  # local copy
        self.setWindowTitle("Settings")
        self.setMinimumWidth(460)
        layout = QVBoxLayout(self)

        # --- Formation ---
        form_box = QGroupBox("Default Formation")
        form_layout = QFormLayout(form_box)
        self.cmb_formation = QComboBox()
        self.cmb_formation.addItems(["A", "B", "C"])
        self.cmb_formation.setCurrentText(config_mgr.config.formation)
        form_layout.addRow("Formation:", self.cmb_formation)
        layout.addWidget(form_box)

        # --- Scheduler ---
        sched_box = QGroupBox("Scheduler")
        sched_layout = QFormLayout(sched_box)
        self.chk_sched = QCheckBox("Enabled")
        self.chk_sched.setChecked(config_mgr.config.scheduler.enabled)
        self.time_edit = QTimeEdit(QTime.fromString(config_mgr.config.scheduler.time, "HH:mm"))
        self.time_edit.setDisplayFormat("HH:mm")
        self.spin_matches = QSpinBox()
        self.spin_matches.setRange(1, 9999)
        self.spin_matches.setValue(config_mgr.config.scheduler.match_count)
        self.cmb_condition = QComboBox()
        self.cmb_condition.addItems(["time", "match_count", "both"])
        self.cmb_condition.setCurrentText(config_mgr.config.scheduler.condition)
        self.cmb_action = QComboBox()
        self.cmb_action.addItems(["quit_game", "shutdown", "restart", "sleep"])
        self.cmb_action.setCurrentText(config_mgr.config.scheduler.action)
        sched_layout.addRow(self.chk_sched)
        sched_layout.addRow("Time:", self.time_edit)
        sched_layout.addRow("Match count:", self.spin_matches)
        sched_layout.addRow("Condition:", self.cmb_condition)
        sched_layout.addRow("Action:", self.cmb_action)
        layout.addWidget(sched_box)

        # --- Tactical Rules ---
        tact_box = QGroupBox("Tactical Rules")
        tact_v = QVBoxLayout(tact_box)
        self.rule_list = QListWidget()
        self._refresh_rule_list()
        tact_v.addWidget(self.rule_list)

        rule_btns = QHBoxLayout()
        btn_add   = QPushButton("Add Rule")
        btn_remove = QPushButton("Remove")
        btn_up    = QPushButton("▲")
        btn_down  = QPushButton("▼")
        btn_add.clicked.connect(self._add_rule)
        btn_remove.clicked.connect(self._remove_rule)
        btn_up.clicked.connect(lambda: self._move_rule(-1))
        btn_down.clicked.connect(lambda: self._move_rule(1))
        rule_btns.addWidget(btn_add)
        rule_btns.addWidget(btn_remove)
        rule_btns.addWidget(btn_up)
        rule_btns.addWidget(btn_down)
        tact_v.addLayout(rule_btns)
        layout.addWidget(tact_box)

        # --- Buttons ---
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self._save)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _refresh_rule_list(self):
        self.rule_list.clear()
        for rule in self._rules:
            label = TRIGGER_LABELS.get(rule.trigger, rule.trigger)
            extras = []
            if rule.value is not None:
                extras.append(f"N={rule.value}")
            if rule.minute is not None:
                extras.append(f"min={rule.minute}")
            if rule.score:
                extras.append(f"score={rule.score}")
            suffix = f" ({', '.join(extras)})" if extras else ""
            self.rule_list.addItem(f"{label}{suffix} → Formation {rule.formation}")

    def _add_rule(self):
        from gui.rule_editor import RuleEditorDialog
        dlg = RuleEditorDialog(self)
        if dlg.exec_():
            self._rules.append(dlg.rule)
            self._refresh_rule_list()

    def _remove_rule(self):
        row = self.rule_list.currentRow()
        if row >= 0:
            self._rules.pop(row)
            self._refresh_rule_list()

    def _move_rule(self, direction: int):
        row = self.rule_list.currentRow()
        new_row = row + direction
        if 0 <= new_row < len(self._rules):
            self._rules.insert(new_row, self._rules.pop(row))
            self._refresh_rule_list()
            self.rule_list.setCurrentRow(new_row)

    def _save(self):
        cfg = self.config_mgr.config
        cfg.formation = self.cmb_formation.currentText()
        cfg.scheduler = SchedulerConfig(
            enabled=self.chk_sched.isChecked(),
            time=self.time_edit.time().toString("HH:mm"),
            match_count=self.spin_matches.value(),
            condition=self.cmb_condition.currentText(),
            action=self.cmb_action.currentText(),
        )
        cfg.tactical_rules = self._rules
        self.config_mgr.save()
        self.accept()
