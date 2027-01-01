import os
import sys

from PyQt6.QtWidgets import QDialog, QApplication, QMessageBox
from PyQt6.QtCore import Qt, QEvent
from pathlib import Path
from PyQt6.QtGui import QIcon



from weather_api import get_weather
from layout import Ui_Dialog


if getattr(sys, "frozen", False):      # uruchomione jako .exe
    BASE_DIR = Path(sys.executable).parent
else:                                  # uruchomione jako .py
    BASE_DIR = Path(__file__).parent

os.chdir(BASE_DIR)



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
        self.setWindowTitle("Weather")
        # nie chce focusa stalego
        self.ui.exitButton.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.ui.hideButton.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        # przycisk wyszukiwania pogody
        self.ui.submitButton.clicked.connect(self.get_users_weather)
        # moj customowy bar :)
        self.ui.titleBar.installEventFilter(self)
        self.ui.favoritesLabel.installEventFilter(self)

        path = Path("FavoriteCity.txt")

        if not path.exists():
            path.write_text("", encoding="utf-8") 
        
        with open("FavoriteCity.txt","r",encoding="utf-8") as file:
            fav_location = file.readline()
            if fav_location != "" and fav_location != "Location":
                self.clickFavoritesCount = 1
                self.ui.locationLabel.setText(fav_location)
                self.fav_location(fav_location)
                style = f'QLabel#favoritesLabel {{border-image: url("Photos/Heart.png");}} QLabel#favoritesLabel:hover {{border-image: url("Photos/emptyHeart.png");}}'
                self.ui.favoritesLabel.setStyleSheet(style)
            else:
                self.clickFavoritesCount = 0
                style = f'QLabel#favoritesLabel {{border-image: url("Photos/emptyHeart.png");}} QLabel#favoritesLabel:hover {{border-image: url("Photos/Heart.png");}}'
                self.ui.favoritesLabel.setStyleSheet(style)
            file.close()
        
        self.show()


        
    def eventFilter(self, obj, event):

        if obj == self.ui.favoritesLabel:
            if event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.LeftButton:
                    if self.clickFavoritesCount == 0:
                        text = self.ui.locationLabel.text()
                        location = text.removeprefix('<div style="line-height:80%;">').removesuffix('</div>')
                        print(location)
                        if location != "Location":
                            with open("FavoriteCity.txt","w",encoding="utf-8") as file:
                                file.write(location)
                                style = f'QLabel#favoritesLabel {{border-image: url("Photos/Heart.png");}} QLabel#favoritesLabel:hover {{border-image: url("Photos/emptyHeart.png");}}'
                                self.ui.favoritesLabel.setStyleSheet(style)
                                self.clickFavoritesCount = 1
                                file.close
        
                        else:
                            QMessageBox.critical(self,"Error","There's no Location right now")
                    elif self.clickFavoritesCount == 1:
                        self.clickFavoritesCount = 0
                        with open("FavoriteCity.txt","w",encoding="utf-8") as file:
                            file.write("")
                            style = f'QLabel#favoritesLabel {{border-image: url("Photos/emptyHeart.png");}} QLabel#favoritesLabel:hover {{border-image: url("Photos/Heart.png");}}'
                            self.ui.favoritesLabel.setStyleSheet(style)
                            file.close

                    
        # Tutaj zeby title bar sie ruszal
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

        self.clickFavoritesCount = 0
        style = f'QLabel#favoritesLabel {{border-image: url("Photos/emptyHeart.png");}} QLabel#favoritesLabel:hover {{border-image: url("Photos/Heart.png");}}'
        self.ui.favoritesLabel.setStyleSheet(style)

        # pobieramy tekst wpisany przez użytkownika
        location = self.ui.locationEdit.text().strip()
        
       
        if not location:
            QMessageBox.critical(
                self,
                "Error",
                "Could not find this location!")
            return

        try:
            # wywołuje funkcję z weather_api.py
            data = get_weather(location)

            # wyświetlam dane w interfejsie
            location = data["location"].title()


            self.ui.temperatureLabel.setText(f'{round(data["temperature"])} °C ')
            self.ui.rainLabel.setText(f' {data["rain"]} mm ')
            self.ui.snowLabel.setText(f' {data["snow"]} cm ')
            self.ui.windLabel.setText(f' {data["wind"]} km/h ')
            self.ui.pressureLabel.setText(f'{data["pressure"]} hPa ')
            self.ui.humidityLabel.setText(f' {data["humidity"]}%')
            self.ui.locationLabel.setText(f'<div style="line-height:80%;">{location}</div>')
            self.ui.timeLabel.setText(f'Time: {data["time"][:-3]}')
            self.ui.mainWeatherLabel.setText(f'{data["conditions"]}')
            self.ui.feelLabel.setText(f' {round(data["feelslike"])} °C')
            self.ui.maxmintemperatureLabel.setText(f'  min.{round(data["tempmin"])} max.{round(data["tempmax"])}')


            tmp = round(data["feelslike"])

            if tmp <= 0:
                color = "#2B4C8C"    
            elif tmp <= 8:
                color = "#1F6FA8"      
            elif tmp <= 15:
                color = "#1F8A8A"      
            elif tmp <= 22:
                color = "#4C8C4A"      
            elif tmp <= 28:
                color = "#C7771E"      
            else:
                color = "#A82A2A"      

            self.ui.frameFeel.setStyleSheet(
                f"QFrame#frameFeel {{ background-color: {color}; border-radius: 20px; }}")
            
            hm = data["humidity"]

            if hm < 40:
                color = "#B8862E"      
            elif hm <= 70:
                color = "#2E8B8B"      
            else:
                color = "#2F5F9E"      

            self.ui.frameHumidity.setStyleSheet(
                f"QFrame#frameHumidity {{ background-color: {color}; border-radius: 20px; }}")

            match data["conditions"].lower():
                case "clear":
                    photo = "Photos/clear-sky.jpg"
                case "rainy":
                    photo = "Photos/rainy-sky.jpg"
                case "snow":
                    photo = "Photos/snowy-sky.jpg"
                case "fog":
                    photo = "Photos/fog.jpg"
                case "overcast":
                    photo = "Photos/overcast.png"
                case "partially cloudy":
                    photo = "Photos/partly-cloudy.png"
                case "rain, partially cloudy":
                    photo = "Photos/partlycloudyandrain.jpg"
                case "rain, overcast":
                    photo = "Photos/rainy-sky.jpg"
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



    def fav_location(self,location):
        # wywołuje funkcję z weather_api.py
        data = get_weather(location)

        # wyświetlam dane w interfejsie
        location = data["location"].title()


        self.ui.temperatureLabel.setText(f'{round(data["temperature"])} °C ')
        self.ui.rainLabel.setText(f' {data["rain"]} mm ')
        self.ui.snowLabel.setText(f' {data["snow"]} cm ')
        self.ui.windLabel.setText(f' {data["wind"]} km/h ')
        self.ui.pressureLabel.setText(f'{data["pressure"]} hPa ')
        self.ui.humidityLabel.setText(f' {data["humidity"]}%')
        self.ui.locationLabel.setText(f'<div style="line-height:80%;">{location}</div>')
        self.ui.timeLabel.setText(f'Time: {data["time"][:-3]}')
        self.ui.mainWeatherLabel.setText(f'{data["conditions"]}')
        self.ui.feelLabel.setText(f' {round(data["feelslike"])} °C')
        self.ui.maxmintemperatureLabel.setText(f'  min.{round(data["tempmin"])} max.{round(data["tempmax"])}')

        match data["conditions"].lower():
            case "clear":
                photo = "Photos/clear-sky.jpg"
            case "rainy":
                photo = "Photos/rainy-sky.jpg"
            case "snow":
                photo = "Photos/snowy-sky.jpg"
            case "fog":
                photo = "Photos/fog.jpg"
            case "overcast":
                photo = "Photos/overcast.png"
            case "partially cloudy":
                photo = "Photos/partly-cloudy.png"
            case "rain, partially cloudy":
                photo = "Photos/partlycloudyandrain.jpg"
            case "rain, overcast":
                photo = "Photos/rainy-sky.jpg"
            case _:
                photo = "Photos/others.jpg"

        style = f'QFrame#mainWeatherPhoto {{ border-image: url("{photo}"); border-radius: 20%; }}'
        print(style)
        self.ui.mainWeatherPhoto.setStyleSheet(style)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion") 
    app.setStyleSheet((BASE_DIR / "style.qss").read_text(encoding="utf-8"))
    app.setWindowIcon(QIcon(str(BASE_DIR / "Photos" / "appicon.ico")))
    window = Myform()
    sys.exit(app.exec())