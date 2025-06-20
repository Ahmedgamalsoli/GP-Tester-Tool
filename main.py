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
        
        # Store connection info
        self.ip = ip
        self.port = port
        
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




##########################################-->handle_security_access<--##########################################




    # Define individual handler methods for each service
    def handle_security_access(self):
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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)




##########################################-->handle_routine_control<--##########################################




    def handle_routine_control(self):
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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)




##########################################-->handle_session_control<--##########################################




    def handle_session_control(self):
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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)




##########################################-->handle_request_download<--##########################################




    def handle_request_download(self):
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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)




##########################################-->handle_transfer_data<--##########################################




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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)




##########################################-->handle_request_transfer_exit<--##########################################




    def handle_request_transfer_exit(self):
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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)




##########################################-->handle_ecu_reset<--##########################################




    def handle_ecu_reset(self):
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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)




##########################################-->handle_read_data_identifier<--##########################################




    def handle_read_data_identifier(self):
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
        
        # Create an empty content area
        empty_content = QWidget()
        empty_content.setStyleSheet("background-color: #ecf0f1;")
        layout.addWidget(empty_content, 1)  # Takes remaining space
        
        # Add a label indicating the service is active
        service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
        service_label.setAlignment(Qt.AlignCenter)
        service_label.setFont(QFont("Arial", 24, QFont.Bold))
        service_label.setStyleSheet("color: #2c3e50;")
        
        # Add the label to the empty content area
        content_layout = QVBoxLayout(empty_content)
        content_layout.addWidget(service_label)
        
        # Recreate the title bar with the back button
        new_title_bar = self.create_title_bar(Add_backbutton=True)
        # Replace the existing title bar
        old_title_bar = layout.itemAt(0).widget()
        old_title_bar.deleteLater()
        layout.insertWidget(0, new_title_bar)
 



##########################################-->other Functions<--##########################################



   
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