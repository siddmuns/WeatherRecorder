import paho.mqtt.client as mqtt
import json
import sys
from cryptography.fernet import Fernet 
import os

cipher_suite = Fernet("Lo0jt22aSyfghRbW2pf2KECrcUTiX4NYAGdwbk0rr1M=")

topic = sys.argv[1]

file_name = f"{topic}.txt"

def on_connect(client, userData, flags, rc):
    client.subscribe(topic)

message_counter = 0
def on_message(client, userData, msg):
    global message_counter

    decrypted_msg = cipher_suite.decrypt(msg.payload)
    weather_info = json.loads(decrypted_msg.decode('utf-8'))

    message_counter += 1

    if message_counter == 30:
        print(weather_info)

        script_dir = os.path.dirname(__file__)  # Directory of the script
        file_path = os.path.join(script_dir, file_name) 

        log_entry = f"{weather_info['time']} {weather_info['value']}\n"

        with open(file_path, "a") as file:
            file.write(log_entry)
        
        weather_conditions(weather_info)

        message_counter = 0


temperature_below_10_count = 0  
wind_above_20_count = 0      
rain_count = 0

def weather_conditions(weather_info):
    global temperature_below_10_count
    global wind_above_20_count
    global rain_count

    if topic == 'temperature':
        if weather_info['value'] < 10:
            temperature_below_10_count += 1
            if temperature_below_10_count == 6:  
                print("WARNING: TEMPERATURE VERY LOW")
                temperature_below_10_count = 0  
        else:
            temperature_below_10_count = 0  

    elif topic == 'windspeed':
        if weather_info['value'] > 20:
            wind_above_20_count += 1
            if wind_above_20_count == 2: 
                print("WARNING: WIND SPEEDS EXTREMELEY FAST")
                wind_above_20_count = 0 
        else:
            wind_above_20_count = 0

    elif topic == 'rain':
        if weather_info['value']:
            rain_count += 1
            if rain_count == 9: 
                print("WARNING: RAIN IS ONGOING")
                rain_count = 0  
        else:
            rain_count = 0 

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect("broker.hivemq.com", 1883)
client.loop_forever()