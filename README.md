# battery-QA-generation

Scripts to handle pipeline to generate battery QA dataset generation.

**Pipeline:**
*CDE Database > Paper Corpus > QA Dataset*

Core Pipeline Scripts:
1. doiextractor.py: extracts the original DOIs from a ChemDataExtractor-generated database of records
2. webscraper_v3.py: retrieves DOIs and/or downloads corresponding HTML/XML files from RSC and Elsevier publishers
3. CDEDBcontextadder.py: adds context to records in a CDE database by searching corpus from which the records were extracted
4. CDEDBwithcontext_toQA.py: generates QA pairs from a CDE database with context added

Auxiliary Scripts:
- contextretrievalstatgatherer.py: gathers statistics about context retrieval for a CDE database
- corpuscopier.py: copies a corpus based on an allowlist
- corpuseval.py: generates brief analysis of a folder containing a corpus of XML/HTML files
- datefinder.py: extracts dates and publishers from a JSON of DOIs, finds how many files are present and finds the most recent date
- dbdictprinter.py: prints a sample of a CDE database to terminal
- questionsampler.py: loads QA dataset, prints statistics and prints a random sample of questions/answers to terminal
- webscraper_v3_filterandstats.py: carries out filtering of a dowloaded corpus of HTML/XML files and plots statistics

Utilities:
- pipelineutils.py - contains utility functions for the pipeline

In order to use the webscraper, an API key must be requested from the Elsevier publisher. In this case, the script expects that the key is stored in a .env file as 'elsevier_api_key'.


*Note:* Script 3 was adapted from code by Z. Li and Script 4 was adapted from code by O. Sierepeklis.
Parts of Script 2 were adapted from code by T. Isazawa.


References:

*Auto-generating question-answering datasets with domain-specific knowledge for language models in scientific tasks*, Z. Li and J. M. Cole, Digital Discovery, 2025,4, 998-1005

*Autogenerating a Domain-Specific Question-Answering Data Set from a Thermoelectric Materials Database to Enable High-Performing BERT Models*, O. Sierepeklis and J. M. Cole, Journal of Chemical Information and Modeling 2025 65 (16), 8579-8592


