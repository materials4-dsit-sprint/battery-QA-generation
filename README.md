# battery-QA-generation

Scripts to handle pipeline to generate battery QA dataset generation.


Scripts:
datefinder.py - extracts dates and publishers from a JSON of DOIs
doiextractor.py - extracts the original DOIs from a ChemDataExtractor-generated database of records


Pipeline 1:
Database
V
Corpus 1
V
QA Dataset 1

Pipeline 2:
Corpus 2
V 
QA Dataset 2
