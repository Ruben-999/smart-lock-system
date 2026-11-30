"""Sends the last event written by smart_lock.py (/tmp/mensagem.txt) as a
WhatsApp message through WhatsApp Web (pywhatkit + pyautogui).

The destination number is read from the WHATSAPP_TO environment variable
(e.g. WHATSAPP_TO=+3519XXXXXXXX).
"""
import os
import time
import pyautogui
import pywhatkit


def custom_log(*args, **kwargs):
    # replaces pywhatkit's default logger, which fails on the Raspberry Pi
    pass


pywhatkit.core.log.log_message = custom_log

destino = os.environ["WHATSAPP_TO"]

try:
    with open("/tmp/mensagem.txt") as f:
        mensagem = f.read()
except FileNotFoundError:
    mensagem = f"Face Autorizada! Bem Vindo\nData e hora: {time.strftime('%d/%m/%Y %H:%M:%S')}"

pywhatkit.sendwhatmsg_instantly(destino, mensagem)
time.sleep(20)               # time for WhatsApp Web to open and type the message
pyautogui.press("enter")
