"""

Script to generate a .json dictionaries of unique DOIs, their publication dates and their publishers from a CDE-generated database file. 
Supported publishers:
- the Royal Society of Chemistry (RSC) publisher;
- the Elsevier publisher.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def main():
    """
    Main function to run the DOI extractor script. 
    Generates a .json dictionary of unique DOIs, their publication dates and their publishers from a CDE-generated database file. 
    Operates as follows:
    1) Loads a CDE-generated database file containing records;
    2) Extracts DOIs from the records;
    3) Resolves the DOIs to their publishers (RSC or Elsevier);
    4) Optionally extracts the publication date of each paper;
    5) Saves the resulting dictionary of DOIs, publication dates, and publishers as a .json file.
    """

    from pipelineutils import getyorninput

    inputfilename = input('Enter name of CDE-generated database file to extract DOIs from (.json): ')
    inputfilename = inputfilename.replace('.json', '') + '.json' #to ensure .json extension
    outputfilename = input('Enter name of output .json file to save DOI dictionary to: ')
    outputfilename = outputfilename.replace('.json', '') + '.json' #to ensure .json extension

    ifextractdate = getyorninput('Also extract date of paper from records? Y/N: ')

    #load CDE-generated database file
    import json
    with open(inputfilename, 'r') as f:
        records = json.load(f)
    print(f"\nLoaded {len(records)} records from {inputfilename}.") 

    #extract DOIs, ensure unique, and resolve to publishers
    doi_dict = {} #to contain unique DOIs and their publishers
    recordcount = 0 #to track number of records processed
    for record in records:
        recordcount +=1
        if recordcount % 10000 == 0:
            print(f"\nProcessed {recordcount} records")

        #extract doi from record, checking for both 'doi' and 'DOI' keys to ensure case-insensitive matching
        if record.get('doi', None) is not None:
            doi = record.get('doi', None).strip() #to remove any leading/trailing whitespace
        elif record.get('DOI', None) is not None:
            doi = record.get('DOI', None).strip() #to remove any leading/trailing whitespace

        if doi is not None:
            doi = doi.lower() #to ensure case-insensitive uniqueness
            if doi not in doi_dict:
                doi_dict[doi] = {'doi': doi} #initialise entry for this DOI in the dictionary

                #extract date if requested
                if ifextractdate:
                    if record.get('date', None) is not None:
                        date = record.get('date', None).strip() #to remove any leading/trailing whitespace
                        doi_dict[doi]['date'] = date #add date to DOI entry in dictionary
                    elif record.get('Date', None) is not None:
                        date = record.get('Date', None).strip() #to remove any leading/trailing whitespace
                        doi_dict[doi]['date'] = date #add date to DOI entry in dictionary
                        #resolve DOI to publisher
                        if record.get('publisher', None) is not None:
                            if 'rsc' in record.get('publisher', '').lower():
                                doi_dict[doi]['publisher'] = 'rsc'
                            elif 'elsevier' in record.get('publisher', '').lower():
                                doi_dict[doi]['publisher'] = 'elsevier'

                #now DOI stem to resolve publisher if not present in record
                if doi.startswith('10.1039/'):
                    doi_dict[doi]['publisher'] = 'rsc'
                elif doi.startswith('10.1016/'):
                    doi_dict[doi]['publisher'] = 'elsevier'
                else:
                    #now use doi url to query and resolve publisher if not present in record and not resolvable from DOI stem
                    doi_url = f"https://doi.org/{doi}"
                    #open url and see if elsevier or rsc in the resolved url
                    import requests
                    import time
                    try:
                        response = requests.get(doi_url, timeout=10)
                        resolved_url = response.url.lower()
                        if 'rsc' in resolved_url:
                            doi_dict[doi]['publisher'] = 'rsc'
                        elif 'elsevier' in resolved_url:
                            doi_dict[doi]['publisher'] = 'elsevier'
                    except Exception as e:
                        doi_dict[doi]['publisher'] = 'unknown'
                    time.sleep(0.3) #to not overload server with queries

                if 'publisher' not in doi_dict[doi]:
                    doi_dict[doi]['publisher'] = 'unknown'
    print(f"\nExtracted {len(doi_dict)} unique DOIs and their publishers.")

    #save DOI dictionary as .json file
    with open(outputfilename, 'w') as f:
        json.dump(doi_dict, f, indent=4)
    print(f"\nSaved DOI dictionary to {outputfilename}.")


if __name__ == "__main__":
    main()