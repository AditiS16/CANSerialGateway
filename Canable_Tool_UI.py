# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'Canable_Tool_UI.ui'
##
## Originally created by: Qt User Interface Compiler version 6.10.0
################################################################################

from PySide6.QtCore import (QCoreApplication, QMetaObject)
from PySide6.QtGui import QAction, QActionGroup
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QGroupBox, QHeaderView,
    QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QListView, QMainWindow, QMenu, QMenuBar,
    QPlainTextEdit, QPushButton, QSizePolicy, QStatusBar, QTabWidget, QTableWidget, QWidget)


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1100, 720)   # restore size if the user un-maximizes
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")

        central_layout = QVBoxLayout(self.centralwidget)
        central_layout.setContentsMargins(0, 0, 0, 0)

        self.tabWidget = QTabWidget(self.centralwidget)
        self.tabWidget.setObjectName(u"tabWidget")
        central_layout.addWidget(self.tabWidget)

        self._setup_can_tab()
        self._setup_uart_tab()

        self.tabWidget.addTab(self.tab_can, "")
        self.tabWidget.addTab(self.tab_uart, "")

        MainWindow.setCentralWidget(self.centralwidget)

        self._setup_menubar(MainWindow)

        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    # ======================================================================
    # MENU BAR
    # ======================================================================
    def _setup_menubar(self, MainWindow):
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")

        self.menuView = QMenu(self.menubar)
        self.menuView.setObjectName(u"menuView")

        # Checkable, mutually-exclusive actions so the menu always reflects
        # (and can drive) which tab is currently showing.
        self.actionShowCanTab = QAction(MainWindow)
        self.actionShowCanTab.setObjectName(u"actionShowCanTab")
        self.actionShowCanTab.setCheckable(True)
        self.actionShowCanTab.setChecked(True)

        self.actionShowUartTab = QAction(MainWindow)
        self.actionShowUartTab.setObjectName(u"actionShowUartTab")
        self.actionShowUartTab.setCheckable(True)

        tab_action_group = QActionGroup(MainWindow)
        tab_action_group.setObjectName(u"tabActionGroup")
        tab_action_group.setExclusive(True)
        tab_action_group.addAction(self.actionShowCanTab)
        tab_action_group.addAction(self.actionShowUartTab)

        self.menuView.addAction(self.actionShowCanTab)
        self.menuView.addAction(self.actionShowUartTab)
        self.menubar.addAction(self.menuView.menuAction())

        MainWindow.setMenuBar(self.menubar)

    # ======================================================================
    # TAB 1: CAN / CAN-FD  (this is exactly what used to be on centralwidget)
    # ======================================================================
    def _setup_can_tab(self):
        self.tab_can = QWidget()
        self.tab_can.setObjectName(u"tab_can")

        root_layout = QHBoxLayout(self.tab_can)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(12)

        # ------------------------------------------------------------------
        # LEFT COLUMN: Bus Configuration + Bus Control
        # ------------------------------------------------------------------
        left_column = QVBoxLayout()
        left_column.setSpacing(12)

        # ---- Bus configuration group box ----
        self.groupBox = QGroupBox()
        self.groupBox.setObjectName(u"groupBox")
        self.groupBox.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        config_layout = QVBoxLayout(self.groupBox)
        config_layout.setSpacing(6)

        self.label_3 = QLabel(self.groupBox)
        self.label_3.setObjectName(u"label_3")
        config_layout.addWidget(self.label_3)

        self.lineEdit = QLineEdit(self.groupBox)
        self.lineEdit.setObjectName(u"lineEdit")
        config_layout.addWidget(self.lineEdit)

        self.label_4 = QLabel(self.groupBox)
        self.label_4.setObjectName(u"label_4")
        config_layout.addWidget(self.label_4)

        self.lineEdit_2 = QLineEdit(self.groupBox)
        self.lineEdit_2.setObjectName(u"lineEdit_2")
        config_layout.addWidget(self.lineEdit_2)

        self.checkBox = QCheckBox(self.groupBox)
        self.checkBox.setObjectName(u"checkBox")
        config_layout.addWidget(self.checkBox)

        self.lineEdit_3 = QLineEdit(self.groupBox)
        self.lineEdit_3.setObjectName(u"lineEdit_3")
        config_layout.addWidget(self.lineEdit_3)

        self.checkBox_2 = QCheckBox(self.groupBox)
        self.checkBox_2.setObjectName(u"checkBox_2")
        config_layout.addWidget(self.checkBox_2)

        self.lineEdit_4 = QLineEdit(self.groupBox)
        self.lineEdit_4.setObjectName(u"lineEdit_4")
        config_layout.addWidget(self.lineEdit_4)

        protocol_row = QHBoxLayout()
        self.checkBox_3 = QCheckBox(self.groupBox)
        self.checkBox_3.setObjectName(u"checkBox_3")
        protocol_row.addWidget(self.checkBox_3)
        self.checkBox_4 = QCheckBox(self.groupBox)
        self.checkBox_4.setObjectName(u"checkBox_4")
        protocol_row.addWidget(self.checkBox_4)
        protocol_row.addStretch()
        config_layout.addLayout(protocol_row)

        self.pushButton = QPushButton(self.groupBox)
        self.pushButton.setObjectName(u"pushButton")
        config_layout.addWidget(self.pushButton)

        left_column.addWidget(self.groupBox)

        # ---- Bus control group box ----
        self.groupBox_2 = QGroupBox()
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.groupBox_2.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        control_layout = QVBoxLayout(self.groupBox_2)
        control_layout.setSpacing(6)

        self.pushButton_2 = QPushButton(self.groupBox_2)
        self.pushButton_2.setObjectName(u"pushButton_2")
        control_layout.addWidget(self.pushButton_2)

        self.pushButton_3 = QPushButton(self.groupBox_2)
        self.pushButton_3.setObjectName(u"pushButton_3")
        control_layout.addWidget(self.pushButton_3)

        self.pushButton_4 = QPushButton(self.groupBox_2)
        self.pushButton_4.setObjectName(u"pushButton_4")
        control_layout.addWidget(self.pushButton_4)

        self.pushButton_5 = QPushButton(self.groupBox_2)
        self.pushButton_5.setObjectName(u"pushButton_5")
        control_layout.addWidget(self.pushButton_5)

        self.pushButton_8 = QPushButton(self.groupBox_2)
        self.pushButton_8.setObjectName(u"pushButton_8")
        control_layout.addWidget(self.pushButton_8)

        self.pushButton_6 = QPushButton(self.groupBox_2)
        self.pushButton_6.setObjectName(u"pushButton_6")
        control_layout.addWidget(self.pushButton_6)

        self.pushButton_7 = QPushButton(self.groupBox_2)
        self.pushButton_7.setObjectName(u"pushButton_7")
        control_layout.addWidget(self.pushButton_7)

        left_column.addWidget(self.groupBox_2)
        left_column.addStretch()   # keep both group boxes pinned to the top

        left_container = QWidget()
        left_container.setLayout(left_column)
        left_container.setMaximumWidth(260)
        root_layout.addWidget(left_container, 0)   # stretch factor 0: stays a fixed-ish width

        # ------------------------------------------------------------------
        # RIGHT COLUMN: Receive trace + Transmit table
        # ------------------------------------------------------------------
        right_column = QVBoxLayout()
        right_column.setSpacing(8)

        self.label = QLabel()
        self.label.setObjectName(u"label")
        right_column.addWidget(self.label)

        self.listView = QListView()
        self.listView.setObjectName(u"listView")
        right_column.addWidget(self.listView, 3)   # gets the lion's share of vertical space

        self.label_2 = QLabel()
        self.label_2.setObjectName(u"label_2")
        right_column.addWidget(self.label_2)

        transmit_row = QHBoxLayout()
        self.tableWidget_transmit = QTableWidget()
        self.tableWidget_transmit.setObjectName(u"tableWidget_transmit")
        self.tableWidget_transmit.setColumnCount(5)
        self.tableWidget_transmit.setHorizontalHeaderLabels([
            u"Message ID (hex)", u"Ext ID", u"CAN FD", u"DLC", u"Data (hex bytes)"
        ])
        self.tableWidget_transmit.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tableWidget_transmit.setSelectionMode(QAbstractItemView.SingleSelection)
        header = self.tableWidget_transmit.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Stretch)
        transmit_row.addWidget(self.tableWidget_transmit, 1)

        transmit_buttons = QVBoxLayout()
        self.pushButton_addRow = QPushButton()
        self.pushButton_addRow.setObjectName(u"pushButton_addRow")
        transmit_buttons.addWidget(self.pushButton_addRow)
        self.pushButton_removeRow = QPushButton()
        self.pushButton_removeRow.setObjectName(u"pushButton_removeRow")
        transmit_buttons.addWidget(self.pushButton_removeRow)
        transmit_buttons.addStretch()
        transmit_row.addLayout(transmit_buttons)

        right_column.addLayout(transmit_row, 2)

        root_layout.addLayout(right_column, 1)   # stretch factor 1: absorbs extra space

    # ======================================================================
    # TAB 2: UART  (Read group on top, Write group below)
    # ======================================================================
    def _setup_uart_tab(self):
        self.tab_uart = QWidget()
        self.tab_uart.setObjectName(u"tab_uart")

        uart_layout = QVBoxLayout(self.tab_uart)
        uart_layout.setContentsMargins(12, 12, 12, 12)
        uart_layout.setSpacing(12)

        # ------------------------------------------------------------------
        # READ group: port/baud selection, Open/New Settings, log view, Save
        # ------------------------------------------------------------------
        self.groupBox_uartRead = QGroupBox()
        self.groupBox_uartRead.setObjectName(u"groupBox_uartRead")
        read_layout = QVBoxLayout(self.groupBox_uartRead)
        read_layout.setSpacing(6)

        read_settings_row = QHBoxLayout()

        self.label_uartReadPort = QLabel(self.groupBox_uartRead)
        self.label_uartReadPort.setObjectName(u"label_uartReadPort")
        read_settings_row.addWidget(self.label_uartReadPort)

        self.comboBox_uartReadPort = QComboBox(self.groupBox_uartRead)
        self.comboBox_uartReadPort.setObjectName(u"comboBox_uartReadPort")
        self.comboBox_uartReadPort.setMinimumWidth(140)
        read_settings_row.addWidget(self.comboBox_uartReadPort)

        self.label_uartReadBaud = QLabel(self.groupBox_uartRead)
        self.label_uartReadBaud.setObjectName(u"label_uartReadBaud")
        read_settings_row.addWidget(self.label_uartReadBaud)

        self.comboBox_uartReadBaud = QComboBox(self.groupBox_uartRead)
        self.comboBox_uartReadBaud.setObjectName(u"comboBox_uartReadBaud")
        self.comboBox_uartReadBaud.setEditable(True)   # allow a custom baud, not just the presets
        self.comboBox_uartReadBaud.addItems(
            ["9600", "19200", "38400", "57600", "115200", "230400", "460800", "921600"]
        )
        self.comboBox_uartReadBaud.setCurrentText("115200")
        read_settings_row.addWidget(self.comboBox_uartReadBaud)

        self.pushButton_uartReadRefresh = QPushButton(self.groupBox_uartRead)
        self.pushButton_uartReadRefresh.setObjectName(u"pushButton_uartReadRefresh")
        read_settings_row.addWidget(self.pushButton_uartReadRefresh)

        read_settings_row.addStretch()

        self.pushButton_uartReadOpen = QPushButton(self.groupBox_uartRead)
        self.pushButton_uartReadOpen.setObjectName(u"pushButton_uartReadOpen")
        read_settings_row.addWidget(self.pushButton_uartReadOpen)

        read_layout.addLayout(read_settings_row)

        self.plainTextEdit_uartLog = QPlainTextEdit(self.groupBox_uartRead)
        self.plainTextEdit_uartLog.setObjectName(u"plainTextEdit_uartLog")
        self.plainTextEdit_uartLog.setReadOnly(True)
        # NOTE: deliberately no setMaximumBlockCount() here -- the cap is
        # enforced in canable_tool_app.py's _flush_uart_view(), which
        # rewrites this widget in one shot from self.uart_log (a
        # deque(maxlen=MAX_UART_LOG_LINES)) once the log is full, instead of
        # relying on Qt to silently trim one block at a time on every
        # appendPlainText() call.
        read_layout.addWidget(self.plainTextEdit_uartLog, 1)

        read_buttons_row = QHBoxLayout()
        read_buttons_row.addStretch()
        self.pushButton_uartClearLog = QPushButton(self.groupBox_uartRead)
        self.pushButton_uartClearLog.setObjectName(u"pushButton_uartClearLog")
        read_buttons_row.addWidget(self.pushButton_uartClearLog)
        self.pushButton_uartSaveLog = QPushButton(self.groupBox_uartRead)
        self.pushButton_uartSaveLog.setObjectName(u"pushButton_uartSaveLog")
        read_buttons_row.addWidget(self.pushButton_uartSaveLog)
        read_layout.addLayout(read_buttons_row)

        uart_layout.addWidget(self.groupBox_uartRead, 3)   # read pane gets most of the vertical space

        # ------------------------------------------------------------------
        # WRITE group: port/baud selection, Open, hex command + Send, ack browser
        # ------------------------------------------------------------------
        self.groupBox_uartWrite = QGroupBox()
        self.groupBox_uartWrite.setObjectName(u"groupBox_uartWrite")
        write_layout = QVBoxLayout(self.groupBox_uartWrite)
        write_layout.setSpacing(6)

        write_settings_row = QHBoxLayout()

        self.label_uartWritePort = QLabel(self.groupBox_uartWrite)
        self.label_uartWritePort.setObjectName(u"label_uartWritePort")
        write_settings_row.addWidget(self.label_uartWritePort)

        self.comboBox_uartWritePort = QComboBox(self.groupBox_uartWrite)
        self.comboBox_uartWritePort.setObjectName(u"comboBox_uartWritePort")
        self.comboBox_uartWritePort.setMinimumWidth(140)
        write_settings_row.addWidget(self.comboBox_uartWritePort)

        self.label_uartWriteBaud = QLabel(self.groupBox_uartWrite)
        self.label_uartWriteBaud.setObjectName(u"label_uartWriteBaud")
        write_settings_row.addWidget(self.label_uartWriteBaud)

        self.comboBox_uartWriteBaud = QComboBox(self.groupBox_uartWrite)
        self.comboBox_uartWriteBaud.setObjectName(u"comboBox_uartWriteBaud")
        self.comboBox_uartWriteBaud.setEditable(True)
        self.comboBox_uartWriteBaud.addItems(
            ["9600", "19200", "38400", "57600", "115200", "230400", "460800", "921600"]
        )
        self.comboBox_uartWriteBaud.setCurrentText("115200")
        write_settings_row.addWidget(self.comboBox_uartWriteBaud)

        self.pushButton_uartWriteRefresh = QPushButton(self.groupBox_uartWrite)
        self.pushButton_uartWriteRefresh.setObjectName(u"pushButton_uartWriteRefresh")
        write_settings_row.addWidget(self.pushButton_uartWriteRefresh)

        write_settings_row.addStretch()

        self.pushButton_uartWriteOpen = QPushButton(self.groupBox_uartWrite)
        self.pushButton_uartWriteOpen.setObjectName(u"pushButton_uartWriteOpen")
        write_settings_row.addWidget(self.pushButton_uartWriteOpen)

        write_layout.addLayout(write_settings_row)

        saved_cmds_row_1 = QHBoxLayout()
        self.label_uartSavedCmds1 = QLabel(self.groupBox_uartWrite)
        self.label_uartSavedCmds1.setObjectName(u"label_uartSavedCmds1")
        saved_cmds_row_1.addWidget(self.label_uartSavedCmds1)
        self.comboBox_uartSavedCmds1 = QComboBox(self.groupBox_uartWrite)
        self.comboBox_uartSavedCmds1.setObjectName(u"comboBox_uartSavedCmds1")
        self.comboBox_uartSavedCmds1.setMinimumWidth(220)
        saved_cmds_row_1.addWidget(self.comboBox_uartSavedCmds1, 1)
        write_layout.addLayout(saved_cmds_row_1)

        send_row_1 = QHBoxLayout()
        self.lineEdit_uartHexCommand = QLineEdit(self.groupBox_uartWrite)
        self.lineEdit_uartHexCommand.setObjectName(u"lineEdit_uartHexCommand")
        self.lineEdit_uartHexCommand.setMaximumWidth(180)
        send_row_1.addWidget(self.lineEdit_uartHexCommand)
        send_row_1.addStretch()
        self.pushButton_uartSaveCmd = QPushButton(self.groupBox_uartWrite)
        self.pushButton_uartSaveCmd.setObjectName(u"pushButton_uartSaveCmd")
        send_row_1.addWidget(self.pushButton_uartSaveCmd)
        self.pushButton_uartSend = QPushButton(self.groupBox_uartWrite)
        self.pushButton_uartSend.setObjectName(u"pushButton_uartSend")
        send_row_1.addWidget(self.pushButton_uartSend)
        write_layout.addLayout(send_row_1)

        # saved_cmds_row_2 = QHBoxLayout()
        # self.label_uartSavedCmds2 = QLabel(self.groupBox_uartWrite)
        # self.label_uartSavedCmds2.setObjectName(u"label_uartSavedCmds2")
        # saved_cmds_row_2.addWidget(self.label_uartSavedCmds2)
        # self.comboBox_uartSavedCmds2 = QComboBox(self.groupBox_uartWrite)
        # self.comboBox_uartSavedCmds2.setObjectName(u"comboBox_uartSavedCmds2")
        # self.comboBox_uartSavedCmds2.setMinimumWidth(220)
        # saved_cmds_row_2.addWidget(self.comboBox_uartSavedCmds2, 1)
        # write_layout.addLayout(saved_cmds_row_2)

        # send_row_2 = QHBoxLayout()
        # self.lineEdit_uartHexCommand2 = QLineEdit(self.groupBox_uartWrite)
        # self.lineEdit_uartHexCommand2.setObjectName(u"lineEdit_uartHexCommand2")
        # self.lineEdit_uartHexCommand2.setMaximumWidth(180)
        # send_row_2.addWidget(self.lineEdit_uartHexCommand2)
        # send_row_2.addStretch()
        # self.pushButton_uartSaveCmd2 = QPushButton(self.groupBox_uartWrite)
        # self.pushButton_uartSaveCmd2.setObjectName(u"pushButton_uartSaveCmd2")
        # send_row_2.addWidget(self.pushButton_uartSaveCmd2)
        # self.pushButton_uartSend2 = QPushButton(self.groupBox_uartWrite)
        # self.pushButton_uartSend2.setObjectName(u"pushButton_uartSend2")
        # send_row_2.addWidget(self.pushButton_uartSend2)
        # write_layout.addLayout(send_row_2)

        self.textBrowser_uartAck = QPlainTextEdit(self.groupBox_uartWrite)
        self.textBrowser_uartAck.setObjectName(u"textBrowser_uartAck")
        self.textBrowser_uartAck.setReadOnly(True)
        self.textBrowser_uartAck.setMaximumBlockCount(5000)
        write_layout.addWidget(self.textBrowser_uartAck, 1)

        uart_layout.addWidget(self.groupBox_uartWrite, 2)

    # retranslateUi
    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"CANSerial Gateway", None))

        # ---- Tab 1: CAN ----
        self.tabWidget.setTabText(0, QCoreApplication.translate("MainWindow", u"CAN / CAN-FD", None))
        self.groupBox.setTitle(QCoreApplication.translate("MainWindow", u"Bus Configuration", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"Nominal Bitrate (kbit/s)", None))
        self.label_4.setText(QCoreApplication.translate("MainWindow", u"Data Bitrate (kbit/s)", None))
        self.checkBox.setText(QCoreApplication.translate("MainWindow", u"Sample Point", None))
        self.checkBox_2.setText(QCoreApplication.translate("MainWindow", u"Data Sample Point", None))
        self.checkBox_3.setText(QCoreApplication.translate("MainWindow", u"CAN", None))
        self.checkBox_4.setText(QCoreApplication.translate("MainWindow", u"CANFD", None))
        self.pushButton.setText(QCoreApplication.translate("MainWindow", u"DONE", None))
        self.groupBox_2.setTitle(QCoreApplication.translate("MainWindow", u"Bus Control", None))
        self.pushButton_2.setText(QCoreApplication.translate("MainWindow", u"START", None))
        self.pushButton_3.setText(QCoreApplication.translate("MainWindow", u"STOP", None))
        self.pushButton_4.setText(QCoreApplication.translate("MainWindow", u"Transmit Single Message", None))
        self.pushButton_5.setText(QCoreApplication.translate("MainWindow", u"Enable Cyclic Message", None))
        self.pushButton_6.setText(QCoreApplication.translate("MainWindow", u"Clear Receive Window", None))
        self.pushButton_7.setText(QCoreApplication.translate("MainWindow", u"Save Logs Window", None))
        self.pushButton_8.setText(QCoreApplication.translate("MainWindow", u"Show Recent Frames", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Receive", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"Transmit", None))
        self.pushButton_addRow.setText(QCoreApplication.translate("MainWindow", u"+ Row", None))
        self.pushButton_removeRow.setText(QCoreApplication.translate("MainWindow", u"- Row", None))

        # ---- Tab 2: UART ----
        self.tabWidget.setTabText(1, QCoreApplication.translate("MainWindow", u"UART", None))
        self.groupBox_uartRead.setTitle(QCoreApplication.translate("MainWindow", u"Read Port", None))
        self.label_uartReadPort.setText(QCoreApplication.translate("MainWindow", u"Port", None))
        self.label_uartReadBaud.setText(QCoreApplication.translate("MainWindow", u"Baudrate", None))
        self.pushButton_uartReadRefresh.setText(QCoreApplication.translate("MainWindow", u"Refresh Ports", None))
        self.pushButton_uartReadOpen.setText(QCoreApplication.translate("MainWindow", u"New Settings / Open", None))
        self.pushButton_uartClearLog.setText(QCoreApplication.translate("MainWindow", u"Clear Log", None))
        self.pushButton_uartSaveLog.setText(QCoreApplication.translate("MainWindow", u"Save Logs", None))

        self.groupBox_uartWrite.setTitle(QCoreApplication.translate("MainWindow", u"Write Port", None))
        self.label_uartWritePort.setText(QCoreApplication.translate("MainWindow", u"Port", None))
        self.label_uartWriteBaud.setText(QCoreApplication.translate("MainWindow", u"Baudrate", None))
        self.pushButton_uartWriteRefresh.setText(QCoreApplication.translate("MainWindow", u"Refresh Ports", None))
        self.pushButton_uartWriteOpen.setText(QCoreApplication.translate("MainWindow", u"Open", None))
        self.label_uartSavedCmds1.setText(QCoreApplication.translate("MainWindow", u"Saved Commands:", None))
        self.lineEdit_uartHexCommand.setPlaceholderText(
            QCoreApplication.translate("MainWindow", u"Hex command, e.g. 09 CC DD 01 00 00 7A", None)
        )
        self.pushButton_uartSaveCmd.setText(QCoreApplication.translate("MainWindow", u"Save Cmd", None))
        self.pushButton_uartSend.setText(QCoreApplication.translate("MainWindow", u"Send", None))
        # self.label_uartSavedCmds2.setText(QCoreApplication.translate("MainWindow", u"Saved Commands:", None))
        # self.lineEdit_uartHexCommand2.setPlaceholderText(
        #     QCoreApplication.translate("MainWindow", u"Hex command, e.g. 09 CC DD 01 00 00 7A", None)
        # )
        # self.pushButton_uartSaveCmd2.setText(QCoreApplication.translate("MainWindow", u"Save Cmd", None))
        # self.pushButton_uartSend2.setText(QCoreApplication.translate("MainWindow", u"Send", None))

        # ---- Menu bar ----
        # self.menuView.setTitle(QCoreApplication.translate("MainWindow", u"View", None))
        self.actionShowCanTab.setText(QCoreApplication.translate("MainWindow", u"Show CAN Tab", None))
        self.actionShowUartTab.setText(QCoreApplication.translate("MainWindow", u"Show UART Tab", None))
    # retranslateUi
