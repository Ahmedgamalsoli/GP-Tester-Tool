    # def trash(self, service_name):
    #     print(f"Selected service: {service_name}")
    #     print(f"Connecting to ECU at {self.ip}:{self.port}")
        
    #     # Clear all widgets except the title bar
    #     main_widget = self.centralWidget()
    #     layout = main_widget.layout()
        
    #     # Remove all widgets except the first one (title bar)
    #     while layout.count() > 1:
    #         item = layout.takeAt(1)
    #         widget = item.widget()
    #         if widget:
    #             widget.deleteLater()
        
    #     # Create an empty content area
    #     empty_content = QWidget()
    #     empty_content.setStyleSheet("background-color: #ecf0f1;")
    #     layout.addWidget(empty_content, 1)  # Takes remaining space
        
    #     # Add a label indicating the service is active
    #     service_label = QLabel(f"{service_name} is active\nConnected to {self.ip}:{self.port}")
    #     service_label.setAlignment(Qt.AlignCenter)
    #     service_label.setFont(QFont("Arial", 24, QFont.Bold))
    #     service_label.setStyleSheet("color: #2c3e50;")
        
    #     # Add the label to the empty content area
    #     content_layout = QVBoxLayout(empty_content)
    #     content_layout.addWidget(service_label)
        
    #     # Recreate the title bar with the back button
    #     new_title_bar = self.create_title_bar(Add_backbutton=True)
    #     # Replace the existing title bar
    #     old_title_bar = layout.itemAt(0).widget()
    #     old_title_bar.deleteLater()
    #     layout.insertWidget(0, new_title_bar)