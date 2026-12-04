# AI Supply Chain Event Intelligence & Disruption Propagation Engine

## 1. Project Overview

This project focuses on developing an AI-based Supply Chain Event Intelligence and Disruption Propagation Engine for the electronic supply chain domain, specifically covering laptops and mobile phones.

The system uses structured supply chain data and Natural Language Processing (NLP) techniques to identify, classify, and analyze supply chain disruptions from event descriptions.

The main objective is to connect external disruption events with relevant suppliers, facilities, components, products, shipments, and customer orders to support better supply chain visibility and decision-making.

## 2. Project Objectives

- Create and maintain structured electronic supply chain datasets.
- Clean, validate, and process supply chain data using Python and SQL.
- Build an end-to-end data ingestion pipeline.
- Extract organizations, facilities, and geographical locations from event descriptions.
- Classify supply chain events into different event categories.
- Extract severity and temporal information.
- Identify duplicate and similar event descriptions.
- Evaluate NLP extraction and classification results.
- Prepare data and intelligence outputs for disruption analysis.


## 3. Technology Stack

The project uses the following technologies and tools:

| Technology | Purpose |
|---|---|
| Python | Data processing, cleaning, automation, and NLP |
| Pandas | Data manipulation and validation |
| SQL Server | Database creation, storage, and relationship management |
| spaCy | Named Entity Recognition (NER) and text processing |
| Scikit-learn | Event classification and model evaluation |
| TF-IDF | Converting event descriptions into numerical features |
| Logistic Regression | Baseline event classification |
| Geopy | Facility location geocoding |
| VS Code | Python development environment |
| CSV | Dataset storage and data exchange |

### Key Python Libraries

- `pandas`
- `spacy`
- `scikit-learn`
- `geopy`
- `pathlib`
- `re`


## 4. Dataset Description

The project uses eight structured datasets representing different entities in an electronic supply chain.

Each dataset contains 150 records, resulting in a total of 1,200 records.

| Entity | Records | Purpose |
|---|---:|---|
| Suppliers | 150 | Stores supplier information, capabilities, risk ratings, and certifications |
| Facilities | 150 | Stores manufacturing, distribution, and warehouse facility details |
| Components | 150 | Stores electronic component details, costs, and supplier relationships |
| Products | 150 | Stores laptop and mobile product information and Bill of Materials (BOM) details |
| Shipments | 150 | Stores shipment details, transportation modes, and delivery status |
| Events | 150 | Stores supply chain disruption descriptions, event types, severity, and locations |
| Orders | 150 | Stores customer order information, quantities, priorities, and delivery dates |
| Dependencies | 150 | Stores relationships between supply chain entities |

### Dataset Summary

- Total datasets: 8
- Records per dataset: 150
- Total records: 1,200
- Initial missing values: 0
- Initial duplicate records: 0
- Initial duplicate IDs: 0

### Data Sources

The project uses prepared synthetic datasets designed to represent an electronic supply chain scenario. These datasets are used for data engineering, relationship validation, and NLP development.



## 5. Phase 1: Data Modeling and Database Design

### Objective

The objective of Phase 1 was to design the electronic supply chain data model and create structured datasets with appropriate relationships between entities.

### Work Performed

1. Created eight separate datasets representing suppliers, facilities, components, products, shipments, events, orders, and dependencies.
2. Generated 150 records for each dataset.
3. Designed primary keys to uniquely identify records.
4. Created foreign key relationships to connect related entities.
5. Imported the datasets into Microsoft SQL Server.
6. Created database tables and established relationships between them.

### Database Validation

The initial datasets were validated to check data consistency and relationship integrity.

| Validation Check | Result |
|---|---:|
| Total Records | 1,200 |
| Missing Values | 0 |
| Duplicate Rows | 0 |
| Duplicate IDs | 0 |
| Unmatched Relationships | 0 |

### Outcome

Phase 1 successfully established the structured database foundation required for data cleaning, ingestion, NLP processing, and supply chain disruption analysis.


## 6. Phase 2: Data Engineering and Data Processing

### Objective

The objective of Phase 2 was to clean, validate, normalize, and prepare the structured supply chain datasets for further analysis and NLP processing.

### Work Performed

#### 6.1 Data Cleaning
- Inspected all eight datasets using Python and Pandas.
- Checked missing values and duplicate records.
- Validated primary IDs and important fields.
- Checked numerical values such as component costs, lead times, shipment quantities, and freight costs.
- Checked supplier and facility relationships.

#### 6.2 ID and Timestamp Validation
- Validated entity IDs and their uniqueness.
- Normalized event timestamps, order dates, required dates, shipment dispatch dates, and estimated arrival dates.
- Used SQL Server conversion functions such as `TRY_CONVERT()` to validate date and datetime values.

#### 6.3 Facility Geocoding
- Used the Geopy library with the Nominatim geocoding service.
- Converted facility city and country information into geographical coordinates.
- Generated geocoded latitude, longitude, and address fields.

**Geocoding Result:**
- Total facilities: 150
- Successful geocoding records: 150
- Missing geocoded latitude/longitude: 0

Note: Geocoding provides city-level location information and does not guarantee exact building coordinates.

#### 6.4 End-to-End Ingestion Pipeline
- Developed a Python ingestion pipeline using Pandas.
- Loaded the eight source CSV datasets.
- Performed basic validation and whitespace cleaning.
- Exported cleaned datasets into the `Processed` folder.
- Re-read the processed files to verify record counts.

#### 6.5 Data Quality Reporting
- Developed a data quality report.
- Checked missing values, duplicate rows, duplicate IDs, invalid numerical values, and foreign key relationships.
- Exported data quality and relationship quality reports as CSV files.
- Validated dependency relationships separately in SQL Server.

### Final Data Quality Results

| Validation Check | Result |
|---|---:|
| Total Processed Records | 1,200 |
| Missing Values | 0 |
| Duplicate Rows | 0 |
| Duplicate IDs | 0 |
| Unmatched Relationships | 0 |

### Outcome

Phase 2 successfully prepared the structured supply chain datasets for NLP processing. The cleaned datasets and validation reports provide a foundation for the next phase of event intelligence development.


## 7. Phase 3: NLP and Event Intelligence

### Objective

The objective of Phase 3 was to process unstructured supply chain event descriptions using Natural Language Processing (NLP) techniques to extract useful information and identify potential disruptions.

### 7.1 spaCy Pipeline Setup

- Installed the spaCy library.
- Downloaded the `en_core_web_sm` language model.
- Created a basic NLP pipeline.
- Tested tokenization and text processing on supply chain event descriptions.

### 7.2 Named Entity Recognition (NER)

Developed entity extraction scripts to identify important information from event descriptions.

Entities extracted:
- Suppliers / Organizations
- Facilities
- Cities
- Countries

Used a combination of:
- spaCy's built-in Named Entity Recognition.
- Dictionary-based matching against supplier and facility master datasets.
- Custom location matching using facility city and country information.

### 7.3 Event-Type Classification

Developed a baseline event classification model using:

- TF-IDF Vectorizer
- Logistic Regression
- Scikit-learn

The model uses `RawEventText` as input and predicts the corresponding `EventType`.

Evaluation result:
- Test records: 30
- Correct predictions: 30
- Incorrect predictions: 0
- Accuracy: 100%

Note: The dataset is small and synthetic/templated. Therefore, this result does not guarantee the same performance on real-world event descriptions.

### 7.4 Severity and Temporal Extraction

- Analyzed event severity levels: Low, Medium, High, and Critical.
- Extracted numeric duration expressions from event descriptions using regular expressions.
- Inspected structured `DurationEstimateDays` values.
- Identified inconsistencies in severity labels for repeated event descriptions.

### 7.5 Event Deduplication

- Identified exact duplicate event descriptions.
- Used TF-IDF and cosine similarity to identify similar descriptions.
- Applied a similarity threshold of 0.75.
- Compared candidate event pairs based on their locations.
- The location-aware comparison identified 985 candidate pairs, including 66 same-location pairs and 919            different-location pairs. A separate deduplication run identified 404 similar pairs using the TF-IDF similarity threshold of 0.75. These results represent similarity candidates and do not confirm duplicate real-world incidents.
Results:
- Total events: 150
- Duplicate description groups: 36
- Unique event descriptions: 98
- Similarity candidate pairs: 985
- Same-location pairs: 66
- Different-location pairs: 919

Note: Similarity candidate pairs require further investigation and are not automatically confirmed duplicate incidents.

### 7.6 NER Evaluation

Created manually annotated ground-truth data and evaluated entity extraction results.

**Dictionary-Based Extraction:**
- Annotated records: 150
- Extraction Agreement: 100%

**spaCy-Based Extraction with Master-Data-Assisted Label Mapping:**
- Accuracy: 86%
- CITY precision: 1.00
- CITY recall: 0.85
- CITY F1-score: 0.92
- COUNTRY precision, recall, and F1-score: 1.00

Note: Dictionary-based evaluation measures consistency with the master location lists. The spaCy evaluation also uses master-data-assisted label mapping, so neither result represents fully independent real-world model performance.

### Outcome

Phase 3 established a baseline NLP workflow for extracting entities, classifying events, analyzing severity and duration information, and identifying similar event descriptions.


## 8. Project Folder Structure

The project files are organized inside the `Data1` directory.

```text
Data1/
│
├── Processed/
│   ├── components_cleaned.csv
│   ├── dependencies_cleaned.csv
│   ├── events_cleaned.csv
│   ├── facility_cleaned.csv
│   ├── orders_cleaned.csv
│   ├── products_cleaned.csv
│   ├── shipments_cleaned.csv
│   └── supplier_cleaned.csv
│
├── suppliers.csv
├── facilities.csv
├── components.csv
├── products.csv
├── shipments.csv
├── events.csv
├── orders.csv
├── dependencies.csv
├── event_similarity_report.csv
├── spacy_ner_evaluation_report.csv
├── data_quality_summary.csv
├── relationship_quality_report.csv
│
├── ingestion_pipeline.py
├── data_quality_report.py
├── facility_geocoding.py
├── spacy_pipeline.py
├── combined_ner_extraction.py
├── actual_event_classification.py
├── severity_temporal_extraction.py
├── event_deduplication.py
├── evaluate_ner.py
├── evaluate_spacy_ner.py
├── create_ner_ground_truth.py
├── generate_ner_predictions.py
├── spacy_ner_predictions.py
│
└── PROJECT_DOCUMENTATION.md
```

Note: This is a simplified representation of the main project files. Additional Python scripts and generated reports are also maintained in the `Data1` directory.

## 9. Final Results

The project successfully established a baseline data engineering and NLP workflow for electronic supply chain event intelligence.

### Key Achievements

- Created eight structured supply chain datasets containing 1,200 records.
- Designed database tables and validated entity relationships in SQL Server.
- Built a Python-based data ingestion pipeline.
- Performed data cleaning and quality validation.
- Geocoded 150 facility records.
- Developed supplier, facility, city, and country extraction scripts.
- Built a baseline event classification model using TF-IDF and Logistic Regression.
- Implemented severity and temporal information extraction.
- Developed event similarity and deduplication logic.
- Evaluated dictionary-based and spaCy-based NER extraction.

## 10. Project Limitations

- The datasets are synthetic and may not represent all real-world supply chain situations.
- The event classification dataset is relatively small and contains templated descriptions.
- High classification accuracy on this dataset does not guarantee performance on unseen real-world data.
- Dictionary-based extraction depends on the completeness of master datasets.
- spaCy may miss certain location names or assign incorrect entity labels.
- Similarity-based event pairs require additional validation before being treated as duplicate incidents.
- The current ingestion pipeline exports cleaned CSV files but does not automatically load them into SQL Server.
- Severity and duration extraction can be improved to understand more complex natural-language expressions.
- Automated disruption impact propagation and impact estimation across supply chain entities have not yet been implemented.

## 11. Future Improvements

- Train and evaluate NLP models using larger, real-world event datasets.
- Improve entity extraction for suppliers, facilities, components, and locations.
- Improve event classification for ambiguous event descriptions.
- Develop more advanced temporal expression extraction.
- Add confidence-based event deduplication and incident verification.
- Integrate cleaned data directly with SQL Server.
- Build dependency-based disruption impact propagation.
- Estimate the impact of disruptions on components, products, shipments, and customer orders.
- Develop dashboards for supply chain monitoring and decision support.

## 12. Conclusion

The project established a foundation for an AI-based Supply Chain Event Intelligence and Disruption Propagation Engine.

By combining structured data engineering with NLP techniques, the system can identify relevant information from supply chain event descriptions and connect it with supply chain master data.

The completed work provides a starting point for more advanced disruption analysis, impact propagation, and decision-support capabilities.

