#!/bin/bash

echo "Start quality check of project..."
echo "========================================================"

# --- CONTROL 1: Bash Syntax-check ---
echo "Checking syntax in generate_data.sh..."
# 'bash -n' läser skriptet och letar efter fel utan att köra det
if ! bash -n generate_data.sh; then
    echo "ERROR: Syntaxerrors found in generate_data.sh!"
    exit 1
fi
echo "generate_data.sh is syntactically correct."


# --- CONTROL 2: Glucose logic-check  ---
echo "Checks threshold values for glucose..."
LOW_VAL=$(grep "low_glucose =" app.py | awk -F'= ' '{print $2}')
HIGH_VAL=$(grep "high_glucose =" app.py | awk -F'= ' '{print $2}')

echo "   Low_glucose: $LOW_VAL mmol/L"
echo "   High_glucose: $HIGH_VAL mmol/L"

# Validate if values are missing or zero
if [ -z "$LOW_VAL" ] || [ -z "$HIGH_VAL" ] || [ "$LOW_VAL" == "0" ]; then
    echo "ERROR: Limit values missing or zero in app.py!"
    exit 1
fi

# Validate the logic (low should not be higher or equal to high)
# (awk is used for safe comparison of decimal numbers in Linux)
IS_INVALID=$(awk -v low="$LOW_VAL" -v high="$HIGH_VAL" 'BEGIN {print (low >= high) ? 1 : 0}')
if [ "$IS_INVALID" -eq 1 ]; then
    echo "ERROR: low_glucose can't be higher or equal to high_glucose!"
    exit 1
fi
echo "Glucose logic looks safe."


# --- CONTROL 3: File structure check ---
echo "  Checking that DevOps files exist..."
if [ ! -f "Dockerfile" ] || [ ! -f "requirements.txt" ]; then
    echo "ERROR: Dockerfile or requirements.txt is missing in the project structure!"
    exit 1
fi
echo "All critical DevOps files found."

echo "========================================================"
echo "SUCCESS: All your own checks passed!"
exit 0
