# -*- coding: utf-8 -*-
"""
uart_worker.py

Two independent QThread workers for the UART tab:

  - UartReadThread:  opens one serial port read-only-ish (readline loop),
                      emits every line it receives, and can optionally
                      append each line straight to a log file.
  - UartWriteThread: opens a second serial port, pulls raw byte packets
                      off an internal queue.Queue (so enqueue_write() from
                      the GUI thread never blocks), writes them out, and
                      then listens for an ACK for a short timeout window,
                      emitting whatever it gets back (hex + best-effort
                      ASCII).
"""

import queue
import time

import serial
from PySide6.QtCore import QThread, Signal

ACK_TIMEOUT_S = 1.0          # how long the write thread waits for a response
ACK_POLL_S = 0.02            # poll interval while bytes are arriving
IDLE_POLL_S = 0.01           # poll interval while waiting for the queue / port


def format_hex(data: bytes) -> str:
    """'09 CC DD 01 00 00 7A' style hex dump."""
    return " ".join(f"{b:02X}" for b in data)


def bytes_to_ascii(data: bytes) -> str:
    """Best-effort printable-ASCII rendering; non-printable bytes become '.'"""
    return "".join(chr(b) if 32 <= b < 127 else "." for b in data)


class UartReadThread(QThread):
    """Continuously reads lines from a serial port and emits them."""

    line_received = Signal(str)     # one decoded, stripped line of serial text
    error_occurred = Signal(str)     # fatal error (port vanished, etc.) -> ask the UI to stop us

    def __init__(self, port: str, baudrate: int, parent=None):
        super().__init__(parent)
        self.port = port
        self.baudrate = baudrate
        self._stop_requested = False
        self._serial_obj = None

    def run(self):
        try:
            self._serial_obj = serial.Serial(self.port, baudrate=self.baudrate, timeout=1)
        except Exception as exc:
            self.error_occurred.emit(f"Could not open read port {self.port}: {exc}")
            return

        try:
            while not self._stop_requested:
                try:
                    if self._serial_obj.in_waiting == 0:
                        # Avoid hammering the port with readline() calls when nothing
                        # is pending; readline() itself will also respect `timeout`.
                        time.sleep(IDLE_POLL_S)
                        continue
                    raw_line = self._serial_obj.readline()
                except Exception as exc:  # noqa: BLE001
                    if not self._stop_requested:
                        self.error_occurred.emit(f"Read port error: {exc}")
                    break

                if not raw_line:
                    continue

                line = raw_line.decode(errors="ignore").strip()
                if line:
                    self.line_received.emit(line)
        finally:
            try:
                if self._serial_obj and self._serial_obj.is_open:
                    self._serial_obj.close()
            except Exception:
                pass

    def stop(self):
        """Ask the loop to exit and block until the thread has actually finished.

        Mirrors CanReceiverThread.stop() so callers can treat both threads
        the same way (disconnect signals, call stop(), drop the reference).
        """
        self._stop_requested = True
        self.wait(2000)


class UartWriteThread(QThread):
    """Owns a serial port for TX, pulls packets from a queue, and reports ACKs."""

    tx_sent = Signal(str)             # hex string of what was just written
    ack_received = Signal(str, str)   # (ack_hex, ack_ascii)
    ack_timeout = Signal(str)         # tx_hex that got no response
    error_occurred = Signal(str)

    def __init__(self, port: str, baudrate: int, parent=None):
        super().__init__(parent)
        self.port = port
        self.baudrate = baudrate
        self._stop_requested = False
        self._serial_obj = None
        self._write_queue = queue.Queue()

    def enqueue_write(self, packet: bytes):
        """Safe to call from the GUI thread; never blocks."""
        self._write_queue.put(packet)

    def run(self):
        try:
            self._serial_obj = serial.Serial(self.port, baudrate=self.baudrate, timeout=1)
        except Exception as exc:
            self.error_occurred.emit(f"Could not open write port {self.port}: {exc}")
            return

        try:
            while not self._stop_requested:
                try:
                    packet = self._write_queue.get(timeout=0.1)
                except queue.Empty:
                    continue

                try:
                    self._serial_obj.reset_input_buffer()
                    self._serial_obj.write(packet)
                    self._serial_obj.flush()
                except Exception as exc:  # noqa: BLE001
                    self.error_occurred.emit(f"Write failed: {exc}")
                    continue

                tx_hex = format_hex(packet)
                self.tx_sent.emit(tx_hex)

                # ---- wait for an ACK (raw bytes, same shape as your snippet) ----
                ack_bytes = bytearray()
                start_time = time.time()
                while (time.time() - start_time) < ACK_TIMEOUT_S:
                    if self._stop_requested:
                        break
                    try:
                        waiting = self._serial_obj.in_waiting
                    except Exception:
                        break
                    if waiting:
                        ack_bytes.extend(self._serial_obj.read(waiting))
                        time.sleep(ACK_POLL_S)
                    else:
                        time.sleep(IDLE_POLL_S)

                if ack_bytes:
                    ack_hex = format_hex(bytes(ack_bytes))
                    ack_ascii = bytes_to_ascii(bytes(ack_bytes))
                    self.ack_received.emit(ack_hex, ack_ascii)
                else:
                    self.ack_timeout.emit(tx_hex)
        finally:
            try:
                if self._serial_obj and self._serial_obj.is_open:
                    self._serial_obj.close()
            except Exception:
                pass

    def stop(self):
        self._stop_requested = True
        self.wait(2000)
