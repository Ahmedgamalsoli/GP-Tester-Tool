import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, 
                             QHBoxLayout, QVBoxLayout, QGridLayout, QLabel,
                             QDialog, QLineEdit, QGroupBox, QRadioButton,
                             QDialogButtonBox,QScrollArea,QSizePolicy,QFormLayout,
                             QTextEdit,QCheckBox,QComboBox,QProgressBar,QFileDialog,QButtonGroup)
from PyQt5.QtCore import Qt, QPoint, QEvent, QRegExp, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QIntValidator, QMouseEvent, QRegExpValidator
import struct
from binascii import hexlify, unhexlify
import socket  # For socket communication
import threading

#Our File Imports
from RoutineControl import RoutineControlHandler  # Replace with your actual module
from SecurityAccess import SecurityAccessHandler  # Import your security handler
from DiagnosticSessionControl import SessionControlHandler  # Replace with actual import
from RequestDownload import RequestDownlaodHandler  # Replace with actual import
from TransferData import TransferDataHandler  # Replace with actual import
from RequestTransferExit import RequestTransferExitHandler
from ECUReset import ECUResetHandler
from ReadDiD import ReadDidHandler
class ConnectionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Connect to ECU")
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setFixedSize(400, 200)
        self.setStyleSheet("""
            QDialog {
                background-color: #2c3e50;
                border-radius: 10px;
                border: 2px solid #3498db;
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
            QLineEdit {
                background-color: #34495e;
                color: white;
                border: 1px solid #3498db;
                border-radius: 4px;
                padding: 5px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("Enter ECU Connection Details")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title)
        
        # IP Address Input
        ip_layout = QHBoxLayout()
        ip_layout.addWidget(QLabel("IP Address:"))
        self.ip_input = QLineEdit()
        self.ip_input.setPlaceholderText("192.168.0.5")
        self.ip_input.setText("192.168.0.5")  # Default value
        ip_layout.addWidget(self.ip_input, 1)
        layout.addLayout(ip_layout)
        
        # Port Input
        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("Port:"))
        self.port_input = QLineEdit()
        self.port_input.setPlaceholderText("80")
        self.port_input.setText("80")  # Default value
        self.port_input.setValidator(QIntValidator(1, 65535))  # Validate port range
        port_layout.addWidget(self.port_input, 1)
        layout.addLayout(port_layout)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
    def get_connection_info(self):
        """Return (ip, port) tuple"""
        ip = self.ip_input.text().strip()
        port = self.port_input.text().strip()
        return ip, port

class MainWindow(QMainWindow):
    def __init__(self, ip, port):
        super().__init__()
        self.setWindowTitle(f"Automotive Diagnostic Tool - {ip}:{port}")
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.showFullScreen()
        self.drag_pos = QPoint()
        # Set window flags to make it frameless but keep minimize/maximize buttons
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        # Store connection info
        self.ip = ip
        self.port = port
        self.max_block_length=0
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Initialize drag position
        self.drag_position = QPoint()
        self.dragging = False
        self.main_window()




##########################################-->Main Window<--##########################################




    def main_window(self):
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Custom title bar
        self.title_bar = self.create_title_bar()
        main_layout.addWidget(self.title_bar)
        
        # Install event filter on title bar
        self.title_bar.installEventFilter(self)
        
        # Services area
        services_widget = self.create_services_area()
        main_layout.addWidget(services_widget, 1)

    def create_title_bar(self, Add_backbutton=False):
        title_bar = QWidget()
        title_bar.setFixedHeight(40)
        title_bar.setStyleSheet("background-color: #2c3e50;")
        
        layout = QHBoxLayout(title_bar)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(10)
        
        # Add back button if requested
        if Add_backbutton:
            self.btn_back = QPushButton("←")
            self.btn_back.setFixedSize(30, 30)
            self.btn_back.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: white;
                    border: none;
                    font-size: 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #34495e;
                }
            """)
            self.btn_back.clicked.connect(self.back_to_main)
            layout.addWidget(self.btn_back)
        
        # Title label
        title_label = QLabel(f"Automotive Diagnostic Tool - {self.ip}:{self.port}")
        title_label.setStyleSheet("color: white; font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)
        
        # Spacer to push buttons to the right
        layout.addStretch()
        
        # Window control buttons
        self.btn_minimize = QPushButton("─")
        self.btn_maximize = QPushButton("□")
        self.btn_close = QPushButton("✕")
        
        for btn in [self.btn_minimize, self.btn_maximize, self.btn_close]:
            btn.setFixedSize(30, 30)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: white;
                    border: none;
                    font-size: 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #34495e;
                }
            """)
        
        self.btn_minimize.clicked.connect(self.showMinimized)
        self.btn_maximize.clicked.connect(self.toggle_maximize)
        self.btn_close.clicked.connect(self.close)
        
        layout.addWidget(self.btn_minimize)
        layout.addWidget(self.btn_maximize)
        layout.addWidget(self.btn_close)
        
        # Update maximize button based on initial state
        self.update_maximize_button()
        
        return title_bar

    def back_to_main(self):
        """Return to the main services screen"""
        # Clear all widgets except the title bar
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        
        # Remove all widgets except the first one (title bar)
        while layout.count() > 1:
            item = layout.takeAt(1)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Recreate the services area
        self.main_window()

    def create_services_area(self):
        widget = QWidget()
        widget.setStyleSheet("background-color: #ecf0f1;")
        
        layout = QGridLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignCenter)
        
        # List of services
        services = [
            "Security Access", "Routine Control", "Session Control",
            "Request Download", "Transfer Data", "Request Transfer Exit",
            "ECU Reset", "Read Data Identifier"
        ]
        
        # Map service names to handler methods
        service_handlers = {
            "Security Access": self.handle_security_access,
            "Routine Control": self.handle_routine_control,
            "Session Control": self.handle_session_control,
            "Request Download": self.handle_request_download,
            "Transfer Data": self.handle_transfer_data,
            "Request Transfer Exit": self.handle_request_transfer_exit,
            "ECU Reset": self.handle_ecu_reset,
            "Read Data Identifier": self.handle_read_data_identifier
        }
        
        # Create service buttons - 3 columns
        row, col = 0, 0
        for service in services:
            btn = QPushButton(service)
            btn.setMinimumSize(250, 100)
            btn.setFont(QFont("Arial", 12, QFont.Bold))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border-radius: 10px;
                    padding: 15px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            
            # Connect to appropriate handler
            if service in service_handlers:
                btn.clicked.connect(service_handlers[service])
            else:
                btn.clicked.connect(lambda: print(f"No handler for {service}"))
            
            layout.addWidget(btn, row, col)
            
            # Update grid position
            col += 1
            if col > 2:
                col = 0
                row += 1
        
        # Add stretch to center buttons vertically
        layout.setRowStretch(row + 1, 1)
        
        return widget




##########################################-->1-handle_security_access<--##########################################




    def handle_security_access(self):
        service_name = "Security Access"
        
        # Clear all widgets except the title bar
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        
        # Remove all widgets except the first one (title bar)
        while layout.count() > 1:
            item = layout.takeAt(1)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Create main scroll area for responsiveness
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        # Create content container
        content_container = QWidget()
        scroll_area.setWidget(content_container)
        
        # Main content layout with margins
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        # Service title (responsive font size)
        title_label = QLabel(f"{service_name} Service")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        title_font = QFont("Arial", 24, QFont.Bold)
        title_font.setPixelSize(int(self.height() * 0.05))  # Responsive font size
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2c3e50; padding: 10px;")
        content_layout.addWidget(title_label)
        
        # Connection status (responsive)
        status_label = QLabel(f"Connected to {self.ip}:{self.port}")
        status_label.setAlignment(Qt.AlignCenter)
        status_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        status_font = QFont("Arial", 12)
        status_font.setPixelSize(int(self.height() * 0.025))
        status_label.setFont(status_font)
        status_label.setStyleSheet("color: #7f8c8d;")
        content_layout.addWidget(status_label)
        
        # Security level selection group
        level_group = QGroupBox("Select Security Level")
        level_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        level_layout = QVBoxLayout(level_group)
        
        # Create responsive radio buttons
        self.security_level = 1  # Default level
        levels = [
            ("Security Level 1", 1),
            ("Security Level 2", 2),
            ("Security Level 3", 3)
        ]
        
        radio_font = QFont("Arial", 11)
        radio_font.setPixelSize(int(self.height() * 0.02))
        
        for text, level in levels:
            radio = QRadioButton(text)
            radio.setFont(radio_font)
            radio.setChecked(level == 1)
            radio.toggled.connect(lambda checked, lvl=level: self.set_security_level(lvl))
            radio.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            level_layout.addWidget(radio)
        
        content_layout.addWidget(level_group)
        
        # Execute button (responsive size)
        execute_btn = QPushButton("Execute Security Access")
        execute_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn_font = QFont("Arial", 12, QFont.Bold)
        btn_font.setPixelSize(int(self.height() * 0.025))
        execute_btn.setFont(btn_font)
        execute_btn.setMinimumHeight(int(self.height() * 0.08))
        execute_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        execute_btn.clicked.connect(self.execute_security_access)
        content_layout.addWidget(execute_btn, alignment=Qt.AlignCenter)
        
        # Status display (responsive)
        self.security_status = QLabel("Ready to execute security access...")
        self.security_status.setAlignment(Qt.AlignCenter)
        self.security_status.setWordWrap(True)
        self.security_status.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        status_font = QFont("Arial", 12)
        status_font.setPixelSize(int(self.height() * 0.02))
        self.security_status.setFont(status_font)
        self.security_status.setStyleSheet("""
            color: #7f8c8d;
            padding: 10px;
            margin: 10px;
        """)
        content_layout.addWidget(self.security_status)
        
        # Add stretch to push content up
        content_layout.addStretch(1)
        
        # Add scroll area to main layout
        layout.addWidget(scroll_area, 1)  # Takes remaining space
        
        # Update title bar with back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)

    def set_security_level(self, level):
        """Set selected security level"""
        self.security_level = level
        self.security_status.setText(f"Selected: Security Level {level}")
        self.security_status.setStyleSheet("color: #3498db;")

    def execute_security_access(self):
        """Execute the security access sequence"""
        try:
            # Update status
            self.security_status.setText(f"Requesting Security Level {self.security_level}...")
            self.security_status.setStyleSheet("color: #f39c12;")
            QApplication.processEvents()  # Ensure UI updates
            
            # Create security handler
            security_handler = SecurityAccessHandler()
            
            # Send security access request
            request = security_handler.send_security_access(str(self.security_level))
            self.client_socket.sendall(request)
            
            # Receive seed response
            self.security_status.setText("Waiting for seed response...")
            QApplication.processEvents()
            response = self.client_socket.recv(6)  # Adjust buffer size as needed
            
            # Process seed and send key
            send_key = security_handler.receive_seed_send_key(bytearray(response))
            
            if send_key == 313:  # Special case
                self.security_status.setText("Seed processing completed (no key required)")
                self.security_status.setStyleSheet("color: #3498db;")
            elif send_key != b'':
                self.security_status.setText("Sending calculated key...")
                QApplication.processEvents()
                self.client_socket.sendall(send_key)
                
                # Get final response
                self.security_status.setText("Waiting for security access confirmation...")
                QApplication.processEvents()
                response = self.client_socket.recv(6)
            
            # Handle final response
            result = security_handler.HandleError_OR_ACCEPTANCE(response)
            
            # Update status based on result
            if "positive" in result.lower() or "accepted" in result.lower():
                self.security_status.setText(f"SUCCESS: {result}")
                self.security_status.setStyleSheet("color: #27ae60; font-weight: bold;")
            else:
                self.security_status.setText(f"ERROR: {result}")
                self.security_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
                
        except Exception as e:
            self.security_status.setText(f"Operation failed: {str(e)}")
            self.security_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
            print(f"Security access error: {e}")




##########################################-->2-handle_routine_control<--##########################################




    def handle_routine_control(self):
        service_name = "Routine Control"
        
        # Clear existing widgets
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        while layout.count() > 1:
            item = layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

        # Create scroll area for responsiveness
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        # Main content container
        content_container = QWidget()
        scroll_area.setWidget(content_container)
        
        # Main layout with proper margins
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        # Responsive title
        title_label = QLabel(f"{service_name} Service")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        title_font = QFont("Arial", 24, QFont.Bold)
        title_font.setPixelSize(int(self.height() * 0.05))  # Responsive font size
        title_label.setFont(title_font)
        content_layout.addWidget(title_label)
        
        # Connection status
        status_label = QLabel(f"Connected to {self.ip}:{self.port}")
        status_label.setAlignment(Qt.AlignCenter)
        status_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        status_font = QFont("Arial", 12)
        status_font.setPixelSize(int(self.height() * 0.025))
        status_label.setFont(status_font)
        content_layout.addWidget(status_label)
        
        # Routine selection group
        routine_group = QGroupBox("Select Routine Control Type")
        routine_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        routine_layout = QVBoxLayout(routine_group)
        
        # Radio buttons with responsive sizing
        self.routine_type = "1"
        btn_font = QFont("Arial", 12)
        btn_font.setPixelSize(int(self.height() * 0.02))
        
        erase_radio = QRadioButton("1. Erase Memory")
        program_radio = QRadioButton("2. Program Memory")
        for btn in [erase_radio, program_radio]:
            btn.setFont(btn_font)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        erase_radio.setChecked(True)
        erase_radio.toggled.connect(lambda: self.set_routine_type("1"))
        program_radio.toggled.connect(lambda: self.set_routine_type("2"))
        
        routine_layout.addWidget(erase_radio)
        routine_layout.addWidget(program_radio)
        content_layout.addWidget(routine_group)
        
        # Erase Memory options - now with responsive layout
        self.erase_options = QGroupBox("Erase Memory Options")
        self.erase_options.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        erase_options_layout = QFormLayout(self.erase_options)
        erase_options_layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        
        # Radio buttons for erase type
        self.erase_type = "0"
        erase_type_group = QWidget()
        erase_type_layout = QHBoxLayout(erase_type_group)
        self.sector_erase_radio = QRadioButton("Sector Erase")
        self.mass_erase_radio = QRadioButton("Mass Erase")
        for btn in [self.sector_erase_radio, self.mass_erase_radio]:
            btn.setFont(btn_font)
            erase_type_layout.addWidget(btn)
        self.sector_erase_radio.setChecked(True)
        
        # Line edits with proper sizing
        input_font = QFont("Arial", 11)
        input_font.setPixelSize(int(self.height() * 0.02))
        
        self.sector_number = QLineEdit()
        self.num_sectors = QLineEdit()
        for field in [self.sector_number, self.num_sectors]:
            field.setFont(input_font)
            field.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            field.setMinimumHeight(int(self.height() * 0.04))
        
        self.sector_number.setPlaceholderText("e.g., 0")
        self.num_sectors.setPlaceholderText("e.g., 1")
        self.sector_number.setValidator(QIntValidator(0, 255))
        self.num_sectors.setValidator(QIntValidator(0, 255))
        
        erase_options_layout.addRow("Erase Type:", erase_type_group)
        erase_options_layout.addRow("Sector Number:", self.sector_number)
        erase_options_layout.addRow("Number of Sectors:", self.num_sectors)
        content_layout.addWidget(self.erase_options)
        
        # Program Memory options - responsive implementation
        self.program_options = QGroupBox("Program Memory Options")
        self.program_options.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.program_options.setVisible(False)
        program_options_layout = QFormLayout(self.program_options)
        program_options_layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        
        self.program_size = QLineEdit()
        self.start_address = QLineEdit()
        self.data_entries = QTextEdit()
        
        for field in [self.program_size, self.start_address]:
            field.setFont(input_font)
            field.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            field.setMinimumHeight(int(self.height() * 0.04))
        
        self.program_size.setPlaceholderText("e.g., 256")
        self.start_address.setPlaceholderText("e.g., 0x08000000")
        self.program_size.setValidator(QIntValidator(1, 65535))
        self.start_address.setValidator(QRegExpValidator(QRegExp("0[xX][0-9A-Fa-f]{1,8}")))
        
        self.data_entries.setFont(input_font)
        self.data_entries.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.data_entries.setMinimumHeight(int(self.height() * 0.15))
        self.data_entries.setPlaceholderText("Enter hex bytes (e.g., 01 A2 FF)")
        
        program_options_layout.addRow("Size (bytes):", self.program_size)
        program_options_layout.addRow("Start Address:", self.start_address)
        program_options_layout.addRow("Data (hex):", self.data_entries)
        content_layout.addWidget(self.program_options)
        
        # Execute button with responsive sizing
        execute_btn = QPushButton("Execute Routine")
        execute_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        execute_btn.setMinimumHeight(int(self.height() * 0.07))
        execute_btn_font = QFont("Arial", 12, QFont.Bold)
        execute_btn_font.setPixelSize(int(self.height() * 0.025))
        execute_btn.setFont(execute_btn_font)
        execute_btn.setMinimumHeight(int(self.height() * 0.08))
        execute_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        execute_btn.clicked.connect(self.execute_routine_control)
        content_layout.addWidget(execute_btn)
        
        # Status label with proper sizing
        self.routine_status = QLabel("Select routine options and click Execute")
        self.routine_status.setAlignment(Qt.AlignCenter)
        self.routine_status.setWordWrap(True)
        self.routine_status.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        status_font = QFont("Arial", 11)
        status_font.setPixelSize(int(self.height() * 0.02))
        self.routine_status.setFont(status_font)
        content_layout.addWidget(self.routine_status)
        
        # Add stretch to push content up
        content_layout.addStretch(1)
        
        # Add scroll area to main layout
        layout.addWidget(scroll_area, 1)
        
        # Update title bar
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)
        
        # Connect signals for dynamic updates
        self.mass_erase_radio.toggled.connect(self.update_erase_fields)
        self.update_erase_fields(False)  # Initial update

    def set_routine_type(self, routine_type):
        """Handle routine type selection change"""
        self.routine_type = routine_type
        self.erase_options.setVisible(routine_type == "1")
        self.program_options.setVisible(routine_type == "2")

    def update_erase_fields(self, checked):
        """Enable/disable sector fields based on erase type"""
        self.erase_type = "1" if checked else "0"
        self.sector_number.setEnabled(not checked)
        self.num_sectors.setEnabled(not checked)

    def execute_routine_control(self):
        """Execute the selected routine control operation"""
        try:
            RoutineControlHandler_ = RoutineControlHandler()
            
            if self.routine_type == "1":  # Erase Memory
                if not self.mass_erase_radio.isChecked() and (not self.sector_number.text() or not self.num_sectors.text()):
                    self.routine_status.setText("Error: Please enter sector number and count")
                    self.routine_status.setStyleSheet("color: #e74c3c;")
                    return
                    
                sector = self.sector_number.text() if not self.mass_erase_radio.isChecked() else "0"
                num_sectors = self.num_sectors.text() if not self.mass_erase_radio.isChecked() else "0"
                is_mass_erase = "1" if self.mass_erase_radio.isChecked() else "0"
                
                self.routine_status.setText("Executing Erase Memory routine...")
                QApplication.processEvents()
                
                self.client_socket.sendall(
                    RoutineControlHandler_.start_routine_Erase_Memory(is_mass_erase, sector, num_sectors)
                )
                response = self.client_socket.recv(4)
                result = RoutineControlHandler_.Handle_start_routine_erase_memory(response)
                
            elif self.routine_type == "2":  # Program Memory
                if not all([self.program_size.text(), self.start_address.text(), self.data_entries.toPlainText()]):
                    self.routine_status.setText("Error: Please fill all programming fields")
                    self.routine_status.setStyleSheet("color: #e74c3c;")
                    return
                    
                size = self.program_size.text()
                start_address = self.start_address.text()
                
                # Parse hex data
                try:
                    hex_str = self.data_entries.toPlainText().strip()
                    data = bytearray.fromhex(hex_str)
                except ValueError:
                    self.routine_status.setText("Error: Invalid hex data format")
                    self.routine_status.setStyleSheet("color: #e74c3c;")
                    return
                    
                self.routine_status.setText("Executing Program Memory routine...")
                QApplication.processEvents()
                
                self.client_socket.sendall(
                    RoutineControlHandler_.start_routine_Program_Memory(size, start_address, data)
                )
                response = self.client_socket.recv(4)
                result = RoutineControlHandler_.Handle_start_routine_program_memory(response)
            
            # Update status based on result
            if "positive" in result.lower() or "accepted" in result.lower():
                self.routine_status.setText(f"SUCCESS: {result}")
                self.routine_status.setStyleSheet("color: #27ae60; font-weight: bold;")
            else:
                self.routine_status.setText(f"ERROR: {result}")
                self.routine_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
                
        except Exception as e:
            self.routine_status.setText(f"Operation failed: {str(e)}")
            self.routine_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
            print(f"Routine control error: {e}")




##########################################-->3-handle_session_control<--##########################################




    def handle_session_control(self):
        service_name = "Session Control"
        
        # Clear existing widgets
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        while layout.count() > 1:
            item = layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

        # Create scroll area for responsiveness
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        # Main content container
        content_container = QWidget()
        scroll_area.setWidget(content_container)
        
        # Main layout with proper margins
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        # Responsive title
        title_label = QLabel(f"{service_name} Service")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        title_font = QFont("Arial", 24, QFont.Bold)
        title_font.setPixelSize(int(self.height() * 0.05))
        title_label.setFont(title_font)
        content_layout.addWidget(title_label)
        
        # Connection status
        status_label = QLabel(f"Connected to {self.ip}:{self.port}")
        status_label.setAlignment(Qt.AlignCenter)
        status_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        status_font = QFont("Arial", 12)
        status_font.setPixelSize(int(self.height() * 0.025))
        status_label.setFont(status_font)
        content_layout.addWidget(status_label)
        
        # Session selection group
        session_group = QGroupBox("Select Diagnostic Session")
        session_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        session_layout = QVBoxLayout(session_group)
        
        # Radio buttons for session selection
        self.session_type = "1"  # Default to Default Session
        btn_font = QFont("Arial", 12)
        btn_font.setPixelSize(int(self.height() * 0.02))
        
        sessions = [
            ("1. Default Session", "1"),
            ("2. Programming Session", "2"),
            ("3. Extended Diagnostic Session", "3")
        ]
        
        for text, session_id in sessions:
            radio = QRadioButton(text)
            radio.setFont(btn_font)
            radio.setChecked(session_id == "1")
            radio.toggled.connect(lambda checked, sid=session_id: self.set_session_type(sid))
            session_layout.addWidget(radio)
        
        content_layout.addWidget(session_group)
        
        # Execute button with responsive sizing
        execute_btn = QPushButton("Start Session")
        execute_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        execute_btn.setMinimumHeight(int(self.height() * 0.07))
        execute_btn_font = QFont("Arial", 12, QFont.Bold)
        execute_btn_font.setPixelSize(int(self.height() * 0.025))
        execute_btn.setFont(execute_btn_font)
        execute_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        execute_btn.clicked.connect(self.execute_session_control)
        content_layout.addWidget(execute_btn)
        
        # Status label with proper sizing
        self.session_status = QLabel("Select session type and click Start Session")
        self.session_status.setAlignment(Qt.AlignCenter)
        self.session_status.setWordWrap(True)
        self.session_status.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        status_font = QFont("Arial", 11)
        status_font.setPixelSize(int(self.height() * 0.02))
        self.session_status.setFont(status_font)
        content_layout.addWidget(self.session_status)
        
        # Add stretch to push content up
        content_layout.addStretch(1)
        
        # Add scroll area to main layout
        layout.addWidget(scroll_area, 1)
        
        # Update title bar
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)

    def set_session_type(self, session_type):
        """Update the selected session type"""
        self.session_type = session_type

    def execute_session_control(self):
        """Execute the session control request"""
        try:
            self.session_status.setText("Starting session...")
            self.session_status.setStyleSheet("color: #f39c12;")
            QApplication.processEvents()
            
            session_handler = SessionControlHandler()
            request = session_handler.send_session_request(self.session_type)
            
            if not request:
                self.session_status.setText("Error: Failed to create session request")
                self.session_status.setStyleSheet("color: #e74c3c;")
                return
                
            self.client_socket.sendall(request)
            
            # Receive initial 3 bytes
            response_first = self.client_socket.recv(3)
            if not response_first:
                self.session_status.setText("Error: No response from ECU")
                self.session_status.setStyleSheet("color: #e74c3c;")
                return
                
            if response_first[0] == 0x50:  # Positive response
                rest = self.client_socket.recv(3)
                full_response = response_first + rest
            elif response_first[0] == 0x7F:  # Negative response
                full_response = response_first
            else:
                self.session_status.setText("Error: Unexpected response format")
                self.session_status.setStyleSheet("color: #e74c3c;")
                return
                
            result = session_handler.handle_session_response(full_response)
            
            if "positive" in result.lower() or "accepted" in result.lower():
                self.session_status.setText(f"SUCCESS: {result}")
                self.session_status.setStyleSheet("color: #27ae60; font-weight: bold;")
            else:
                self.session_status.setText(f"ERROR: {result}")
                self.session_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
                
        except Exception as e:
            self.session_status.setText(f"Operation failed: {str(e)}")
            self.session_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
            print(f"Session control error: {e}")




##########################################-->4-handle_request_download<--##########################################



    def handle_request_download(self):
        service_name = "Request Download"
        
        # Clear existing widgets
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        while layout.count() > 1:
            item = layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

        # Create scroll area for responsiveness
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        # Main content container
        content_container = QWidget()
        scroll_area.setWidget(content_container)
        
        # Main layout with proper margins
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        # Responsive title
        title_label = QLabel(f"{service_name} Service")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        title_font = QFont("Arial", 24, QFont.Bold)
        title_font.setPixelSize(int(self.height() * 0.05))
        title_label.setFont(title_font)
        content_layout.addWidget(title_label)
        
        # Connection status
        status_label = QLabel(f"Connected to {self.ip}:{self.port}")
        status_label.setAlignment(Qt.AlignCenter)
        status_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        status_font = QFont("Arial", 12)
        status_font.setPixelSize(int(self.height() * 0.025))
        status_label.setFont(status_font)
        content_layout.addWidget(status_label)
        
        # Download options group
        download_group = QGroupBox("Download Parameters")
        download_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        download_layout = QFormLayout(download_group)
        download_layout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        
        # Address input
        self.download_address = QLineEdit()
        self.download_address.setPlaceholderText("e.g., 0x08000000")
        self.download_address.setValidator(QRegExpValidator(QRegExp("0[xX][0-9A-Fa-f]{1,8}")))
        
        # Size input
        self.download_size = QLineEdit()
        self.download_size.setPlaceholderText("e.g., 1024")
        self.download_size.setValidator(QIntValidator(1, 1048576))  # 1 byte to 1MB
        
        # Format options
        self.compression_check = QCheckBox("Enable Compression")
        self.encryption_check = QCheckBox("Enable Encryption")
        
        # Address length combo
        self.address_length = QComboBox()
        self.address_length.addItems(["1 byte", "2 bytes", "4 bytes"])
        self.address_length.setCurrentIndex(2)  # Default to 4 bytes
        
        # Size length combo
        self.size_length = QComboBox()
        self.size_length.addItems(["1 byte", "2 bytes", "4 bytes"])
        self.size_length.setCurrentIndex(2)  # Default to 4 bytes
        
        # Set consistent styling for inputs
        input_font = QFont("Arial", 11)
        input_font.setPixelSize(int(self.height() * 0.02))
        for widget in [self.download_address, self.download_size, self.address_length, self.size_length]:
            widget.setFont(input_font)
            widget.setMinimumHeight(int(self.height() * 0.04))
        
        # Add rows to form
        download_layout.addRow("Memory Address (hex):", self.download_address)
        download_layout.addRow("Data Size (bytes):", self.download_size)
        download_layout.addRow("Address Length:", self.address_length)
        download_layout.addRow("Size Length:", self.size_length)
        download_layout.addRow(self.compression_check)
        download_layout.addRow(self.encryption_check)
        
        content_layout.addWidget(download_group)
        
        # Execute button with responsive sizing
        execute_btn = QPushButton("Request Download")
        execute_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        execute_btn.setMinimumHeight(int(self.height() * 0.07))
        execute_btn_font = QFont("Arial", 12, QFont.Bold)
        execute_btn_font.setPixelSize(int(self.height() * 0.025))
        execute_btn.setFont(execute_btn_font)
        execute_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        execute_btn.clicked.connect(self.execute_request_download)
        content_layout.addWidget(execute_btn)
        
        # Status label with proper sizing
        self.download_status = QLabel("Enter download parameters and click Request Download")
        self.download_status.setAlignment(Qt.AlignCenter)
        self.download_status.setWordWrap(True)
        self.download_status.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        status_font = QFont("Arial", 11)
        status_font.setPixelSize(int(self.height() * 0.02))
        self.download_status.setFont(status_font)
        content_layout.addWidget(self.download_status)
        
        # Add stretch to push content up
        content_layout.addStretch(1)
        
        # Add scroll area to main layout
        layout.addWidget(scroll_area, 1)
        
        # Update title bar
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)

    def execute_request_download(self):
        """Execute the download request with parameters from UI"""
        try:
            # Validate inputs
            if not all([self.download_address.text(), self.download_size.text()]):
                self.download_status.setText("Error: Please enter address and size")
                self.download_status.setStyleSheet("color: #e74c3c;")
                return
                
            try:
                address = int(self.download_address.text(), 16)
                size = int(self.download_size.text())
            except ValueError:
                self.download_status.setText("Error: Invalid address or size format")
                self.download_status.setStyleSheet("color: #e74c3c;")
                return
                
            # Get other parameters
            compression = 1 if self.compression_check.isChecked() else 0
            encryption = 1 if self.encryption_check.isChecked() else 0
            address_length = [1, 2, 4][self.address_length.currentIndex()]
            size_length = [1, 2, 4][self.size_length.currentIndex()]
            
            self.download_status.setText("Sending download request...")
            self.download_status.setStyleSheet("color: #f39c12;")
            QApplication.processEvents()
            
            # Create and send request
            handler = RequestDownlaodHandler()
            request = handler.send_download_request(
                compression, 
                encryption, 
                address, 
                size, 
                address_length, 
                size_length
            )
            
            if not request:
                self.download_status.setText("Error: Failed to create request")
                self.download_status.setStyleSheet("color: #e74c3c;")
                return
                
            self.client_socket.sendall(request)
            
            # Receive response (first 3 bytes to determine type)
            response = self.client_socket.recv(6)
            if not response:
                self.download_status.setText("Error: No response from ECU")
                self.download_status.setStyleSheet("color: #e74c3c;")
                return
                
            # Handle response
            self.max_block_length = handler.handle_download_response(response)
            
            if self.max_block_length > 0:
                self.download_status.setText(
                    f"SUCCESS: Download approved\n"
                    f"Maximum block length: {self.max_block_length} bytes"
                )
                self.download_status.setStyleSheet("color: #27ae60; font-weight: bold;")
            else:
                self.download_status.setText("ERROR: Download request denied")
                self.download_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
                
        except Exception as e:
            self.download_status.setText(f"Operation failed: {str(e)}")
            self.download_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
            print(f"Download request error: {e}")




##########################################-->5-handle_transfer_data<--##########################################




    def handle_transfer_data(self):
        service_name = "Security access"
        print(f"Selected service: {service_name}")
        print(f"Connecting to ECU at {self.ip}:{self.port}")
        
        # Clear all widgets except the title bar
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        
        # Remove all widgets except the first one (title bar)
        while layout.count() > 1:
            item = layout.takeAt(1)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Create a content area with progress information
        content = QWidget()
        content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid grey;
                border-radius: 5px;
                text-align: center;
                height: 30px;
                width: 80%;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                width: 10px;
            }
        """)
        
        # Add status label
        self.status_label = QLabel("Ready to transfer firmware...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFont(QFont("Arial", 12))
        
        # Add file selection button
        file_button = QPushButton("Select Firmware File")
        file_button.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        file_button.clicked.connect(self.select_and_transfer_firmware)
        
        # Add the widgets to the content area
        content_layout = QVBoxLayout(content)
        content_layout.addWidget(service_label)
        content_layout.addSpacing(20)
        content_layout.addWidget(self.progress_bar)
        content_layout.addSpacing(10)
        content_layout.addWidget(self.status_label)
        content_layout.addSpacing(20)
        content_layout.addWidget(file_button, 0, Qt.AlignCenter)
        content_layout.addStretch()
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)

    def select_and_transfer_firmware(self):
        # Open file dialog to select firmware
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Firmware File", "", "Binary Files (*.bin *.hex);;All Files (*)")
        
        if not file_path:
            return
        
        # Start the transfer in a separate thread to keep the GUI responsive
        transfer_thread = threading.Thread(
            target=self.perform_firmware_transfer,
            args=(file_path,),
            daemon=True
        )
        transfer_thread.start()

    def perform_firmware_transfer(self, file_path):
        try:
            with open(file_path, 'rb') as f_in:
                firmware = f_in.read()
            
            total_len = len(firmware)
            offset = 0
            self.transferdatahandler_instance = TransferDataHandler()
            
            # Update UI
            self.status_label.setText("Starting firmware transfer...")
            self.progress_bar.setValue(0)
            
            while offset < total_len:
                # Calculate chunk
                if (offset + self.max_block_length-2) > total_len:
                    chunk = firmware[offset:total_len] 
                else:
                    chunk = firmware[offset:(offset + self.max_block_length-2)]
                
                chunk = bytes(chunk)
                
                # Calculate CRC
                self.transferdatahandler_instance.prev_calculated_crc = self.transferdatahandler_instance.calculate_crc32(chunk)
                self.transferdatahandler_instance.accumulate_crc32(chunk)
                request = self.transferdatahandler_instance.send_transfer_data_request(chunk)
                
                if request:
                    self.client_socket.sendall(request)
                    
                    response = self.client_socket.recv(6)
                    self.transferdatahandler_instance.handle_tansfer_data_response(response)
                    
                    # Update progress
                    progress = int((offset / total_len) * 100)
                    self.progress_bar.setValue(progress)
                    self.status_label.setText(f"Transferring... {progress}% complete")
                    
                    if self.transferdatahandler_instance.NRC_FLAG == 1:
                        self.status_label.setText("Transfer failed: Negative Response")
                        break
                    
                    # Handle Invalid app transfer exit
                    if self.transferdatahandler_instance.invalidApp == 1:
                        self.status_label.setText("Transfer failed: Block CRC failed")
                        transfer_exit_handler = RequestTransferExitHandler()
                        request = transfer_exit_handler.send_exit_request(0, app_valid=False)
                        self.client_socket.sendall(request)
                        response = self.client_socket.recv(3)
                        transfer_exit_handler.handle_exit_response(response)
                        break
                
                else:
                    self.status_label.setText(f"Transfer failed at block {TransferDataHandler.block_sequence_counter}")
                    raise Exception("Transfer failed")
                
                offset += (self.max_block_length-2)
            
            # Final update if successful
            if offset >= total_len:
                self.progress_bar.setValue(100)
                self.status_label.setText("Firmware transfer completed successfully!")
        
        except Exception as e:
            self.download_status.setText(f"Operation failed: {str(e)}")
            self.download_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
            print(f"Download request error: {e}")




##########################################-->6-handle_request_transfer_exit<--##########################################




    def handle_request_transfer_exit(self):
        service_name = "Transfer Exit"
        print(f"Selected service: {service_name}")
        print(f"Connecting to ECU at {self.ip}:{self.port}")
        
        # Clear all widgets except the title bar
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        
        # Remove all widgets except the first one (title bar)
        while layout.count() > 1:
            item = layout.takeAt(1)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Create content area
        content = QWidget()
        content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} Service")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add status label
        self.exit_status_label = QLabel("Ready to request transfer exit...")
        self.exit_status_label.setAlignment(Qt.AlignCenter)
        self.exit_status_label.setFont(QFont("Arial", 14))
        
        # Add result label
        self.exit_result_label = QLabel("")
        self.exit_result_label.setAlignment(Qt.AlignCenter)
        self.exit_result_label.setFont(QFont("Arial", 12))
        self.exit_result_label.setStyleSheet("color: #27ae60; font-weight: bold;")
        
        # Add button to initiate transfer exit
        exit_button = QPushButton("Request Transfer Exit")
        exit_button.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        exit_button.clicked.connect(self.perform_transfer_exit)
        
        # Add the widgets to the content area
        content_layout = QVBoxLayout(content)
        content_layout.addWidget(service_label)
        content_layout.addSpacing(20)
        content_layout.addWidget(self.exit_status_label)
        content_layout.addSpacing(10)
        content_layout.addWidget(self.exit_result_label)
        content_layout.addSpacing(30)
        content_layout.addWidget(exit_button, 0, Qt.AlignCenter)
        content_layout.addStretch()
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)

    def perform_transfer_exit(self):
        try:
            # Update status
            self.exit_status_label.setText("Requesting transfer exit...")
            self.exit_result_label.setText("")
            
            # Get the TransferDataHandler instance (assuming it's stored in self)
            if not hasattr(self, 'transferdatahandler_instance') or self.transferdatahandler_instance is None:
                self.exit_status_label.setText("Error: No transfer data handler found")
                self.exit_result_label.setText("Perform a transfer first")
                return
            
            # Create transfer exit handler
            transfer_exit_handler = RequestTransferExitHandler()
            
            # Get final CRC
            final_crc = self.transferdatahandler_instance.get_final_crc()
            self.exit_status_label.setText(f"Requesting transfer exit with CRC: {final_crc:08X}")
            
            # Send exit request
            request = transfer_exit_handler.send_exit_request(final_crc, app_valid=True)
            if request:
                self.client_socket.sendall(request)
                response = self.client_socket.recv(3)
                
                # Handle response
                transfer_exit_handler.handle_exit_response(response)
                
                # Update UI based on response
                if transfer_exit_handler.positive_response:
                    self.exit_status_label.setText("Transfer exit successful!")
                    self.exit_result_label.setText("ECU accepted the transfer")
                else:
                    self.exit_status_label.setText("Transfer exit failed")
                    self.exit_result_label.setText(f"Negative response: {transfer_exit_handler.NRC}")
            else:
                self.exit_status_label.setText("Failed to create exit request")
                self.exit_result_label.setText("Check parameters and try again")
                
        except Exception as e:
            self.download_status.setText(f"Operation failed: {str(e)}")
            self.download_status.setStyleSheet("color: #e74c3c; font-weight: bold;")
            print(f"Download request error: {e}")




##########################################-->7-handle_ecu_reset<--##########################################




    def handle_ecu_reset(self):
        service_name = "ECU Reset"
        print(f"Selected service: {service_name}")
        print(f"Connecting to ECU at {self.ip}:{self.port}")
        
        # Clear all widgets except the title bar
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        
        # Remove all widgets except the first one (title bar)
        while layout.count() > 1:
            item = layout.takeAt(1)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Create content area
        content = QWidget()
        content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} Service")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add reset type selection label
        reset_label = QLabel("Select Reset Type:")
        reset_label.setAlignment(Qt.AlignCenter)
        reset_label.setFont(QFont("Arial", 16))
        
        # Create radio buttons for reset types
        self.reset_type_group = QButtonGroup(content)
        
        hard_reset_radio = QRadioButton("Hard Reset")
        key_reset_radio = QRadioButton("Key Off/On")
        soft_reset_radio = QRadioButton("Soft Reset")
        
        # Set font for radio buttons
        radio_font = QFont("Arial", 14)
        hard_reset_radio.setFont(radio_font)
        key_reset_radio.setFont(radio_font)
        soft_reset_radio.setFont(radio_font)
        
        # Add radio buttons to group
        self.reset_type_group.addButton(hard_reset_radio, 1)
        self.reset_type_group.addButton(key_reset_radio, 2)
        self.reset_type_group.addButton(soft_reset_radio, 3)
        
        # Add status label
        self.reset_status_label = QLabel("Select reset type and click 'Reset ECU'")
        self.reset_status_label.setAlignment(Qt.AlignCenter)
        self.reset_status_label.setFont(QFont("Arial", 14))
        
        # Add result label
        self.reset_result_label = QLabel("")
        self.reset_result_label.setAlignment(Qt.AlignCenter)
        self.reset_result_label.setFont(QFont("Arial", 12))
        self.reset_result_label.setStyleSheet("color: #27ae60; font-weight: bold;")
        
        # Add reset button
        reset_button = QPushButton("Reset ECU")
        reset_button.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        reset_button.clicked.connect(self.perform_ecu_reset)
        
        # Create layout for radio buttons
        radio_layout = QVBoxLayout()
        radio_layout.addWidget(hard_reset_radio)
        radio_layout.addWidget(key_reset_radio)
        radio_layout.addWidget(soft_reset_radio)
        radio_layout.setAlignment(Qt.AlignCenter)
        
        # Add the widgets to the content area
        content_layout = QVBoxLayout(content)
        content_layout.addWidget(service_label)
        content_layout.addSpacing(20)
        content_layout.addWidget(reset_label)
        content_layout.addSpacing(10)
        content_layout.addLayout(radio_layout)
        content_layout.addSpacing(20)
        content_layout.addWidget(self.reset_status_label)
        content_layout.addSpacing(10)
        content_layout.addWidget(self.reset_result_label)
        content_layout.addSpacing(30)
        content_layout.addWidget(reset_button, 0, Qt.AlignCenter)
        content_layout.addStretch()
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)

    def perform_ecu_reset(self):
        # Clear previous error styles
        self.reset_status_label.setStyleSheet("")
        self.reset_result_label.setStyleSheet("color: #27ae60; font-weight: bold;")
        
        try:
            # Get selected reset type
            selected_id = self.reset_type_group.checkedId()
            if selected_id == -1:
                self.reset_status_label.setText("Please select a reset type")
                self.reset_status_label.setStyleSheet("color: #e67e22; font-weight: bold;")
                self.reset_result_label.setText("")
                return
            
            # Update status
            reset_types = {1: "Hard Reset", 2: "Key Off/On", 3: "Soft Reset"}
            self.reset_status_label.setText(f"Performing {reset_types[selected_id]}...")
            self.reset_result_label.setText("")
            
            # Create reset handler
            ecu_reset_handler = ECUResetHandler()
            request = ecu_reset_handler.send_reset_request(selected_id)
            
            if request:
                self.client_socket.sendall(request)
                response = self.client_socket.recv(3)
                
                # Handle response
                ecu_reset_handler.handle_reset_response(response)
                
                # Update UI based on response
                if ecu_reset_handler.positive_response:
                    self.reset_status_label.setText("ECU reset successful!")
                    self.reset_result_label.setText(f"ECU performed {reset_types[selected_id]}")
                else:
                    self.reset_status_label.setText("ECU reset failed")
                    self.reset_status_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
                    self.reset_result_label.setText(f"Negative response: {ecu_reset_handler.NRC}")
                    self.reset_result_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
            else:
                self.reset_status_label.setText("Failed to create reset request")
                self.reset_status_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
                self.reset_result_label.setText("Check parameters and try again")
                
        except Exception as e:
            error_msg = f"Operation failed: {str(e)}"
            self.reset_status_label.setText("ECU Reset Error")
            self.reset_status_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
            self.reset_result_label.setText(error_msg)
            self.reset_result_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
            print(f"ECU reset error: {e}")



##########################################-->8-handle_read_data_identifier<--##########################################




    def handle_read_data_identifier(self):
        service_name = "Read Data by Identifier"
        print(f"Selected service: {service_name}")
        print(f"Connecting to ECU at {self.ip}:{self.port}")
        
        # Clear all widgets except the title bar
        main_widget = self.centralWidget()
        layout = main_widget.layout()
        
        # Remove all widgets except the first one (title bar)
        while layout.count() > 1:
            item = layout.takeAt(1)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        # Create content area
        content = QWidget()
        content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} Service")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Create handler instance
        self.read_did_handler = ReadDidHandler()
        dids_supported = self.read_did_handler.supportedDIDs
        
        # Add DID selection label
        did_label = QLabel("Select DIDs to Read:")
        did_label.setAlignment(Qt.AlignCenter)
        did_label.setFont(QFont("Arial", 16))
        
        # Create scroll area for DID checkboxes
        did_scroll = QScrollArea()
        did_scroll.setWidgetResizable(True)
        did_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
            QScrollBar:vertical {
                width: 10px;
                background-color: #f1f2f6;
            }
            QScrollBar::handle:vertical {
                background-color: #dfe4ea;
                border-radius: 5px;
            }
        """)
        
        # Create container for DID checkboxes
        did_container = QWidget()
        did_container_layout = QVBoxLayout(did_container)
        
        # Create checkboxes for each supported DID
        self.did_checkboxes = {}
        for did_code, did_desc in dids_supported.items():
            checkbox = QCheckBox(f"0x{did_code:04X}: {did_desc}")
            checkbox.setFont(QFont("Arial", 12))
            checkbox.setChecked(True)  # Default to selected
            did_container_layout.addWidget(checkbox)
            self.did_checkboxes[did_code] = checkbox
        
        # Add stretch to layout
        did_container_layout.addStretch()
        did_scroll.setWidget(did_container)
        
        # Add read button
        read_button = QPushButton("Read Selected DIDs")
        read_button.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                padding: 10px;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)    
        read_button.clicked.connect(self.perform_did_read)
        
        # Create result area with scroll
        result_scroll = QScrollArea()
        result_scroll.setWidgetResizable(True)
        result_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
        """)
        
        # Create result display widget
        self.result_display = QTextEdit()
        self.result_display.setReadOnly(True)
        self.result_display.setFont(QFont("Courier New", 10))
        self.result_display.setStyleSheet("background-color: white;")
        result_scroll.setWidget(self.result_display)
        
        # Add the widgets to the content area
        content_layout = QVBoxLayout(content)
        content_layout.addWidget(service_label)
        content_layout.addSpacing(15)
        content_layout.addWidget(did_label)
        content_layout.addSpacing(10)
        content_layout.addWidget(did_scroll, 1)  # Takes available space
        content_layout.addSpacing(15)
        content_layout.addWidget(read_button, 0, Qt.AlignCenter)
        content_layout.addSpacing(15)
        content_layout.addWidget(QLabel("Read Results:"), 0, Qt.AlignLeft)
        content_layout.addSpacing(5)
        content_layout.addWidget(result_scroll, 1)  # Takes available space
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)

    def perform_did_read(self):
        try:
            # Clear previous results
            self.result_display.clear()
            self.result_display.setStyleSheet("background-color: white;")
            
            # Get selected DIDs
            selected_dids = []
            for did_code, checkbox in self.did_checkboxes.items():
                if checkbox.isChecked():
                    selected_dids.append(did_code)
            
            if not selected_dids:
                self.result_display.setText("Error: No DIDs selected")
                self.result_display.setStyleSheet("background-color: #ffeaa7;")
                return
            
            # Send read request
            request = self.read_did_handler.send_read_did_request(*selected_dids)
            if not request:
                self.result_display.setText("Error: Failed to create read request")
                self.result_display.setStyleSheet("background-color: #ffeaa7;")
                return
            
            self.client_socket.sendall(request)
            
            # Receive response (adjust buffer size as needed)
            response = self.client_socket.recv(1024)
            
            # Handle response
            read_dids = self.read_did_handler.handle_read_did_response(response)
            
            # Display results
            if not read_dids:
                self.result_display.setText("Error: No valid data received")
                self.result_display.setStyleSheet("background-color: #ffeaa7;")
                return
            
            # Format results
            result_text = "DID Reading Results:\n"
            result_text += "-" * 40 + "\n"
            
            for did_code, data in read_dids.items():
                # Format data for display
                if isinstance(data, bytes):
                    # Display bytes as hex
                    hex_data = " ".join(f"{b:02X}" for b in data)
                    formatted_data = f"Hex: {hex_data}"
                elif isinstance(data, str):
                    # Display strings directly
                    formatted_data = f"String: {data}"
                else:
                    # Convert other types to string
                    formatted_data = str(data)
                
                # Get DID description
                did_desc = self.read_did_handler.supportedDIDs.get(did_code, "Unknown DID")
                
                # Add to result text
                result_text += f"DID: 0x{did_code:04X} ({did_desc})\n"
                result_text += f"Data: {formatted_data}\n"
                result_text += "-" * 40 + "\n"
            
            self.result_display.setText(result_text)
            
        except Exception as e:
            error_msg = f"Error during DID read: {str(e)}"
            self.result_display.setText(error_msg)
            # self.result_display.setStyleSheet("background-color: #ff6b6b; color: white;")
            self.result_display.setStyleSheet("color: #e74c3c; font-weight: bold;")



##########################################-->other Functions<--##########################################



    def toggle_maximize(self):
        """Toggle between fullscreen and normal mode"""
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
        self.update_maximize_button()
    
    def update_maximize_button(self):
        """Update maximize button text based on current state"""
        if self.isFullScreen():
            self.btn_maximize.setText("❐")
        else:
            self.btn_maximize.setText("□")
   
    def eventFilter(self, source, event):
        """Handle mouse events for title bar dragging"""
        if source == self.title_bar:
            if event.type() == QEvent.MouseButtonPress:
                if event.button() == Qt.LeftButton and not self.isFullScreen():
                    self.dragging = True
                    self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
                    return True
                    
            elif event.type() == QEvent.MouseMove:
                if self.dragging and not self.isFullScreen():
                    self.move(event.globalPos() - self.drag_position)
                    return True
                    
            elif event.type() == QEvent.MouseButtonRelease:
                self.dragging = False
                return True
                
        return super().eventFilter(source, event)
    


##########################################-->Event Handling<--##########################################



    def mousePressEvent(self, event: QMouseEvent):
        """Handle mouse press for window dragging"""
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
            
    def mouseMoveEvent(self, event: QMouseEvent):
        """Handle window movement when dragging"""
        if event.buttons() == Qt.LeftButton:
            # Move both normal and minimized window
            if self.isMinimized():
                # For minimized window, we need to move it before restoring
                self.showNormal()  # Restore first
                self.move(event.globalPos() - self.drag_pos)
                self.showMinimized()  # Then minimize again
            else:
                self.move(event.globalPos() - self.drag_pos)
            event.accept()
            
    def changeEvent(self, event):
        """Handle window state changes"""
        if event.type() == QEvent.WindowStateChange:
            if self.isMinimized():
                # Make sure the window is movable when minimized
                self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
                self.show()



##########################################-->Main<--##########################################




if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Show connection dialog first
    dialog = ConnectionDialog()
    if dialog.exec_() == QDialog.Accepted:
        ip, port = dialog.get_connection_info()
        print(f"Connecting to {ip}:{port}")
        window = MainWindow(ip, port)
        window.show()
        sys.exit(app.exec_())
    else:
        # User canceled
        sys.exit(0)