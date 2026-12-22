# Indoor IoT Device Localization Using Machine Learning

LoRa setup and data collection.

- Hardware: Arduino Mega 2560 with LoRa shields (1 transmitter, 3 receivers)
- Firmware: `firmware/` (set RECEIVER_ID to 1, 2 or 3)
- Logger: `python collection/logger.py COM11 COM12 COM13`
- Check: `python analysis/check.py`
