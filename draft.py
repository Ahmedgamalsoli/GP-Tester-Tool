import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, 
                             QHBoxLayout, QVBoxLayout, QGridLayout, QLabel,
                             QDialog, QLineEdit, QDialogButtonBox)
from PyQt5.QtCore import Qt, QPoint, QEvent
from PyQt5.QtGui import QFont, QIntValidator

class ConnectionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Connect to ECU")
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setFixedSize(400, 200)
        self.setStyleSheet("""
        /* Main Window */
        QMainWindow {
            background-color: #010129;  /* Dark blue */
            color: #FFFFFF;            /* White */
        }

        /* Labels */
        QLabel {
            color: #FFFFFF;           /* White */
            font-size: 14px;
        }
        QLabel#titleLabel {
            font-weight: bold;
            font-size: 16px;
            color: #FFFFFF;           /* White */
        }

        /* Buttons */
        QPushButton {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
            padding: 5px;
        }
        QPushButton:hover {
            background-color: #00A09A; /* Slightly darker teal */
            color: #FFFFFF;            /* White */
        }
        QPushButton:pressed {
            background-color: #007D79; /* Even darker teal */
            color: #FFFFFF;            /* White */
        }

        /* Combo Box */
        QComboBox {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
        }
        QComboBox QAbstractItemView {
            background-color: #010129; /* Dark blue */
            border: 1px solid #0EB5AD;
            color: #FFFFFF;           /* White */
        }

        /* Text Edit */
        QTextEdit {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #010129;
            border-radius: 5px;
        }

        /* SpinBox */
        QSpinBox {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
            padding: 2px;
        }

        /* LineEdit */
        QLineEdit {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
            padding: 2px;
        }

        /* Dialog */
        QDialog {
            background-color: #010129; /* Dark blue */
            color: #FFFFFF;            /* White */
            border: 1px solid #0EB5AD;
        }

        /* QDialogButtonBox */
        QDialogButtonBox QPushButton {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
        }

        /* Grid Layout */
        QGridLayout {
            margin: 5px;
            spacing: 10px;
        }

        /* Form Layout */

            border: 1px solid #FFFFFF;
            border-radius: 5px;        QFormLayout {
            margin: 10px;
            spacing: 8px;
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
        self.ip_input.setPlaceholderText("192.168.0.1")
        self.ip_input.setText("192.168.0.1")  # Default value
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
        self.setStyleSheet("""
        /* Main Window */
        QMainWindow {
            background-color: #010129;  /* Dark blue */
            color: #FFFFFF;            /* White */
        }

        /* Labels */
        QLabel {
            color: #FFFFFF;           /* White */
            font-size: 14px;
        }
        QLabel#titleLabel {
            font-weight: bold;
            font-size: 16px;
            color: #FFFFFF;           /* White */
        }

        /* Buttons */
        QPushButton {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
            padding: 5px;
        }
        QPushButton:hover {
            background-color: #00A09A; /* Slightly darker teal */
            color: #FFFFFF;            /* White */
        }
        QPushButton:pressed {
            background-color: #007D79; /* Even darker teal */
            color: #FFFFFF;            /* White */
        }

        /* Combo Box */
        QComboBox {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
        }
        QComboBox QAbstractItemView {
            background-color: #010129; /* Dark blue */
            border: 1px solid #0EB5AD;
            color: #FFFFFF;           /* White */
        }

        /* Text Edit */
        QTextEdit {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #010129;
            border-radius: 5px;
        }

        /* SpinBox */
        QSpinBox {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
            padding: 2px;
        }

        /* LineEdit */
        QLineEdit {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
            border: 1px solid #FFFFFF;
            border-radius: 5px;
            padding: 2px;
        }

        /* Dialog */
        QDialog {
            background-color: #010129; /* Dark blue */
            color: #FFFFFF;            /* White */
            border: 1px solid #0EB5AD;
        }

        /* QDialogButtonBox */
        QDialogButtonBox QPushButton {
            background-color: #0EB5AD; /* Teal */
            color: #FFFFFF;            /* White */
        }

        /* Grid Layout */
        QGridLayout {
            margin: 5px;
            spacing: 10px;
        }

        /* Form Layout */

            border: 1px solid #FFFFFF;
            border-radius: 5px;        QFormLayout {
            margin: 10px;
            spacing: 8px;
        }
    """)
        # Store connection info
        self.ip = ip
        self.port = port
        
        # Initialize drag position
        self.drag_position = QPoint()
        self.dragging = False
        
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
        
    def create_title_bar(self):
        title_bar = QWidget()
        title_bar.setFixedHeight(40)
        # title_bar.setStyleSheet("background-color: #2c3e50;")
        
        layout = QHBoxLayout(title_bar)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(10)
        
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
            # btn.setStyleSheet("""
            #     QPushButton {
            #         background-color: transparent;
            #         color: white;
            #         border: none;
            #         font-size: 16px;
            #         font-weight: bold;
            #     }
            #     QPushButton:hover {
            #         background-color: #34495e;
            #     }
            # """)
        
        self.btn_minimize.clicked.connect(self.showMinimized)
        self.btn_maximize.clicked.connect(self.toggle_maximize)
        self.btn_close.clicked.connect(self.close)
        
        layout.addWidget(self.btn_minimize)
        layout.addWidget(self.btn_maximize)
        layout.addWidget(self.btn_close)
        
        # Update maximize button based on initial state
        self.update_maximize_button()
        
        return title_bar
    
    def create_services_area(self):
        widget = QWidget()
        # widget.setStyleSheet("background-color: #ecf0f1;")
        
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
        
        # Create service buttons - 3 columns
        row, col = 0, 0
        for service in services:
            btn = QPushButton(service)
            btn.setMinimumSize(250, 100)
            btn.setFont(QFont("Arial", 12, QFont.Bold))
            # btn.setStyleSheet("""
            #     QPushButton {
            #         background-color: #0EB5AD; /* Teal */
            #         color: #FFFFFF;            /* White */
            #         border: 1px solid #FFFFFF;
            #         border-radius: 5px;
            #         padding: 5px;
            #     }
            #     QPushButton:hover {
            #         background-color: #00A09A; /* Slightly darker teal */
            #         color: #FFFFFF;            /* White */
            #     }
            #     QPushButton:pressed {
            #         background-color: #007D79; /* Even darker teal */
            #         color: #FFFFFF;            /* White */
            #     }
            # """)
            btn.clicked.connect(lambda checked, s=service: self.service_selected(s))
            layout.addWidget(btn, row, col)
            
            # Update grid position
            col += 1
            if col > 2:
                col = 0
                row += 1
        
        # Add stretch to center buttons vertically
        layout.setRowStretch(row + 1, 1)
        
        return widget
    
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
    
    def service_selected(self, service_name):
        # Show connection info when selecting a service
        print(f"Selected service: {service_name}")
        print(f"Connecting to ECU at {self.ip}:{self.port}")
        # Add your service-specific logic here
        # You can open service-specific dialogs or windows

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Show connection dialog first
    dialog = ConnectionDialog()
    if dialog.exec_() == QDialog.Accepted:
        ip, port = dialog.get_connection_info()
        # print(f"Connecting to {ip}:{port}")
        window = MainWindow(ip, port)
        window.show()
        sys.exit(app.exec_())
    else:
        # User canceled
        sys.exit(0)