# Prescription Extraction Pipeline

Extracts structured fields from prescription text.

## Fields

- medicine_name
- form
- strength
- dosage
- frequency
- duration
- notes

## Usage

python src/main.py

Input: data/prescription_raw_text_only.json
Output: output/output.json

## Source Files

- main.py
- extractor.py
- preprocess.py
- patterns.py
- utils.py
