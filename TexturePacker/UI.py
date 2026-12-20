import sys
from PySide6 import QtCore, QtWidgets, QtGui

class Mywidget (QtWidgets.QTableWidget):
    def __init__(self):
        super().__init__()

        #create push button
        self.button = QtWidgets.QPushButton("click me")

        #set up layout
        self.layout =QtWidgets.QVBoxLayout(self)
        self.layout.addWidget(self.button)

        #connect the button to its code
        self.button.clicked.connect(self.showMessage)

    def showMessage(self):
        msgBox = QtWidgets.QMessageBox()
        msgBox.setText("Hello world")
        msgBox.setIcon(QtWidgets.QMessageBox.Information)
        msgBox.setStandardButtons(QtWidgets.QMessageBox.Ok)

        ret = msgBox.exec()

if __name__ == "__main__":
    # Create application instance
    app = QtWidgets.QApplication([])

    # Create and show main widget
    widget = Mywidget()
    widget.resize(300, 200)
    widget.show()

    # Start application event loop
    sys.exit(app.exec())
