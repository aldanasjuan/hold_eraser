from krita import Krita, Extension
from PyQt5.QtCore import QObject, QEvent, qDebug
from PyQt5.QtGui import QKeySequence
from PyQt5.QtWidgets import QApplication

# Event filter that matches QKeyEvents to the current action shortcut
class _KeyListenerFilter(QObject):
	def __init__(self, action_getter, on_down, on_up):
		super().__init__()
		self._get_action = action_getter
		self._on_down = on_down
		self._on_up = on_up

	def _matches_action_shortcut(self, event):
		action = self._get_action()
		if action is None:
			return False

		# Collect all sequences bound to the action
		sequences = []
		try:
			sequences = list(action.shortcuts())
		except Exception:
			seq = action.shortcut()
			if not seq.isEmpty():
				sequences = [seq]

		if not sequences:
			return False

		# Build a sequence from the event (modifiers | key)
		try:
			seq_from_event = QKeySequence(int(event.modifiers()) | int(event.key()))
		except Exception:
			return False

		# Compare against all assigned sequences
		for seq in sequences:
			if seq == seq_from_event:
				return True
		return False

	def eventFilter(self, obj, event):
		t = event.type()
		if t == QEvent.KeyPress and not event.isAutoRepeat():
			if self._matches_action_shortcut(event):
				self._on_down()
		elif t == QEvent.KeyRelease and not event.isAutoRepeat():
			if self._matches_action_shortcut(event):
				self._on_up()
		return False


class KeyListenerExtension(Extension):
	def __init__(self, parent):
		super().__init__(parent)
		self._action = None
		self._installed = False
		self._filter = None
		self._is_pressed = False

	def setup(self):
		# Nothing to do at app startup
		pass

	def createActions(self, window):
		# Register the action; bind its shortcut via Settings > Configure Krita > Keyboard Shortcuts
		self._action = window.createAction("hold_eraser", "Hold Eraser", "tools/scripts")
		self._action.triggered.connect(self._on_key_down)

		# Install a single global event filter once
		if not self._installed:
			app = QApplication.instance()
			self._filter = _KeyListenerFilter(self._get_action, self._on_key_down, self._on_key_up)
			app.installEventFilter(self._filter)
			self._installed = True

	def _get_action(self):
		return self._action

	# Your callbacks
	def _on_key_down(self):
		# Example: print or trigger logic; replace with whatever you need
		if not self._is_pressed:
			# qDebug("[KeyListener] DOWN: " + self._action.objectName())
			self._is_pressed = True
			app = Krita.instance()
			erase_act = app.action("erase_action")
			if erase_act is not None:
				erase_act.trigger()


	def _on_key_up(self):
		if self._is_pressed:
			# qDebug("[KeyListener] UP: " + self._action.objectName())
			self._is_pressed = False
			app = Krita.instance()
			erase_act = app.action("erase_action")
			if erase_act is not None:
				erase_act.trigger()

# Register the extension
Krita.instance().addExtension(KeyListenerExtension(Krita.instance()))
