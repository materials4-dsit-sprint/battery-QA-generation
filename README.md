# battery-QA-generation

Scripts to handle pipeline to generate battery QA dataset generation.

Scripts:
- datefinder.py - extracts dates and publishers from a JSON of DOIs, and finds how many files and the most recent date
- doiextractor.py - extracts the original DOIs from a ChemDataExtractor-generated database of records
- webscraper_v3.py - retrieves DOIs and/or downloads corresponding HTML/XML files from RSC and Elsevier publishers
- webscraper_v3_filterandstats.py - plots statistics about downloaded corpus of HTML/XMLs and ensures every file is ChemDataExtractor-readable

Utilities:
- pipelineutils.py - contains some utility functions
- visualisers.py - contains some visualisation functions

**Pipeline 1:**
Database > Corpus 1 > QA Dataset 1

**Pipeline 2:**
Corpus 2 > QA Dataset 2
