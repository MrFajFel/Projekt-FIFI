import sys

from PyQt6.QtWidgets import QDialog, QApplication, QMessageBox
from PyQt6.QtCore import Qt, QEvent
from pathlib import Path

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
        # Nie chce focusa stalego
        self.ui.exitButton.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.ui.hideButton.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        # Przycisk wyszukiwania pogody
        self.ui.submitButton.clicked.connect(self.get_users_weather)
        #moj customowy bar :)
        self.ui.titleBar.installEventFilter(self)

        # style = """
        #     QFrame#titleBar { border-image: url("Photos/clear-sky.jpg"); }
        #     QFrame#titleBar QPushButton {
        #         background-color: #2d2d2d;
        #         color: white;
        #         border: none;
        #         border-radius: 4px;
        #         padding: 4px 10px;
        #     }
        #     """
        # self.ui.titleBar.setStyleSheet(style)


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
            QMessageBox.critical(
                self,
                "Error",
                "Could not find this location!")
            return

        try:
            # Wywołujemy funkcję z weather_api.py
            data = get_weather(location)

            # Wyświetlamy dane w interfejsie
            self.ui.temperatureLabel.setText(f'{int(data["temperature"])} °C')
            self.ui.rainLabel.setText(f'Rain: {data["rain"]} mm')
            self.ui.snowLabel.setText(f'Snow: {data["snow"]} cm')
            self.ui.windLabel.setText(f'Wind Speed: {data["wind"]} km/h')
            self.ui.pressureLabel.setText(f'Pressure: {data["pressure"]} hPa')
            self.ui.humidityLabel.setText(f'Humidity: {data["humidity"]}%')
            self.ui.locationLabel.setText(f'{data["location"].title()}, Time: {data["time"]}')
            self.ui.mainWeatherLabel.setText(f'{data["conditions"]}')


            match data["conditions"]:
                case "Clear":
                    photo = "Photos/clear-sky.jpg"
                case "Rainy":
                    photo = "Photos/rainy-sky.jpg"
                case "Snow":
                    photo = "Photos/snowy-sky.jpg"
                case "Fog":
                    photo = "Photos/fog.jpg"
                case _:
                    photo = "Photos/others.jpg"

        

            style = f'QFrame#mainWeatherPhoto {{ border-image: url("{photo}"); border-radius: 20%; }}'
            print(style)
            self.ui.mainWeatherPhoto.setStyleSheet(style)


        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                "Could not find this location!")
            print("Błąd:", error)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion") 
    qss = Path(__file__).parent / "style.qss"
    app.setStyleSheet(qss.read_text(encoding="utf-8"))
    window = Myform()
    sys.exit(app.exec())