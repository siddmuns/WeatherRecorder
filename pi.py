import paho.mqtt.client as mqtt
import json
import time
import requests
from datetime import datetime
import socket
from cryptography.fernet import Fernet 

def get_current_weather():
    response = requests.get("https://api.openweathermap.org/data/2.5/weather?lat=43.4474&lon=79.6660&appid=95dadabe6472abb14aa0996898ad065f")
    data = response.json()

    rain_status = False

    for info in data['weather']:
        if info['main'] == 'Rain':
            rain_status = True
            break
    
    temperature_celsius = data['main']['temp'] - 273.15
    current_time = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

    humidity = data['main']['humidity']
    windspeed = data['wind']['speed']
    
    weather_info = {
        "time": current_time,
        "temperature": temperature_celsius,
        "humidity": humidity,
        "rain": rain_status,
        "windspeed": windspeed
    }
    return weather_info

def publish_weather_info(topic, time, value):
    payload = {
        "time": time,
        "ip": ip_address,
        "devicename": "munsif-pi",
        "value": value
    }
    
    json_string = json.dumps(payload)
    byte_json = json_string.encode('utf-8')
    cipher_text = cipher_suite.encrypt(byte_json)
    client.publish(topic, cipher_text) 

cipher_suite = Fernet("Lo0jt22aSyfghRbW2pf2KECrcUTiX4NYAGdwbk0rr1M=")

hostname = socket.gethostname()
ip_address = socket.gethostbyname(hostname)

client = mqtt.Client()
client.connect("broker.hivemq.com", 1883)

publish_counter = 0
while True:
    weather_info = get_current_weather()

    publish_weather_info('59-temperature', weather_info['time'], weather_info['temperature'])
    publish_weather_info('59-humidity', weather_info['time'], weather_info['humidity'])
    publish_weather_info('59-rain', weather_info['time'], weather_info['rain'])
    publish_weather_info('59-windspeed', weather_info['time'], weather_info['windspeed'])

    publish_counter += 1
    if publish_counter == 30:
        print("published")
        publish_counter = 0

    time.sleep(10) 