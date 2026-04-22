"""

Script to print a sample of a CDE database dictionary in a human readable format to terminal.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def main():
    """
    Overall function to print CDE DB Dict.
    """
    
    from pprint import pprint

    #first load the CDE database
    filename = input("Enter the filename of the CDE database to print first entry of (include the extension, .json/.jsonl/.csv): ")
    if filename.endswith('.jsonl'):
        import jsonlines
        with jsonlines.open(filename) as reader:            
            fulldbdict = [obj for obj in reader]
            dbdict = fulldbdict[0]

    elif filename.endswith('.json'):        
        import json
        with open(filename, "r") as f:
            fulldbdict = json.load(f)
            dbdict = fulldbdict[0]

    elif filename.endswith('.csv'):
        import csv
        with open(filename, "r") as f:
            #load csv into list of dicts where each dictionary keys are taken from the header row of the csv
            reader = csv.DictReader(f)
            fulldbdict = [row for row in reader]
            dbdict = fulldbdict[0]

    #now print the database dictionary
    pprint(dbdict)


if __name__ == "__main__":
    main()