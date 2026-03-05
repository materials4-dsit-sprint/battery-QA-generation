"""

Script to find latest dated paper from a list of papers in a json. 

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def main():
    """
    Main function to execute the script. Operates as follows:
    1) Loads the papers list from a json file;
    2) Finds the latest dated paper in the list;
    3) Retrns the date and the DOI, and the number of papers.
    """

    import json
    from datetime import datetime

    #first ask for the filename and load in the file
    filename = input("Enter the filename of the papers list json: ")
    filename = filename.replace('.json', '') + '.json' #ensure the filename ends with .json
    with open(filename, "r") as f:
        papers = json.load(f)

    #now find the latest dated paper
    latest_date = None
    latest_doi = None
    count = 0
    rsccount = 0
    elscount = 0
    othercount = 0
    for paper in papers:
        count += 1
#        print(papers[paper].get("publisher"))
        if papers[paper].get("publisher") == 'rsc':
            rsccount += 1
        elif papers[paper].get("publisher") == 'elsevier':
            elscount += 1
        else:
            othercount += 1
        date = papers[paper].get("date")
        #normalise the date to a datetime object for comparison
        if date:
            try:
                date = datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                try:
                    date = datetime.strptime(date, "%Y/%m/%d")
                except ValueError:
                    print(f"Warning: Could not parse date '{date}' for paper with DOI {paper}. Skipping this paper.")
                    continue

        if date is not None and (latest_date is None or date > latest_date):
            latest_date = date
            latest_doi = paper
    
    #return the date and the DOI and the count
    if latest_date is not None:
        print(f"The latest dated paper is from {latest_date} with DOI: {latest_doi}")
    else:
        print("No dated papers found in the list.")
    print(f"Total number of papers in the list: {count}")
    print(f"  Number of papers from RSC: {rsccount}")
    print(f"  Number of papers from Elsevier: {elscount}")
    print(f"  Number of papers from other publishers: {othercount}")

if __name__ == "__main__":
    main()