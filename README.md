# Data Ingestion

Automated data ingestion pipeline for sentiment detection.

## Description

- Goal: Create a pipeline for automatic data acquisition and storage that allows for self-improving models
- Purpose: Allow for automated data ingestion and support models that understand user sentiment
- Requirements: Be reusable and configurable by users and maintainable/extensible by other devs

## Tasks

1. Identify a data source
    - High content volume, publicly accessible, and with stable structure
    - Relevant to sentiment analysis (with ratings and metadata)
2. Develop an automated ingestion progress
    - Configurable for and scalable to new sources and endpoints
    - Resilient to changes in formatting and anti-scraping
    - Respectful of rate limits and terms of service
3. Develop the database layer
    - Design a relational schema
    - Balance database normalization with query speed
    - Compatible with SQL analytics and integrate into model pipelines
4. Automate data preprocessing
    - Clean fields and handle missing and malformed values
    - Structure the output using the schema
    - Procedures to verify the data and inspect integrity

## Instructions

- (Recommended) Create a Python virtual environment: `python3 -m venv .venv`
- (Recommended) Activate the virtual environment: `source .venv/bin/activate`
- Install the required dependencies `pip3 install -r requirements.txt`
- Copy the **.env.blank** file to **.env** and enter any secret keys (do not share secret keys!)

## Documentation

Research and development reports are available in [reports](reports).
