from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import cv2
import detector
from auth import login_user, register_user
import pandas as pd


# -------- GLASS CARD --------
class GlassCard(QFrame):
    def __init__(self, title, value):
        super().__init__()

        self.setStyleSheet("""
        QFrame {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            border: 1px solid rgba(255,255,255,0.1);
        }
        """)

        layout = QVBoxLayout()

        self.title = QLabel(title)
        self.title.setStyleSheet("color:#94a3b8;")

        self.value = QLabel(value)
        self.value.setStyleSheet("font-size:26px; font-weight:bold; color:white;")

        layout.addWidget(self.title)
        layout.addWidget(self.value)

        self.setLayout(layout)


# -------- LOGIN --------
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Driver AI Login")
        self.setGeometry(500, 200, 400, 350)

        self.setStyleSheet("""
        QWidget {
            background:qlineargradient(x1:0,y1:0,x2:1,y2:1,
            stop:0 #020617, stop:1 #0f172a);
            color:white;
        }

        QLineEdit {
            background:#1e293b;
            padding:12px;
            border-radius:10px;
        }

        QPushButton {
            background:#3b82f6;
            padding:10px;
            border-radius:10px;
        }

        QPushButton:hover {
            background:#2563eb;
        }
        """)

        layout = QVBoxLayout()

        title = QLabel("🚗 DRIVER AI")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:22px; font-weight:bold;")

        self.email = QLineEdit()
        self.email.setPlaceholderText("Email")

        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)

        btn_login = QPushButton("Login")
        btn_register = QPushButton("Register")

        btn_login.clicked.connect(self.login)
        btn_register.clicked.connect(self.open_register)

        layout.addWidget(title)
        layout.addWidget(self.email)
        layout.addWidget(self.password)
        layout.addWidget(btn_login)
        layout.addWidget(btn_register)

        self.setLayout(layout)

    def login(self):
        if login_user(self.email.text(), self.password.text()):
            self.main = MainApp(self.email.text())
            self.main.show()
            self.close()
        else:
            QMessageBox.warning(self, "Error", "Invalid credentials")

    def open_register(self):
        self.reg = RegisterWindow()
        self.reg.show()


# -------- REGISTER --------
class RegisterWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Register")
        self.setGeometry(500, 200, 400, 450)

        layout = QVBoxLayout()

        self.name = QLineEdit(); self.name.setPlaceholderText("Name")
        self.email = QLineEdit(); self.email.setPlaceholderText("Email")
        self.phone = QLineEdit(); self.phone.setPlaceholderText("Phone")

        gender_layout = QHBoxLayout()
        self.male = QRadioButton("Male")
        self.female = QRadioButton("Female")
        self.other = QRadioButton("Other")
        self.male.setChecked(True)

        gender_layout.addWidget(self.male)
        gender_layout.addWidget(self.female)
        gender_layout.addWidget(self.other)

        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)

        btn = QPushButton("Register")
        btn.clicked.connect(self.register)

        for w in [self.name, self.email, self.phone]:
            layout.addWidget(w)

        layout.addLayout(gender_layout)
        layout.addWidget(self.password)
        layout.addWidget(btn)

        self.setLayout(layout)

    def register(self):
        gender = "Male"
        if self.female.isChecked():
            gender = "Female"
        elif self.other.isChecked():
            gender = "Other"

        msg = register_user(
            self.name.text(),
            self.email.text(),
            self.phone.text(),
            gender,
            self.password.text()
        )

        QMessageBox.information(self, "Info", msg)


# -------- DASHBOARD --------
class DashboardPage(QWidget):
    def __init__(self, email):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("Dashboard Overview")
        title.setStyleSheet("font-size:24px; font-weight:bold;")

        grid = QGridLayout()

        self.sleep = GlassCard("Sleeping", "0")
        self.yawn = GlassCard("Yawning", "0")
        self.doze = GlassCard("Dozing", "0")
        self.score = GlassCard("Fatigue Score", "0")

        grid.addWidget(self.sleep, 0, 0)
        grid.addWidget(self.yawn, 0, 1)
        grid.addWidget(self.doze, 1, 0)
        grid.addWidget(self.score, 1, 1)

        layout.addWidget(title)
        layout.addLayout(grid)

        self.setLayout(layout)


# -------- CAMERA --------
class CameraPage(QWidget):
    def __init__(self, email):
        super().__init__()

        self.email = email
        layout = QVBoxLayout()

        self.status = QLabel("SAFE")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("""
            font-size:26px;
            font-weight:bold;
            color:#22c55e;
        """)

        self.video = QLabel()
        self.video.setMinimumSize(1000, 500)
        self.video.setStyleSheet("""
            border-radius:20px;
            border:2px solid #1e293b;
        """)

        layout.addWidget(self.status)
        layout.addWidget(self.video)

        self.setLayout(layout)

        self.cap = cv2.VideoCapture(0)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def update_frame(self):
        ret, frame = self.cap.read()

        frame, status = detector.process_frame(frame, self.email)

        if status == "SLEEPING":
            self.status.setText("🚨 SLEEPING")
            self.status.setStyleSheet("color:red; font-size:26px;")
        elif status == "YAWNING":
            self.status.setText("⚠️ YAWNING")
            self.status.setStyleSheet("color:orange; font-size:26px;")
        elif status == "DOZING":
            self.status.setText("⚠️ DOZING")
            self.status.setStyleSheet("color:yellow; font-size:26px;")
        else:
            self.status.setText("✅ SAFE")
            self.status.setStyleSheet("color:#22c55e; font-size:26px;")

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        img = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)

        self.video.setPixmap(QPixmap.fromImage(img))


# -------- PROFILE --------
class ProfilePage(QWidget):
    def __init__(self, email):
        super().__init__()

        layout = QVBoxLayout()

        self.img = QLabel()
        self.img.setFixedSize(200, 200)
        self.img.setStyleSheet("""
            border-radius:100px;
            border:3px solid #3b82f6;
        """)

        btn = QPushButton("Upload Photo")
        btn.clicked.connect(self.upload)

        layout.addWidget(QLabel(f"User: {email}"))
        layout.addWidget(self.img)
        layout.addWidget(btn)

        self.setLayout(layout)

    def upload(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select Image")

        if file:
            pix = QPixmap(file)
            self.img.setPixmap(pix.scaled(200, 200))


# -------- MAIN APP --------
class MainApp(QWidget):
    def __init__(self, email):
        super().__init__()

        self.setWindowTitle("Driver AI Dashboard")
        self.setGeometry(100, 50, 1300, 750)

        layout = QHBoxLayout()

        sidebar = QVBoxLayout()

        title = QLabel("🚗 DRIVER AI")
        title.setStyleSheet("font-size:18px; font-weight:bold;")

        btn1 = QPushButton("Dashboard")
        btn2 = QPushButton("Camera")
        btn3 = QPushButton("Profile")
        btn4 = QPushButton("Logout")

        sidebar.addWidget(title)
        sidebar.addWidget(btn1)
        sidebar.addWidget(btn2)
        sidebar.addWidget(btn3)
        sidebar.addStretch()
        sidebar.addWidget(btn4)

        self.stack = QStackedWidget()

        self.stack.addWidget(DashboardPage(email))
        self.stack.addWidget(CameraPage(email))
        self.stack.addWidget(ProfilePage(email))

        btn1.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        btn2.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        btn3.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        btn4.clicked.connect(self.close)

        layout.addLayout(sidebar, 1)
        layout.addWidget(self.stack, 4)

        self.setLayout(layout)