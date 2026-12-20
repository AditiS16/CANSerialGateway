"""
can_worker.py

Background receive thread for the Canable tool.
"""

from PySide6.QtCore import QThread, Signal


class CanReceiverThread(QThread):
    """Continuously polls bus.recv() and emits each received frame."""

    frame_received = Signal(object)   # emits a can.Message
    error_occurred = Signal(str)      # emits an error message string

    def __init__(self, bus, poll_timeout=0.5, parent=None):
        super().__init__(parent)
        self._bus = bus
        self._poll_timeout = poll_timeout
        self._running = False

    def run(self):
        self._running = True
        while self._running:
            try:
                msg = self._bus.recv(timeout=self._poll_timeout)
            except Exception as exc:  
                self.error_occurred.emit(str(exc))
                self._running = False
                break
            if msg is not None:
                self.frame_received.emit(msg)

    def stop(self):
        """Ask the loop to exit and block until the thread has actually stopped."""
        self._running = False
        self.wait(2000)
