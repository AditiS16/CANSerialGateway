"""
canable_tool_app.py

The two tabs are independent: starting/stopping the CAN bus has no effect
on the UART ports and vice versa.
"""

import sys
import os

# --------------------------------------------------------------------------
# This guard must run before any other imports --
# in particular before `can`, `candle`, `candle_api`, and `serial` -- since
# some of those may touch stdout/stderr at import time.
# --------------------------------------------------------------------------
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import json
import threading
import time
from collections import deque
from pathlib import Path

import can
try:
    import candle.candle_bus
    import candle_api
    import candle_api.bindings
except ImportError:
    pass
import serial.tools.list_ports
from PySide6.QtCore import Qt, Slot, QTimer
from PySide6.QtGui import QStandardItemModel, QStandardItem, QColor, QBrush, QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QMessageBox, QFileDialog, QInputDialog,
    QTableWidgetItem, QWidget, QHBoxLayout, QCheckBox, QDialog, QVBoxLayout,
    QPlainTextEdit, QDialogButtonBox,
)

from Canable_Tool_UI import Ui_MainWindow
from theme import apply_theme
from utils import (
    ParseError, kbits_to_bps, parse_percent, parse_can_id, parse_data_bytes,
    is_valid_length, format_data,
)

MAX_LOG_LINES = 5000          # cap on how many lines we keep in the receive log/model
DEFAULT_CYCLIC_PERIOD_MS = 500.0

# The CANable enumerates as channel 0 unless you have more than one device
# plugged in.
DEFAULT_CHANNEL = 0

DISPLAY_MAX_LINES = 2000     # cap for the UART Save Logs buffer (the on-screen view is capped via setMaximumBlockCount)
SAVE_LOG_MAX_LINES = 35000

# --- batched view refresh (see _flush_can_view / _flush_uart_view) -----------

VIEW_REFRESH_INTERVAL_MS = 150

_EPOCH_SANITY_THRESHOLD = 1e9   # ~Sept 2001; any real wall-clock "now" is well above this

# --- saved UART hex commands (see _load_saved_commands / on_uart_save_cmd_clicked) -----

APP_DATA_DIR_NAME = "UV_CANSerial_Gateway"


def _app_data_dir() -> Path:
    """Directory to store/read app data (currently just uart_saved_commands.json).
    """
    if getattr(sys, "frozen", False):
        if sys.platform == "win32":
            base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        else:
            base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        data_dir = base / APP_DATA_DIR_NAME
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir

    # Dev run: keep the previous behaviour, next to this script.
    return Path(__file__).resolve().parent


def _resource_path(relative_path: str) -> Path:
    """Resolve a path to a bundled resource (currently just app_icon.ico)
    that works identically in dev and frozen runs.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent
    return base / relative_path


APP_ICON_PATH = _resource_path("app_icon.ico")

SAVED_COMMANDS_PATH = _app_data_dir() / "uart_saved_commands.json"
MAX_SAVED_COMMANDS = 100       # sane ceiling so the dropdown/file can't grow unbounded
SAVED_COMMANDS_PLACEHOLDER = "-- saved commands --"

print(f"[uart_saved_commands] using: {SAVED_COMMANDS_PATH}")


def _checkbox_cell(checked=False):
    """Wrap a centered QCheckBox in a container widget for use as a table cell widget."""
    container = QWidget()
    layout = QHBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setAlignment(Qt.AlignCenter)
    box = QCheckBox()
    box.setChecked(checked)
    layout.addWidget(box)
    container.checkbox = box
    return container


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Title-bar / taskbar icon for THIS window.
        if APP_ICON_PATH.exists():
            self.setWindowIcon(QIcon(str(APP_ICON_PATH)))

        # --- CAN runtime state ----------------------------------------------
        self.bus = None
        self.rx_thread = None
        self.can_config = None     # kwargs that actually go into can.Bus(...)
        self.brs_enabled = False   # whether to set bitrate_switch on FD messages we send
        self.cyclic_tasks = {}      # row unique-id -> (CyclicSendTaskABC, period_ms)
        self._row_id_counter = 0
        self._updating_table = False   # guards against itemChanged recursion
        self.frame_log = deque(maxlen=MAX_LOG_LINES)
        self._can_pending_lines = []   # lines received since the last view flush
        self._can_pending_lock = threading.Lock()
        self._log_start_time = None    # time.time() reference point; trace timestamps are elapsed time since this

        # --- UART runtime state ----------------------------------------------
        self.uart_read_thread = None
        self.uart_write_thread = None
        self.uart_log = deque(maxlen=SAVE_LOG_MAX_LINES)   # mirrors plainTextEdit_uartLog, for Save Logs
        self._uart_pending_lines = []   # lines received since the last view flush
        self.uart_saved_commands = []   # shared list of hex strings, persisted to SAVED_COMMANDS_PATH

        # --- receive window model (Tab 1) -------------------------------------------
        self.receive_model = QStandardItemModel(self)
        self.ui.listView.setModel(self.receive_model)

        # --- batched view-refresh timers (see VIEW_REFRESH_INTERVAL_MS above) -------
        self._can_view_timer = QTimer(self)
        self._can_view_timer.setInterval(VIEW_REFRESH_INTERVAL_MS)
        self._can_view_timer.timeout.connect(self._flush_can_view)
        self._can_view_timer.start()

        self._uart_view_timer = QTimer(self)
        self._uart_view_timer.setInterval(VIEW_REFRESH_INTERVAL_MS)
        self._uart_view_timer.timeout.connect(self._flush_uart_view)
        self._uart_view_timer.start()

        self._wire_signals()
        self._set_connected_state(False)

        # start the transmit table with one example row
        self._add_transmit_row()

        # populate the UART port dropdowns and set the initial button states
        self._refresh_uart_ports(which="read")
        self._refresh_uart_ports(which="write")
        self._set_uart_read_connected_state(False)
        self._set_uart_write_connected_state(False)

        # load any previously-saved UART hex commands and populate both dropdowns
        self._load_saved_commands()
        self._refresh_saved_commands_combo(self.ui.comboBox_uartSavedCmds1)
        # self._refresh_saved_commands_combo(self.ui.comboBox_uartSavedCmds2)

    # ------------------------------------------------------------------ wiring
    def _wire_signals(self):
        # ---- Tab 1: CAN ----
        self.ui.checkBox_3.toggled.connect(self._on_can_checked)
        self.ui.checkBox_4.toggled.connect(self._on_canfd_checked)

        self.ui.pushButton.clicked.connect(self.on_done_clicked)        # DONE
        self.ui.pushButton_2.clicked.connect(self.on_start_clicked)     # START
        self.ui.pushButton_3.clicked.connect(self.on_stop_clicked)      # STOP
        self.ui.pushButton_4.clicked.connect(self.on_transmit_single)   # Transmit Single Message
        self.ui.pushButton_5.clicked.connect(self.on_toggle_cyclic)     # Enable Cyclic Message
        self.ui.pushButton_6.clicked.connect(self.on_clear_receive)     # Clear Receive Window
        self.ui.pushButton_7.clicked.connect(self.on_save_logs)         # Save Logs Window
        self.ui.pushButton_8.clicked.connect(self.on_show_recent)       # Show Recent Frames

        self.ui.pushButton_addRow.clicked.connect(lambda: self._add_transmit_row())
        self.ui.pushButton_removeRow.clicked.connect(self.on_remove_row)
        self.ui.tableWidget_transmit.currentCellChanged.connect(self._update_cyclic_button_label)
        self.ui.tableWidget_transmit.itemChanged.connect(self._on_transmit_item_changed)

        # ---- Tab 2: UART ----
        self.ui.pushButton_uartReadRefresh.clicked.connect(lambda: self._refresh_uart_ports(which="read"))
        self.ui.pushButton_uartWriteRefresh.clicked.connect(lambda: self._refresh_uart_ports(which="write"))

        self.ui.pushButton_uartReadOpen.clicked.connect(self.on_uart_read_open_clicked)
        self.ui.pushButton_uartWriteOpen.clicked.connect(self.on_uart_write_open_clicked)

        self.ui.pushButton_uartClearLog.clicked.connect(self.on_uart_clear_log)
        self.ui.pushButton_uartSaveLog.clicked.connect(self.on_uart_save_logs)

        self.ui.pushButton_uartSend.clicked.connect(lambda: self.on_uart_send_raw_command(self.ui.lineEdit_uartHexCommand))
        self.ui.lineEdit_uartHexCommand.returnPressed.connect(lambda: self.on_uart_send_raw_command(self.ui.lineEdit_uartHexCommand))

        # self.ui.pushButton_uartSend2.clicked.connect(lambda: self.on_uart_send_raw_command(self.ui.lineEdit_uartHexCommand2))
        # self.ui.lineEdit_uartHexCommand2.returnPressed.connect(lambda: self.on_uart_send_raw_command(self.ui.lineEdit_uartHexCommand2))

        # ---- Tab 2: UART saved commands ----
        self.ui.pushButton_uartSaveCmd.clicked.connect(lambda: self.on_uart_save_cmd_clicked(self.ui.lineEdit_uartHexCommand))
        # self.ui.pushButton_uartSaveCmd2.clicked.connect(lambda: self.on_uart_save_cmd_clicked(self.ui.lineEdit_uartHexCommand2))

        self.ui.comboBox_uartSavedCmds1.activated.connect(
            lambda index: self.on_saved_cmd_selected(index, self.ui.comboBox_uartSavedCmds1, self.ui.lineEdit_uartHexCommand)
        )
        # self.ui.comboBox_uartSavedCmds2.activated.connect(
        #     lambda index: self.on_saved_cmd_selected(index, self.ui.comboBox_uartSavedCmds2, self.ui.lineEdit_uartHexCommand2)
        # )

        # ---- Menu bar: tab switching ----
        self.ui.actionShowCanTab.triggered.connect(lambda: self.ui.tabWidget.setCurrentIndex(0))
        self.ui.actionShowUartTab.triggered.connect(lambda: self.ui.tabWidget.setCurrentIndex(1))
        self.ui.tabWidget.currentChanged.connect(self._on_tab_changed)

    def _on_tab_changed(self, index):
        # Keep the View-menu checkmarks in sync if the user clicked a tab
        # header directly instead of using the menu.
        self.ui.actionShowCanTab.setChecked(index == 0)
        self.ui.actionShowUartTab.setChecked(index == 1)

    # =====================================================================
    # TAB 1: CAN / CAN-FD  (unchanged from the original implementation)
    # =====================================================================

    # ---------------------------------------------------------- CAN/CANFD radio behaviour
    @Slot(bool)
    def _on_can_checked(self, checked):
        if checked:
            self.ui.checkBox_4.blockSignals(True)
            self.ui.checkBox_4.setChecked(False)
            self.ui.checkBox_4.blockSignals(False)

    @Slot(bool)
    def _on_canfd_checked(self, checked):
        if checked:
            self.ui.checkBox_3.blockSignals(True)
            self.ui.checkBox_3.setChecked(False)
            self.ui.checkBox_3.blockSignals(False)

    # ---------------------------------------------------------------- DONE
    def on_done_clicked(self):
        try:
            nominal_bps = kbits_to_bps(self.ui.lineEdit.text())
        except ParseError as exc:
            QMessageBox.warning(self, "Invalid input", f"Nominal Bitrate: {exc}")
            return

        data_text = self.ui.lineEdit_2.text().strip()
        data_bps = None
        if data_text:
            try:
                data_bps = kbits_to_bps(data_text)
            except ParseError as exc:
                QMessageBox.warning(self, "Invalid input", f"Data Bitrate: {exc}")
                return

        fd = self.ui.checkBox_4.isChecked()
        classic = self.ui.checkBox_3.isChecked()
        if not fd and not classic:
            QMessageBox.warning(self, "Select protocol", "Tick either 'CAN' or 'CANFD' before continuing.")
            return

        # Only pass real can.Bus()-level kwargs here.
        config = {
            "bitrate": nominal_bps,
            "fd": fd,
            "ignore_config": True,   # avoids the candle backend's strict kwarg type-casting
        }

        brs_enabled = False
        if fd and data_bps:           # "if the data bitrate is > 0 then bitrate_switch = True"
            config["data_bitrate"] = data_bps
            brs_enabled = True
            config["bitrate_switch"] = brs_enabled
        # If FD is enabled but no data bitrate was given, we deliberately don't
        # pass data_bitrate at all and leave the backend's own default.

        if self.ui.checkBox.isChecked():
            try:
                config["sample_point"] = parse_percent(self.ui.lineEdit_3.text(), "Sample Point")
            except ParseError as exc:
                QMessageBox.warning(self, "Invalid input", str(exc))
                return

        if fd and self.ui.checkBox_2.isChecked():
            try:
                config["data_sample_point"] = parse_percent(self.ui.lineEdit_4.text(), "Data Sample Point")
            except ParseError as exc:
                QMessageBox.warning(self, "Invalid input", str(exc))
                return

        self.can_config = config
        self.brs_enabled = brs_enabled
        self._set_connected_state(False)   # refreshes pushButton_2 (START) now that can_config is set
        self.statusBar().showMessage(f"Configuration saved: {config}  -- click START to connect.")

    # --------------------------------------------------------------- START/STOP
    def on_start_clicked(self):
        if self.bus is not None:
            return
        if self.can_config is None:
            QMessageBox.warning(self, "Not configured", "Click DONE to set up the bus configuration first.")
            return

        try:
            self.bus = can.Bus(interface="candle", channel=DEFAULT_CHANNEL, **self.can_config)
        except Exception as exc:  # noqa: BLE001 - report any backend error to the user
            QMessageBox.critical(self, "Failed to open bus", f"Could not open the CANable device:\n{exc}")
            self.bus = None
            return

        self._log_start_time = time.time()   # t=0 reference for trace timestamps, CANoe/CANalyzer-style

        from can_worker import CanReceiverThread
        self.rx_thread = CanReceiverThread(self.bus)
        self.rx_thread.frame_received.connect(self.on_frame_received)
        self.rx_thread.error_occurred.connect(self.on_bus_error)
        self.rx_thread.start()

        self._set_connected_state(True)
        self.statusBar().showMessage("Bus connected and receiving.")

    def on_stop_clicked(self):
        self._teardown_bus()
        self.statusBar().showMessage("Bus stopped.")

    def _teardown_bus(self):
        if self.rx_thread is not None:
            self.rx_thread.frame_received.disconnect(self.on_frame_received)
            self.rx_thread.error_occurred.disconnect(self.on_bus_error)
            self.rx_thread.stop()
            self.rx_thread = None

        for task, _period in self.cyclic_tasks.values():
            try:
                task.stop()
            except Exception:
                pass
        self.cyclic_tasks.clear()
        self._update_cyclic_button_label()

        if self.bus is not None:
            try:
                self.bus.shutdown()
            except Exception:
                pass
            self.bus = None

        self._set_connected_state(False)

    def _set_connected_state(self, connected):
        self.ui.groupBox.setEnabled(not connected)         # lock config fields while running
        self.ui.pushButton_2.setEnabled((not connected) and self.can_config is not None)
        self.ui.pushButton_3.setEnabled(connected)
        self.ui.pushButton_4.setEnabled(connected)
        self.ui.pushButton_5.setEnabled(connected)

    @Slot(str)
    def on_bus_error(self, message):
        QMessageBox.warning(self, "Bus error", f"The CAN bus reported an error and will be stopped:\n{message}")
        self._teardown_bus()

    # ------------------------------------------------------------- Receive window
    @Slot(object)
    def on_frame_received(self, msg: can.Message):
        line = self._format_frame(msg, direction="RX")
        self._append_log_line(line)

    def _format_frame(self, msg: can.Message, direction: str) -> str:
        """Format one CAN frame as a single trace-log line: a running
        timestamp (seconds, microsecond resolution) elapsed since the bus
        was started, then ID, flags, DLC, and data bytes.
        """
        if self._log_start_time is None:
            self._log_start_time = time.time()

        # Prefer the timestamp the backend attached to the message itself.
        if msg.timestamp and msg.timestamp > _EPOCH_SANITY_THRESHOLD:
            elapsed = msg.timestamp - self._log_start_time
        else:
            elapsed = time.time() - self._log_start_time

        id_width = 6 if msg.is_extended_id else 3
        flags = "FD" if msg.is_fd else "CAN"
        # if msg.is_fd and getattr(msg, "bitrate_switch", False):
        #     flags += "+BRS"
        return (
            f"{elapsed:10.6f}  "
            f"ID=0x{msg.arbitration_id:0{id_width}X}  {flags}  "
            f"DataLength={msg.dlc}  DATA={format_data(msg.data)}"
        )

    def _append_log_line(self, line: str):
        self.frame_log.append(line)
        with self._can_pending_lock:
            self._can_pending_lines.append(line)

    def _flush_can_view(self):
        """Periodic (every VIEW_REFRESH_INTERVAL_MS) bulk update of the CAN
        receive QListView from whatever arrived since the last tick.
        """
        with self._can_pending_lock:
            if not self._can_pending_lines:
                return
            pending = self._can_pending_lines
            self._can_pending_lines = []

        was_at_bottom = self._listview_at_bottom()

        for line in pending:
            self.receive_model.appendRow(QStandardItem(line))

        # Cheap incremental trim instead of rebuilding the whole model.
        overflow = self.receive_model.rowCount() - MAX_LOG_LINES
        if overflow > 0:
            self.receive_model.removeRows(0, overflow)

        if was_at_bottom:
            self.ui.listView.scrollToBottom()

    def _listview_at_bottom(self) -> bool:
        """True if the receive QListView's scrollbar is already at (or very
        near) the bottom -- used so a refresh doesn't yank the view back
        down if the person has scrolled up to inspect older frames."""
        bar = self.ui.listView.verticalScrollBar()
        if bar is None:
            return True
        return bar.value() >= bar.maximum() - 2

    def on_clear_receive(self):
        self.receive_model.removeRows(0, self.receive_model.rowCount())
        self.frame_log.clear()
        with self._can_pending_lock:
            self._can_pending_lines.clear()
        self.statusBar().showMessage("Receive window cleared.")

    def on_save_logs(self):
        path, _filter = QFileDialog.getSaveFileName(
            self, "Save Log", "canable_log.txt", "Text Files (*.txt);;Log Files (*.log);;All Files (*)"
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(self.frame_log))
        except OSError as exc:
            QMessageBox.critical(self, "Save failed", f"Could not write log file:\n{exc}")
            return
        self.statusBar().showMessage(f"Log saved to {path}")

    def on_show_recent(self, count=50):
        recent = list(self.frame_log)[-count:]
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Last {len(recent)} Frames")
        dialog.resize(640, 420)
        layout = QVBoxLayout(dialog)
        text = QPlainTextEdit("\n".join(recent))
        text.setReadOnly(True)
        layout.addWidget(text)
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        dialog.exec()

    # ------------------------------------------------------------- Transmit table
    def _add_transmit_row(self, msg_id="100", ext=False, fd=False, data="00 00 00 00 00 00 00 00"):
        table = self.ui.tableWidget_transmit
        row = table.rowCount()
        self._updating_table = True
        table.insertRow(row)

        id_item = QTableWidgetItem(msg_id)
        id_item.setData(Qt.UserRole, self._row_id_counter)
        self._row_id_counter += 1
        table.setItem(row, 0, id_item)

        table.setCellWidget(row, 1, _checkbox_cell(ext))
        table.setCellWidget(row, 2, _checkbox_cell(fd))

        dlc_item = QTableWidgetItem("")
        dlc_item.setFlags(dlc_item.flags() & ~Qt.ItemIsEditable)  # DLC is derived from Data, not typed directly
        table.setItem(row, 3, dlc_item)

        table.setItem(row, 4, QTableWidgetItem(data))
        self._updating_table = False
        self._refresh_dlc(row)
        table.selectRow(row)

    def _refresh_dlc(self, row: int):
        """Recompute the read-only DLC cell from the row's Data field."""
        table = self.ui.tableWidget_transmit
        data_item = table.item(row, 4)
        dlc_item = table.item(row, 3)
        if data_item is None or dlc_item is None:
            return
        self._updating_table = True
        try:
            data_bytes = parse_data_bytes(data_item.text())
            dlc_item.setText(str(len(data_bytes)))
            dlc_item.setForeground(QColor("black"))
        except ParseError:
            dlc_item.setText("ERR")
            dlc_item.setForeground(QColor("red"))
        self._updating_table = False

    def _on_transmit_item_changed(self, item: QTableWidgetItem):
        if self._updating_table:
            return
        if item.column() == 4:  # Data column edited -> recompute DLC
            self._refresh_dlc(item.row())

    def on_remove_row(self):
        table = self.ui.tableWidget_transmit
        row = table.currentRow()
        if row < 0:
            row = table.rowCount() - 1
        if row < 0:
            return
        row_id = table.item(row, 0).data(Qt.UserRole)
        if row_id in self.cyclic_tasks:
            task, _ = self.cyclic_tasks.pop(row_id)
            try:
                task.stop()
            except Exception:
                pass
        table.removeRow(row)
        self._update_cyclic_button_label()

    def _build_message_from_row(self, row: int) -> can.Message:
        table = self.ui.tableWidget_transmit

        arbitration_id = parse_can_id(table.item(row, 0).text())

        ext_widget = table.cellWidget(row, 1)
        fd_widget = table.cellWidget(row, 2)
        is_extended = ext_widget.checkbox.isChecked()
        is_fd = fd_widget.checkbox.isChecked()

        if is_fd and self.can_config is not None and not self.can_config.get("fd"):
            raise ParseError(
                "This row has 'CAN FD' ticked, but the bus was started in classic CAN "
                "mode. Tick 'CANFD' in Bus Configuration (and restart the bus) first."
            )

        data_bytes = parse_data_bytes(table.item(row, 4).text())
        if not is_valid_length(len(data_bytes), fd=is_fd):
            valid = "0-8" if not is_fd else "0-8, 12, 16, 20, 24, 32, 48, 64"
            raise ParseError(
                f"{len(data_bytes)} data bytes isn't a valid {'CAN FD' if is_fd else 'classic CAN'} "
                f"frame length (valid lengths: {valid})."
            )

        # BRS (bitrate switch) only makes sense on an FD frame, and only if the
        # bus itself was configured with a distinct data-phase bitrate.
        # NOTE: left unset on the can.Message below -- passing
        # bitrate_switch explicitly here broke FD sends entirely (confirmed
        # against this exact candle/candle_api backend on the CANableView
        # project), so the backend's own default is used instead.
        bitrate_switch = is_fd and self.brs_enabled

        return can.Message(
            arbitration_id=arbitration_id,
            data=data_bytes,
            is_fd=is_fd,
            is_extended_id=is_extended,
            # bitrate_switch=bitrate_switch,
        )

    def _selected_transmit_row(self):
        table = self.ui.tableWidget_transmit
        row = table.currentRow()
        if row < 0 and table.rowCount() > 0:
            row = 0
        return row

    def on_transmit_single(self):
        if self.bus is None:
            QMessageBox.warning(self, "Not connected", "Click START first to open the bus.")
            return
        row = self._selected_transmit_row()
        if row < 0:
            QMessageBox.warning(self, "No message", "Add a row to the Transmit table first.")
            return
        try:
            msg = self._build_message_from_row(row)
            self.bus.send(msg)
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid message", f"Could not build the CAN message:\n{exc}")
            return
        except can.CanError as exc:
            QMessageBox.critical(self, "Send failed", f"The bus rejected the frame:\n{exc}")
            return
        # NOTE: deliberately not logging the TX frame manually here -- the
        # candle/candle_api backend echoes our own transmitted frame back
        # through bus.recv(), so CanReceiverThread picks it up and logs it
        # via the normal RX path. Logging it manually here AND relying on
        # the echo was producing duplicate lines in the receive window.
        # msg.timestamp = time.time()
        # self._append_log_line(self._format_frame(msg, direction="TX"))

    def on_toggle_cyclic(self):
        if self.bus is None:
            QMessageBox.warning(self, "Not connected", "Click START first to open the bus.")
            return
        row = self._selected_transmit_row()
        if row < 0:
            QMessageBox.warning(self, "No message", "Add a row to the Transmit table first.")
            return

        table = self.ui.tableWidget_transmit
        row_id = table.item(row, 0).data(Qt.UserRole)

        if row_id in self.cyclic_tasks:
            task, _period = self.cyclic_tasks.pop(row_id)
            try:
                task.stop()
            except Exception:
                pass
            table.item(row, 0).setBackground(QBrush())
            self._update_cyclic_button_label()
            self.statusBar().showMessage("Cyclic message disabled for selected row.")
            return

        period_ms, ok = QInputDialog.getDouble(
            self, "Cyclic period", "Send period (ms):", DEFAULT_CYCLIC_PERIOD_MS, 1.0, 60000.0, 1
        )
        if not ok:
            return

        try:
            msg = self._build_message_from_row(row)
            task = self.bus.send_periodic(msg, period_ms / 1000.0)
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid message", f"Could not build the CAN message:\n{exc}")
            return
        except can.CanError as exc:
            QMessageBox.critical(self, "Send failed", f"Could not start cyclic send:\n{exc}")
            return

        self.cyclic_tasks[row_id] = (task, period_ms)
        table.item(row, 0).setBackground(QColor("#c8f7c5"))
        self._update_cyclic_button_label()
        self.statusBar().showMessage(f"Cyclic message enabled every {period_ms:.0f} ms.")

    def _update_cyclic_button_label(self, *_args):
        row = self._selected_transmit_row()
        active = False
        if row >= 0:
            table = self.ui.tableWidget_transmit
            row_id = table.item(row, 0).data(Qt.UserRole)
            active = row_id in self.cyclic_tasks
        self.ui.pushButton_5.setText("Disable Cyclic Message" if active else "Enable Cyclic Message")

    # =====================================================================
    # TAB 2: UART
    # =====================================================================

    def _refresh_uart_ports(self, which: str):
        """Re-populate either the read or the write port combo box.

        Keeps the previously-selected device selected (by device name) if
        it's still present in the new port list, so hitting 'Refresh Ports'
        doesn't silently reset your choice if nothing actually changed.
        """
        combo = self.ui.comboBox_uartReadPort if which == "read" else self.ui.comboBox_uartWritePort
        previous = combo.currentText()

        combo.blockSignals(True)
        combo.clear()
        ports = serial.tools.list_ports.comports()
        for p in ports:
            # Show "COM5 - USB Serial Device" style entries; the actual port
            # path used to open the device is stored as the item's data so
            # we don't have to re-parse the label later.
            label = f"{p.device}" + (f" - {p.description}" if p.description else "")
            combo.addItem(label, p.device)
        combo.blockSignals(False)

        if previous:
            idx = combo.findText(previous)
            if idx >= 0:
                combo.setCurrentIndex(idx)

        if combo.count() == 0:
            self.statusBar().showMessage("No serial ports found. Plug in the device and click 'Refresh Ports'.")

    def _selected_port_device(self, combo) -> str:
        """Return the actual device path (e.g. 'COM5' / '/dev/ttyACM0') for a port combo box."""
        idx = combo.currentIndex()
        if idx >= 0:
            data = combo.itemData(idx)
            if data:
                return data
        # Fall back to whatever text is there (covers the case where the
        # user typed something directly, or the list was empty).
        return combo.currentText().strip()

    # ------------------------------------------------------------- Read port
    def on_uart_read_open_clicked(self):
        """Acts as both 'Open' (first time) and 'New Settings' (apply changes):
        always tears down any existing read thread first, then opens fresh
        with whatever port/baud are currently selected in the dropdowns.
        """
        port = self._selected_port_device(self.ui.comboBox_uartReadPort)
        if not port:
            QMessageBox.warning(self, "No port selected", "Choose a Read port first (or click 'Refresh Ports').")
            return

        try:
            baudrate = int(self.ui.comboBox_uartReadBaud.currentText().strip())
        except ValueError:
            QMessageBox.warning(self, "Invalid baudrate", "Baudrate must be a whole number, e.g. 115200.")
            return

        self._teardown_uart_read()

        from uart_worker import UartReadThread
        self.uart_read_thread = UartReadThread(port, baudrate)
        self.uart_read_thread.line_received.connect(self.on_uart_line_received)
        self.uart_read_thread.error_occurred.connect(self.on_uart_read_error)
        self.uart_read_thread.start()

        self._set_uart_read_connected_state(True)
        self.statusBar().showMessage(f"UART read port {port} opened at {baudrate} baud.")

    def _teardown_uart_read(self):
        if self.uart_read_thread is not None:
            self.uart_read_thread.line_received.disconnect(self.on_uart_line_received)
            self.uart_read_thread.error_occurred.disconnect(self.on_uart_read_error)
            self.uart_read_thread.stop()
            self.uart_read_thread = None
        self._set_uart_read_connected_state(False)

    def _set_uart_read_connected_state(self, connected: bool):
        # Port/baud selection stays editable even while connected, since
        # 'New Settings' is meant to be clickable again to apply a change --
        # it just tears down and reopens under the hood.
        self.ui.pushButton_uartReadOpen.setText("New Settings / Apply" if connected else "New Settings / Open")

    @Slot(str)
    def on_uart_line_received(self, line: str):
        # Same buffering strategy as the CAN side (_append_log_line): record
        # it cheaply now, let _flush_uart_view do the actual widget update
        # on the next timer tick so a fast stream of UART lines can't back
        # up the event loop.
        self.uart_log.append(line)
        self._uart_pending_lines.append(line)

    def _flush_uart_view(self):
        """Periodic (every VIEW_REFRESH_INTERVAL_MS) bulk update of the UART
        read-log QPlainTextEdit from whatever arrived since the last tick.
        """
        if not self._uart_pending_lines:
            return

        pending = self._uart_pending_lines
        self._uart_pending_lines = []

        edit = self.ui.plainTextEdit_uartLog
        was_at_bottom = self._plaintextedit_at_bottom(edit)
        current_blocks = edit.blockCount()

        if current_blocks + len(pending) <= DISPLAY_MAX_LINES:
            # Still under the cap: cheap path, just append the new lines.
            edit.appendPlainText("\n".join(pending))
        else:
            # At/over the cap- one bulk rewrite from the deque's tail
            # (already exactly the most recent SAVE_LOG_MAX_LINES entries)
            # instead of relying on setMaximumBlockCount to silently trim
            # one block at a time on every appendPlainText call.
            edit.setPlainText("\n".join(self.uart_log))

        if was_at_bottom:
            edit.verticalScrollBar().setValue(edit.verticalScrollBar().maximum())

    def _plaintextedit_at_bottom(self, edit) -> bool:
        """True if the given QPlainTextEdit's scrollbar is already at (or
        very near) the bottom -- so a refresh doesn't yank the view back
        down if the person has scrolled up to read older lines."""
        bar = edit.verticalScrollBar()
        if bar is None:
            return True
        return bar.value() >= bar.maximum() - 2

    @Slot(str)
    def on_uart_read_error(self, message: str):
        QMessageBox.warning(self, "UART read error", message)
        self._teardown_uart_read()

    def on_uart_clear_log(self):
        self.ui.plainTextEdit_uartLog.clear()
        self.uart_log.clear()
        self._uart_pending_lines.clear()
        self.statusBar().showMessage("UART log cleared.")

    def on_uart_save_logs(self):
        path, _filter = QFileDialog.getSaveFileName(
            self, "Save UART Log", "uart_log.txt", "Text Files (*.txt);;Log Files (*.log);;All Files (*)"
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(self.uart_log))
        except OSError as exc:
            QMessageBox.critical(self, "Save failed", f"Could not write log file:\n{exc}")
            return
        self.statusBar().showMessage(f"UART log saved to {path}")

    # ------------------------------------------------------------- Write port
    def on_uart_write_open_clicked(self):
        if self.uart_write_thread is not None:
            # Treat a second click as "close" so the same button can toggle,
            # mirroring how Tab 1's START/STOP pair works but in one button.
            self._teardown_uart_write()
            self.statusBar().showMessage("UART write port closed.")
            return

        port = self._selected_port_device(self.ui.comboBox_uartWritePort)
        if not port:
            QMessageBox.warning(self, "No port selected", "Choose a Write port first (or click 'Refresh Ports').")
            return

        try:
            baudrate = int(self.ui.comboBox_uartWriteBaud.currentText().strip())
        except ValueError:
            QMessageBox.warning(self, "Invalid baudrate", "Baudrate must be a whole number, e.g. 115200.")
            return

        from uart_worker import UartWriteThread
        self.uart_write_thread = UartWriteThread(port, baudrate)
        self.uart_write_thread.tx_sent.connect(self.on_uart_tx_sent)
        self.uart_write_thread.ack_received.connect(self.on_uart_ack_received)
        self.uart_write_thread.ack_timeout.connect(self.on_uart_ack_timeout)
        self.uart_write_thread.error_occurred.connect(self.on_uart_write_error)
        self.uart_write_thread.start()

        self._set_uart_write_connected_state(True)
        self.statusBar().showMessage(f"UART write port {port} opened at {baudrate} baud.")

    def _teardown_uart_write(self):
        if self.uart_write_thread is not None:
            self.uart_write_thread.tx_sent.disconnect(self.on_uart_tx_sent)
            self.uart_write_thread.ack_received.disconnect(self.on_uart_ack_received)
            self.uart_write_thread.ack_timeout.disconnect(self.on_uart_ack_timeout)
            self.uart_write_thread.error_occurred.disconnect(self.on_uart_write_error)
            self.uart_write_thread.stop()
            self.uart_write_thread = None
        self._set_uart_write_connected_state(False)

    def _set_uart_write_connected_state(self, connected: bool):
        self.ui.pushButton_uartWriteOpen.setText("Close" if connected else "Open")
        self.ui.pushButton_uartSend.setEnabled(connected)
        # self.ui.pushButton_uartSend2.setEnabled(connected)

    def on_uart_send_raw_command(self, source_line_edit=None):
        """Send whatever hex is in source_line_edit (one of the two independent
        Write-tab line edits). Both Send buttons / Enter-key handlers route
        through here so there's a single place that owns hex parsing and
        queuing onto the write thread.
        """
        if source_line_edit is None:
            source_line_edit = self.ui.lineEdit_uartHexCommand

        if self.uart_write_thread is None:
            QMessageBox.warning(self, "Not connected", "Click 'Open' on the Write Port first.")
            return

        raw_text = source_line_edit.text().strip()
        if not raw_text:
            self.statusBar().showMessage("Raw command is empty.")
            return

        try:
            # Accept formats like: "09 CC DD 01 00  00 7A" (spaces optional/ignored)
            packet = bytes.fromhex(raw_text)
        except ValueError:
            QMessageBox.warning(self, "Invalid hex", "Could not parse that as hex bytes (e.g. '09 CC DD 01').")
            return

        self.uart_write_thread.enqueue_write(packet)
        source_line_edit.clear()

    @Slot(str)
    def on_uart_tx_sent(self, tx_hex: str):
        self._append_uart_ack_line(f"TX -> {tx_hex}")

    @Slot(str, str)
    def on_uart_ack_received(self, ack_hex: str, ack_ascii: str):
        self._append_uart_ack_line(f"RX <- HEX   : {ack_hex}")
        if ack_ascii.strip():
            self._append_uart_ack_line(f"RX <- ASCII : {ack_ascii}")

    @Slot(str)
    def on_uart_ack_timeout(self, tx_hex: str):
        self._append_uart_ack_line(f"RX <- <NO RESPONSE> (for {tx_hex})")

    def _append_uart_ack_line(self, line: str):
        self.ui.textBrowser_uartAck.appendPlainText(line)

    @Slot(str)
    def on_uart_write_error(self, message: str):
        QMessageBox.warning(self, "UART write error", message)
        self._teardown_uart_write()

    # ------------------------------------------------------- Saved UART commands
    def _load_saved_commands(self):
        """Load the shared saved-commands list from SAVED_COMMANDS_PATH, if
        present. Any problem (missing file, corrupt JSON, wrong shape)
        just leaves the list empty rather than crashing the app on launch.
        """
        if not SAVED_COMMANDS_PATH.exists():
            self.uart_saved_commands = []
            return
        try:
            with open(SAVED_COMMANDS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                self.uart_saved_commands = [str(item) for item in data if str(item).strip()]
            else:
                self.uart_saved_commands = []
        except (OSError, json.JSONDecodeError, ValueError):
            self.uart_saved_commands = []

    def _write_saved_commands(self):
        """Persist self.uart_saved_commands to SAVED_COMMANDS_PATH."""
        try:
            with open(SAVED_COMMANDS_PATH, "w", encoding="utf-8") as f:
                json.dump(self.uart_saved_commands, f, indent=2)
        except OSError as exc:
            QMessageBox.warning(
                self, "Could not save command",
                f"The command was added for this session, but saving to disk failed:\n{exc}"
            )

    def _refresh_saved_commands_combo(self, combo):
        """Repopulate a single saved-commands combo box from
        self.uart_saved_commands, preserving its current selection by text
        where possible (mirrors _refresh_uart_ports's approach).
        """
        previous = combo.currentText()

        combo.blockSignals(True)
        combo.clear()
        combo.addItem(SAVED_COMMANDS_PLACEHOLDER)
        for cmd in self.uart_saved_commands:
            combo.addItem(cmd)
        combo.blockSignals(False)

        if previous and previous != SAVED_COMMANDS_PLACEHOLDER:
            idx = combo.findText(previous)
            combo.setCurrentIndex(idx if idx >= 0 else 0)
        else:
            combo.setCurrentIndex(0)

    def on_uart_save_cmd_clicked(self, source_line_edit):
        """Save Cmd: append whatever's currently typed in source_line_edit to
        the shared saved-commands list (validated + de-duplicated), persist
        it to disk, and refresh both dropdowns so either slot can reuse it.
        """
        raw_text = source_line_edit.text().strip()
        if not raw_text:
            self.statusBar().showMessage("Nothing to save -- type a hex command first.")
            return

        try:
            # Validate it's actually parseable hex before saving it, same
            # rule the Send path enforces, so the dropdown never fills up
            # with commands that would just fail later anyway.
            bytes.fromhex(raw_text)
        except ValueError:
            QMessageBox.warning(self, "Invalid hex", "Could not parse that as hex bytes (e.g. '09 CC DD 01').")
            return

        # Normalize whitespace so trivially-different spacing of the same
        # bytes doesn't create duplicate entries.
        normalized = " ".join(raw_text.split())

        if normalized in self.uart_saved_commands:
            self.statusBar().showMessage("That command is already saved.")
            return

        if len(self.uart_saved_commands) >= MAX_SAVED_COMMANDS:
            QMessageBox.warning(
                self, "Saved list full",
                f"You've reached the limit of {MAX_SAVED_COMMANDS} saved commands. "
                f"Edit uart_saved_commands.json directly to remove old ones."
            )
            return

        self.uart_saved_commands.append(normalized)
        self._write_saved_commands()

        self._refresh_saved_commands_combo(self.ui.comboBox_uartSavedCmds1)
        # self._refresh_saved_commands_combo(self.ui.comboBox_uartSavedCmds2)
        self.statusBar().showMessage(f"Saved command: {normalized}")

    def on_saved_cmd_selected(self, index, combo, target_line_edit):
        """A Saved Commands dropdown entry was picked: fill the matching
        row's hex line edit (does NOT send automatically -- the person can
        still edit before clicking Send).
        """
        if index <= 0:   # index 0 is the placeholder row, ignore it
            return
        target_line_edit.setText(combo.itemText(index))

    # ------------------------------------------------------------------- shutdown
    def closeEvent(self, event):
        self._can_view_timer.stop()
        self._uart_view_timer.stop()
        self._teardown_bus()
        self._teardown_uart_read()
        self._teardown_uart_write()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)

    # Taskbar/Alt-Tab icon for the application as a whole (in addition to
    # the per-window icon set in MainWindow.__init__). Setting it at the
    # QApplication level too ensures Windows picks it up consistently for
    # the taskbar grouping icon, not just the window decoration.
    if APP_ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(APP_ICON_PATH)))

    window = MainWindow()
    apply_theme(app, window)
    window.showMaximized()   # always open maximized, per request
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
