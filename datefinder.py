"""

Script to find latest dated paper from a list of papers in a json.
Also counts number of DOIs in the list, and optionally counts number of papers downloaded from each publisher. 

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk) with some assistance from Claude Sonnet 4.6

"""

from __future__ import annotations

from datetime import date
from pathlib import Path
import sys


ALLOWED_PAPER_EXTENSIONS = {".xml", ".html"}


def count_downloaded_papers(folder: Path, extensions: set[str] | None = None) -> int:
    extensions = extensions or ALLOWED_PAPER_EXTENSIONS
    if not folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder}")
    if not folder.is_dir():
        raise NotADirectoryError(f"Not a folder: {folder}")

    return sum(
        1
        for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() in extensions
    )


def count_downloaded_papers_by_publisher(root_folder: Path) -> dict[str, int]:
    if not root_folder.exists():
        raise FileNotFoundError(f"Folder not found: {root_folder}")
    if not root_folder.is_dir():
        raise NotADirectoryError(f"Not a folder: {root_folder}")

    publisher_folders = [p for p in root_folder.iterdir() if p.is_dir()]
    counts: dict[str, int] = {}
    for publisher_folder in publisher_folders:
        counts[publisher_folder.name] = count_downloaded_papers(publisher_folder)

    return counts

def retrievedatefromfile(paperstring, publisher):
    """
    Function to retrieve the date of a paper from its downloaded XML/HTML file. 
    Operates as follows:
    1) Parses the paperstring to find the date of the paper, using publisher-specific parsing rules;
    2) Returns the date as a string in YYYY-MM-DD format, or None if the date cannot be found or parsed.
    """

    #Note - RSC date retrieval doesn't work
    if publisher == 'rsc':
        if 'citation_publication_date" content="' in paperstring:
            date = paperstring.split('citation_publication_date" content="')[1].split('"')[0]
        else:
            date = 'NA'

    elif publisher == 'elsevier':
        if '<prism:coverDate>' in paperstring:
            date = paperstring.split('<prism:coverDate>')[1].split('</prism:coverDate>')[0]
        else:
            date = 'NA'

    return date


def main():
    """
    Main function to execute the script. Operates as follows:
    1) Loads the papers list from a json file;
    - Optionally retrieves dates from downloaded XML/HTML files if the papers list does not already contain dates;
    2) Finds the latest dated paper in the list;
    3) Returns the date and the DOI, and the number of papers.
    """

    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))

    import json
    from datetime import datetime
    from tqdm import tqdm
    from pipelineutils import loadpaperwithCDE

    #first ask for the folder + filename and load in the file
    download_root: Path | None = None
    foldername = input("Enter the folder where publisher folders live: ")
    download_root = Path(foldername).expanduser()

    filename = input("Enter the filename of the papers list json: ")
    filename = foldername + '/' + filename.replace('.json', '') + '.json' #ensure the filename ends with .json
    with open(filename, "r") as f:
        papers = json.load(f)

    #if retrieving dates from downloaded files, then update the papers dictionary with the retrieved dates
    if papers and papers[next(iter(papers))].get("date") is None:
        print("\nRetrieving dates from downloaded files...")
        for paper in tqdm(papers):
            publisher = papers[paper].get("publisher")
            if publisher is not None:
                safe_doi = paper.replace('/', '_')
                paperfilename = download_root / publisher / f"{safe_doi}.xml"
                if not paperfilename.exists():
                    paperfilename = download_root / publisher / f"{safe_doi}.html"
                if paperfilename.exists():
                    with open(paperfilename, "r", encoding="utf-8") as f:
                        paperstring = f.read()
                    date = retrievedatefromfile(paperstring, publisher)
                    papers[paper]["date"] = date
                else:
                    print(f"Warning: Could not find downloaded file for paper with DOI {paper} in expected location {download_root / publisher / f'{safe_doi}.xml'} or {download_root / publisher / f'{safe_doi}.html'}. Skipping date retrieval for this paper.")
            else:
                print(f"Warning: No publisher information found for paper with DOI {paper}. Skipping date retrieval for this paper.")
        print('Finished retrieving dates from downloaded files.')
        print('Saving updated papers list with retrieved dates to file...')
        with open(filename, "w") as f:
            json.dump(papers, f, indent=4)
        print(f"Finished saving updated papers list with retrieved dates to {filename}.")


    #now find the latest dated paper
    latest_date = None
    latest_doi = None
    count = 0
    rsccount = 0
    elscount = 0
    othercount = 0
    nodatescount = 0
    for paper in tqdm(papers):
        count += 1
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
                    #print(f"Warning: Could not parse date '{date}' for paper with DOI {paper}. Skipping this paper.")
                    nodatescount += 1
                    continue

        if date is not None and (latest_date is None or date > latest_date):
            latest_date = date
            latest_doi = paper


    #return the date and the DOI and the count
    if latest_date is not None:
        print(f"The latest dated paper is from {latest_date} with DOI: {latest_doi}")
    else:
        print("No dated papers found in the list.")
    print(f"\nDOIs in the list:")
    print(f"  ELSEVIER: {elscount}")
    print(f"  RSC: {rsccount}")
    if othercount > 0:
        print(f"  OTHER: {othercount}")
    print(f"  TOTAL: {count}")

    #now count number of papers in each publisher folder and print the counts
    assert download_root is not None
    publisher_counts = count_downloaded_papers_by_publisher(download_root)

    print("\nDownloaded XML/HTML paper files by publisher folder:")
    if not publisher_counts:
        print("  (No publisher subfolders found)")
        return

    total_downloaded = 0
    for publisher, publisher_count in sorted(
        publisher_counts.items(), key=lambda kv: (-kv[1], kv[0].lower())
    ):
        total_downloaded += publisher_count
        print(f"  {publisher.upper()}: {publisher_count}")
    print(f"  TOTAL: {total_downloaded}")
    if nodatescount > 0:
        print(f"  NO DATES: {nodatescount}")


if __name__ == "__main__":
    main()