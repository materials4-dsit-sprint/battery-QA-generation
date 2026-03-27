# battery-QA-generation

Scripts to handle pipeline to generate battery QA dataset generation.

Core Pipeline Scripts:
1. doiextractor.py - extracts the original DOIs from a ChemDataExtractor-generated database of records
2. webscraper_v3.py - retrieves DOIs and/or downloads corresponding HTML/XML files from RSC and Elsevier publishers
3. CDEDBcontextadder.py - adds context to records in a CDE database by searching corpus from which the records were extracted
4. CDEDBwithcontext_toQA.py - generates QA pairs from a CDE database with context added

Auxiliary Scripts:
- datefinder.py - extracts dates and publishers from a JSON of DOIs, and finds how many files and the most recent date
- dbdictprinter.py - prints a sample of a CDE database to terminal
- questionsampler.py - loads QA dataset, prints statistics and prints a sample of questions/answers to terminal
- webscraper_v3_filterandstats.py - plots statistics about downloaded corpus of HTML/XMLs and ensures every file is ChemDataExtractor-readable

Utilities:
- pipelineutils.py - contains utility functions for the pipeline

**Pipeline:**
CDE Database > Paper Corpus > QA Dataset
