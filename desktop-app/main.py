import sys
import os
import requests
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QTableWidget, QTableWidgetItem, QTabWidget, 
                             QMessageBox, QLineEdit, QDialog, QFormLayout,
                             QGroupBox, QScrollArea)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QPalette, QColor


API_BASE_URL = 'http://localhost:8000/api'


class UploadThread(QThread):
    """Thread for uploading files to prevent UI freezing"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, file_path, token=None):
        super().__init__()
        self.file_path = file_path
        self.token = token

    def run(self):
        try:
            headers = {}
            if self.token:
                headers['Authorization'] = f'Token {self.token}'
            
            with open(self.file_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(
                    f'{API_BASE_URL}/datasets/upload/',
                    files=files,
                    headers=headers
                )
            
            if response.status_code == 201:
                self.finished.emit(response.json())
            else:
                self.error.emit(f"Upload failed: {response.text}")
        except Exception as e:
            self.error.emit(str(e))


class AuthDialog(QDialog):
    """Dialog for user authentication"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login / Register")
        self.setMinimumWidth(400)
        self.token = None
        self.user = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Mode selection
        mode_layout = QHBoxLayout()
        self.login_btn = QPushButton("Login")
        self.register_btn = QPushButton("Register")
        self.login_btn.clicked.connect(lambda: self.set_mode('login'))
        self.register_btn.clicked.connect(lambda: self.set_mode('register'))
        mode_layout.addWidget(self.login_btn)
        mode_layout.addWidget(self.register_btn)
        layout.addLayout(mode_layout)

        # Form
        form_layout = QFormLayout()
        self.username_input = QLineEdit()
        self.email_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)

        form_layout.addRow("Username:", self.username_input)
        form_layout.addRow("Email:", self.email_input)
        form_layout.addRow("Password:", self.password_input)
        layout.addLayout(form_layout)

        # Submit button
        self.submit_btn = QPushButton("Login")
        self.submit_btn.clicked.connect(self.submit)
        layout.addWidget(self.submit_btn)

        self.setLayout(layout)
        self.mode = 'login'
        self.email_input.setVisible(False)

    def set_mode(self, mode):
        self.mode = mode
        if mode == 'login':
            self.submit_btn.setText("Login")
            self.email_input.setVisible(False)
            self.login_btn.setStyleSheet("background-color: #667eea; color: white;")
            self.register_btn.setStyleSheet("")
        else:
            self.submit_btn.setText("Register")
            self.email_input.setVisible(True)
            self.register_btn.setStyleSheet("background-color: #667eea; color: white;")
            self.login_btn.setStyleSheet("")

    def submit(self):
        username = self.username_input.text()
        password = self.password_input.text()
        email = self.email_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Username and password are required")
            return

        try:
            if self.mode == 'login':
                response = requests.post(
                    f'{API_BASE_URL}/auth/login/',
                    json={'username': username, 'password': password}
                )
            else:
                response = requests.post(
                    f'{API_BASE_URL}/auth/register/',
                    json={'username': username, 'password': password, 'email': email}
                )

            if response.status_code in [200, 201]:
                data = response.json()
                self.token = data['token']
                self.user = data['user']
                self.accept()
            else:
                QMessageBox.warning(self, "Error", response.json().get('error', 'Authentication failed'))
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))


class MplCanvas(FigureCanvas):
    """Matplotlib canvas for embedding charts in PyQt5"""
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)


class ChemicalEquipmentApp(QMainWindow):
    """Main application window"""
    def __init__(self):
        super().__init__()
        self.current_dataset = None
        self.token = None
        self.user = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Chemical Equipment Parameter Visualizer")
        self.setGeometry(100, 100, 1400, 900)

        # Set color scheme
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(245, 247, 250))
        self.setPalette(palette)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # Header
        header = QLabel("⚗️ Chemical Equipment Parameter Visualizer")
        header.setFont(QFont("Arial", 24, QFont.Bold))
        header.setStyleSheet("color: #667eea; padding: 20px;")
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        # Auth section
        auth_layout = QHBoxLayout()
        self.auth_label = QLabel("Not logged in")
        self.login_btn = QPushButton("Login / Register")
        self.login_btn.clicked.connect(self.show_auth_dialog)
        self.logout_btn = QPushButton("Logout")
        self.logout_btn.clicked.connect(self.logout)
        self.logout_btn.setVisible(False)
        auth_layout.addStretch()
        auth_layout.addWidget(self.auth_label)
        auth_layout.addWidget(self.login_btn)
        auth_layout.addWidget(self.logout_btn)
        main_layout.addLayout(auth_layout)

        # Upload section
        upload_group = QGroupBox("📤 Upload CSV File")
        upload_group.setFont(QFont("Arial", 12, QFont.Bold))
        upload_layout = QHBoxLayout()
        
        self.file_label = QLabel("No file selected")
        self.browse_btn = QPushButton("Browse")
        self.browse_btn.clicked.connect(self.browse_file)
        self.upload_btn = QPushButton("Upload & Analyze")
        self.upload_btn.clicked.connect(self.upload_file)
        self.upload_btn.setEnabled(False)
        
        upload_layout.addWidget(self.file_label)
        upload_layout.addWidget(self.browse_btn)
        upload_layout.addWidget(self.upload_btn)
        upload_group.setLayout(upload_layout)
        main_layout.addWidget(upload_group)

        # Tabs
        self.tabs = QTabWidget()
        
        # Statistics Tab
        self.stats_tab = QWidget()
        self.init_stats_tab()
        self.tabs.addTab(self.stats_tab, "📊 Statistics")

        # Visualizations Tab
        self.viz_tab = QWidget()
        self.init_viz_tab()
        self.tabs.addTab(self.viz_tab, "📈 Charts")

        # Data Table Tab
        self.table_tab = QWidget()
        self.init_table_tab()
        self.tabs.addTab(self.table_tab, "📋 Data Table")

        # History Tab
        self.history_tab = QWidget()
        self.init_history_tab()
        self.tabs.addTab(self.history_tab, "🕒 History")

        main_layout.addWidget(self.tabs)

        # Action buttons
        button_layout = QHBoxLayout()
        self.refresh_btn = QPushButton("🔄 Refresh History")
        self.refresh_btn.clicked.connect(self.load_history)
        self.pdf_btn = QPushButton("📄 Download PDF Report")
        self.pdf_btn.clicked.connect(self.download_pdf)
        self.pdf_btn.setEnabled(False)
        
        button_layout.addWidget(self.refresh_btn)
        button_layout.addWidget(self.pdf_btn)
        button_layout.addStretch()
        main_layout.addLayout(button_layout)

        central_widget.setLayout(main_layout)

        # Apply styling
        self.setStyleSheet("""
            QPushButton {
                background-color: #667eea;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #764ba2;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
            QGroupBox {
                border: 2px solid #667eea;
                border-radius: 5px;
                margin-top: 10px;
                padding: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)

        # Load initial data
        self.load_history()

    def init_stats_tab(self):
        layout = QVBoxLayout()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout()

        self.stats_label = QLabel("No dataset loaded. Please upload a CSV file.")
        self.stats_label.setFont(QFont("Arial", 12))
        self.stats_label.setWordWrap(True)
        scroll_layout.addWidget(self.stats_label)

        scroll_content.setLayout(scroll_layout)
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        self.stats_tab.setLayout(layout)

    def init_viz_tab(self):
        layout = QVBoxLayout()
        
        # Create a 2x2 grid for charts
        charts_layout = QVBoxLayout()
        
        row1 = QHBoxLayout()
        self.flowrate_canvas = MplCanvas(self, width=5, height=4, dpi=100)
        self.pressure_canvas = MplCanvas(self, width=5, height=4, dpi=100)
        row1.addWidget(self.flowrate_canvas)
        row1.addWidget(self.pressure_canvas)
        
        row2 = QHBoxLayout()
        self.temperature_canvas = MplCanvas(self, width=5, height=4, dpi=100)
        self.type_canvas = MplCanvas(self, width=5, height=4, dpi=100)
        row2.addWidget(self.temperature_canvas)
        row2.addWidget(self.type_canvas)
        
        charts_layout.addLayout(row1)
        charts_layout.addLayout(row2)
        layout.addLayout(charts_layout)
        
        self.viz_tab.setLayout(layout)

    def init_table_tab(self):
        layout = QVBoxLayout()
        
        self.data_table = QTableWidget()
        self.data_table.setColumnCount(5)
        self.data_table.setHorizontalHeaderLabels(['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature'])
        self.data_table.horizontalHeader().setStretchLastSection(True)
        
        layout.addWidget(self.data_table)
        self.table_tab.setLayout(layout)

    def init_history_tab(self):
        layout = QVBoxLayout()
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(['Name', 'Upload Date', 'Equipment Count', 'Action'])
        self.history_table.horizontalHeader().setStretchLastSection(True)
        self.history_table.cellClicked.connect(self.on_history_item_clicked)
        
        layout.addWidget(self.history_table)
        self.history_tab.setLayout(layout)

    def show_auth_dialog(self):
        dialog = AuthDialog(self)
        if dialog.exec_():
            self.token = dialog.token
            self.user = dialog.user
            self.auth_label.setText(f"Logged in as: {self.user['username']}")
            self.login_btn.setVisible(False)
            self.logout_btn.setVisible(True)
            QMessageBox.information(self, "Success", "Logged in successfully!")

    def logout(self):
        try:
            headers = {}
            if self.token:
                headers['Authorization'] = f'Token {self.token}'
            requests.post(f'{API_BASE_URL}/auth/logout/', headers=headers)
        except:
            pass
        
        self.token = None
        self.user = None
        self.auth_label.setText("Not logged in")
        self.login_btn.setVisible(True)
        self.logout_btn.setVisible(False)
        QMessageBox.information(self, "Success", "Logged out successfully!")

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "", "CSV Files (*.csv)"
        )
        if file_path:
            self.selected_file = file_path
            self.file_label.setText(os.path.basename(file_path))
            self.upload_btn.setEnabled(True)

    def upload_file(self):
        if not hasattr(self, 'selected_file'):
            QMessageBox.warning(self, "Warning", "Please select a file first")
            return

        self.upload_btn.setEnabled(False)
        self.upload_btn.setText("Uploading...")

        self.upload_thread = UploadThread(self.selected_file, self.token)
        self.upload_thread.finished.connect(self.on_upload_success)
        self.upload_thread.error.connect(self.on_upload_error)
        self.upload_thread.start()

    def on_upload_success(self, data):
        self.current_dataset = data
        self.upload_btn.setEnabled(True)
        self.upload_btn.setText("Upload & Analyze")
        self.pdf_btn.setEnabled(True)
        
        QMessageBox.information(self, "Success", "File uploaded successfully!")
        
        self.load_dataset_details(data['id'])
        self.load_history()

    def on_upload_error(self, error_msg):
        self.upload_btn.setEnabled(True)
        self.upload_btn.setText("Upload & Analyze")
        QMessageBox.critical(self, "Error", f"Upload failed: {error_msg}")

    def load_history(self):
        try:
            headers = {}
            if self.token:
                headers['Authorization'] = f'Token {self.token}'
            
            response = requests.get(f'{API_BASE_URL}/datasets/', headers=headers)
            if response.status_code == 200:
                datasets = response.json()
                self.display_history(datasets)
        except Exception as e:
            QMessageBox.warning(self, "Warning", f"Could not load history: {str(e)}")

    def display_history(self, datasets):
        self.history_table.setRowCount(len(datasets))
        
        for i, dataset in enumerate(datasets):
            self.history_table.setItem(i, 0, QTableWidgetItem(dataset['name']))
            self.history_table.setItem(i, 1, QTableWidgetItem(dataset['uploaded_at'][:19]))
            self.history_table.setItem(i, 2, QTableWidgetItem(str(dataset['total_count'])))
            
            view_btn = QPushButton("View")
            view_btn.clicked.connect(lambda checked, did=dataset['id']: self.load_dataset_details(did))
            self.history_table.setCellWidget(i, 3, view_btn)

    def on_history_item_clicked(self, row, col):
        if col == 3:  # Action column
            return

    def load_dataset_details(self, dataset_id):
        try:
            headers = {}
            if self.token:
                headers['Authorization'] = f'Token {self.token}'
            
            # Get dataset details
            response = requests.get(f'{API_BASE_URL}/datasets/{dataset_id}/', headers=headers)
            if response.status_code == 200:
                self.current_dataset = response.json()
                self.pdf_btn.setEnabled(True)
                self.display_statistics()
                self.display_table()
                
                # Get chart data
                chart_response = requests.get(f'{API_BASE_URL}/datasets/{dataset_id}/chart_data/', headers=headers)
                if chart_response.status_code == 200:
                    chart_data = chart_response.json()
                    self.display_charts(chart_data)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load dataset: {str(e)}")

    def display_statistics(self):
        if not self.current_dataset:
            return

        stats_text = f"""
        <h2>Dataset: {self.current_dataset['name']}</h2>
        <p><b>Upload Date:</b> {self.current_dataset['uploaded_at'][:19]}</p>
        <p><b>Total Equipment:</b> {self.current_dataset['total_count']}</p>
        
        <h3>Summary Statistics:</h3>
        <ul>
            <li><b>Average Flowrate:</b> {self.current_dataset['avg_flowrate']:.2f}</li>
            <li><b>Average Pressure:</b> {self.current_dataset['avg_pressure']:.2f}</li>
            <li><b>Average Temperature:</b> {self.current_dataset['avg_temperature']:.2f}</li>
        </ul>
        
        <h3>Equipment Type Distribution:</h3>
        <ul>
        """
        
        for eq_type, count in self.current_dataset['equipment_types'].items():
            stats_text += f"<li><b>{eq_type}:</b> {count}</li>"
        
        stats_text += "</ul>"
        
        self.stats_label.setText(stats_text)

    def display_table(self):
        if not self.current_dataset or 'equipment' not in self.current_dataset:
            return

        equipment = self.current_dataset['equipment']
        self.data_table.setRowCount(len(equipment))

        for i, eq in enumerate(equipment):
            self.data_table.setItem(i, 0, QTableWidgetItem(eq['name']))
            self.data_table.setItem(i, 1, QTableWidgetItem(eq['type']))
            self.data_table.setItem(i, 2, QTableWidgetItem(str(eq['flowrate'])))
            self.data_table.setItem(i, 3, QTableWidgetItem(str(eq['pressure'])))
            self.data_table.setItem(i, 4, QTableWidgetItem(str(eq['temperature'])))

    def display_charts(self, chart_data):
        # Flowrate chart
        self.flowrate_canvas.axes.clear()
        self.flowrate_canvas.axes.bar(range(len(chart_data['flowrates'])), 
                                      chart_data['flowrates'], color='#667eea')
        self.flowrate_canvas.axes.set_title('Flowrate Distribution')
        self.flowrate_canvas.axes.set_ylabel('Flowrate')
        self.flowrate_canvas.draw()

        # Pressure chart
        self.pressure_canvas.axes.clear()
        self.pressure_canvas.axes.bar(range(len(chart_data['pressures'])), 
                                      chart_data['pressures'], color='#764ba2')
        self.pressure_canvas.axes.set_title('Pressure Distribution')
        self.pressure_canvas.axes.set_ylabel('Pressure')
        self.pressure_canvas.draw()

        # Temperature chart
        self.temperature_canvas.axes.clear()
        self.temperature_canvas.axes.plot(chart_data['temperatures'], 
                                         marker='o', color='#e74c3c', linewidth=2)
        self.temperature_canvas.axes.set_title('Temperature Trend')
        self.temperature_canvas.axes.set_ylabel('Temperature')
        self.temperature_canvas.axes.grid(True, alpha=0.3)
        self.temperature_canvas.draw()

        # Type distribution pie chart
        self.type_canvas.axes.clear()
        types = list(chart_data['type_distribution'].keys())
        counts = list(chart_data['type_distribution'].values())
        colors = ['#667eea', '#764ba2', '#e74c3c', '#2ecc71', '#f1c40f', '#3498db']
        self.type_canvas.axes.pie(counts, labels=types, autopct='%1.1f%%',
                                  colors=colors[:len(types)])
        self.type_canvas.axes.set_title('Equipment Type Distribution')
        self.type_canvas.draw()

    def download_pdf(self):
        if not self.current_dataset:
            QMessageBox.warning(self, "Warning", "No dataset loaded")
            return

        try:
            headers = {}
            if self.token:
                headers['Authorization'] = f'Token {self.token}'
            
            response = requests.get(
                f"{API_BASE_URL}/datasets/{self.current_dataset['id']}/download_pdf/",
                headers=headers
            )
            
            if response.status_code == 200:
                file_path, _ = QFileDialog.getSaveFileName(
                    self, "Save PDF", 
                    f"{self.current_dataset['name']}_report.pdf",
                    "PDF Files (*.pdf)"
                )
                
                if file_path:
                    with open(file_path, 'wb') as f:
                        f.write(response.content)
                    QMessageBox.information(self, "Success", "PDF downloaded successfully!")
            else:
                QMessageBox.critical(self, "Error", "Failed to download PDF")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error downloading PDF: {str(e)}")


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = ChemicalEquipmentApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
