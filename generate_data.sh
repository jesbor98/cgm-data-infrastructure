#!/bin/bash

# 1. Genererate random decimal between 2.0 och 15.0
GLUCOSE_VAL=$(awk -v min=2 -v max=15 'BEGIN{srand(); print min+rand()*(max-min)}')
TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

# 2. Save locally in a log file at the Linux server
echo "[$TIMESTAMP] Genererated value: $GLUCOSE_VAL" >> diabetes_sensor.log

# 3. Send value as JSON to our web app via HTTP POST
echo "Sending value $GLUCOSE_VAL mmol/L to the API..."
curl -X 'POST' \
  'http://localhost:8000/api/glucose' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d "{\"value\": $GLUCOSE_VAL}"

echo -e "\nDone!"