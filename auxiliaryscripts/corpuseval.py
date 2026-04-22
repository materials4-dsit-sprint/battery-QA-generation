"""

Script to evaluate a folder containing a corpus of XML/HTML files from:
- the Royal Society of Chemistry (RSC) publisher;
- the Elsevier publisher.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def main():
    """Main function. Takes a folder name and prints:
    1) The number of XML/HTML files in the folder;
    2) The total filesize of the XML/HTML files in the folder;
    3) How many files contain no text;
    4) All of the above broken down by publisher.
    """

    import os
    from tqdm import tqdm
    from pipelineutils import getyorninput

    publishernames = ['rsc', 'elsevier']
    
    foldername = input('Enter name of folder containing publisher folders containing files to evaluate: ')
    emptyfiles = getyorninput('Assess empty files? [Y/n] ')

    total_files = 0
    total_filesize = 0
    total_empty_files = 0
    publisher_files = {} #to track number of files per publisher
    publisher_filesize = {} #to track total filesize per publisher
    publisher_empty_files = {} #to track number of empty files per publisher
    for publisher in os.listdir(foldername):
        if publisher in publishernames:
            publisher_path = os.path.join(foldername, publisher)
            if os.path.isdir(publisher_path):
                publisher_files[publisher] = 0
                publisher_filesize[publisher] = 0
                for filename in tqdm(os.listdir(publisher_path)):
                    if filename.endswith('.xml') or filename.endswith('.html'):
                        total_files += 1
                        publisher_files[publisher] += 1
                        file_path = os.path.join(publisher_path, filename)
                        filesize = os.path.getsize(file_path)
                        total_filesize += filesize
                        publisher_filesize[publisher] += filesize
                        
                        #now assessing if file is empty (contains no text) if user requested this
                        if emptyfiles:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                file_content = f.read()
                                if len(file_content.strip()) == 0:
                                    #print(f"File {file_path} contains no text.")
                                    total_empty_files += 1
                                    if publisher not in publisher_empty_files:
                                        publisher_empty_files[publisher] = 0
                                    publisher_empty_files[publisher] += 1

    print('\nOverall:')
    print(f"Total number of XML/HTML files: {total_files}")
    print(f"Total filesize of XML/HTML files: {total_filesize} bytes / {total_filesize / (1024 * 1024):.2f} MB / {total_filesize / (1024 * 1024 * 1024):.2f} GB")
    if emptyfiles:
        print(f"Total number of empty XML/HTML files: {total_empty_files}")
    for publisher in publisher_files:
        print(f"\nPublisher: {publisher}")
        print(f"  Number of XML/HTML files: {publisher_files[publisher]}")
        print(f"  Total filesize of XML/HTML files: {publisher_filesize[publisher]} bytes / {publisher_filesize[publisher] / (1024 * 1024):.2f} MB / {publisher_filesize[publisher] / (1024 * 1024 * 1024):.2f} GB")
        if emptyfiles:
            empty_files = publisher_empty_files.get(publisher, 0)
            print(f"  Number of empty XML/HTML files: {empty_files}")


if __name__ == "__main__":
    main()