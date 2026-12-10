#Этот файл ерунда; я сделаю интерфецс с HTML позже
import sys 
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout) 
class Greeter(QWidget): 
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Приветствие")
        self.resize(1080, 720)

        #элементы интерфейса
        self.label = QLabel("Введите имя:") 
        self.edit = QLineEdit() 
        self.button = QPushButton("Поздороваться")

        #компоновка
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.edit)
        layout.addWidget(self.button)
        self.setLayout(layout)

        #связь сигнала со слотом
        self.button.clicked.connect(self.say_hello)

    def say_hello(self): 
        name = self.edit.text().strip() 
        if name: 
            self.label.setText(f"Привет, {name}!") 
        else: 
            self.label.setText("Вы не ввели имя") 
                
if __name__ == "__main__": 
    app = QApplication(sys.argv) 
    window = Greeter() 
    window.show() 
    sys.exit(app.exec_())

#Использовать QT designer, собрать главную страницу