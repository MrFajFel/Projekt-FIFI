import sys

from PyQt6.QtWidgets import QDialog, QApplication
from PyQt6.QtCore import Qt, QEvent

from weather_api import get_weather
from layout import Ui_Dialog


class Myform(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
        )

        self.ui = Ui_Dialog()
        self.ui.setupUi(self)

        self.ui.exitButton.clicked.connect(self.close)
        self.ui.hideButton.clicked.connect(self.showMinimized)

        # Przycisk wyszukiwania pogody
        self.ui.submitButton.clicked.connect(self.get_users_weather)
        #moj customowy bar :)
        self.ui.titleBar.installEventFilter(self)

        self.show()



    # moj customowy bar
    def eventFilter(self, obj, event):

        if obj == self.ui.titleBar:

            if event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.LeftButton:
                    self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                    return True

            elif event.type() == QEvent.Type.MouseMove:
                if event.buttons() == Qt.MouseButton.LeftButton:
                    self.move(event.globalPosition().toPoint() - self.drag_position)
                    return True

        return super().eventFilter(obj, event)






    def get_users_weather(self):

        # Pobieramy tekst wpisany przez użytkownika
        location = self.ui.locationEdit.text().strip()

        if not location:
            self.ui.mainWeatherLabel.setText("Wpisz lokalizację!")
            return

        try:
            # Wywołujemy funkcję z weather_api.py
            data = get_weather(location)

            # Wyświetlamy dane w interfejsie
            self.ui.temperatureLabel.setText(f'{data["temperature"]} °C')
            self.ui.rainLabel.setText(f'{data["rain"]} mm')
            self.ui.snowLabel.setText(f'{data["snow"]} cm')
            self.ui.windLabel.setText(f'{data["wind"]} km/h')
            self.ui.pressureLabel.setText(f'{data["pressure"]} hPa')
            self.ui.humidityLabel.setText(f'{data["humidity"]}%')
            self.ui.mainWeatherLabel.setText(f'{data["location"]} {data["time"]}, {data["conditions"]}')

        except Exception as error:
            self.ui.mainWeatherLabel.setText("Nie udało się pobrać pogody.")
            print("Błąd:", error)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Myform()
    sys.exit(app.exec())