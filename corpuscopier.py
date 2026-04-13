"""

Script to copy only the allowed papers publisher folders into a 'finalcorpus' folder.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def main():
    """
    Main function to copy allowed papers into a new folder. Operates as follows:
    1) Asks for folder where publisher folders and allowlist are located.
    2) Loads allowlist and retrieves list of allowed filenames;
    3) Copies allowed filenames into a new 'finalcorpus' folder, still separated by publisher.
    """

    import os
    from pipelineutils import getyorninput
    import shutil
    from tqdm import tqdm

    publisherlist = ['rsc', 'elsevier']

    #get input folder name
    folderpath = input('Enter the name of the folder containing the publisher folders and paperallowlist.txt: ')
    allowlistfilename = os.path.join(folderpath, 'paperallowlist.txt')
    finalcorpusfolder = os.path.join(folderpath, 'finalcorpus')
    if not os.path.exists(finalcorpusfolder):
        os.makedirs(finalcorpusfolder)

    #load allowlist and get list of allowed filenames
    allowedfilenames = set()
    with open(allowlistfilename, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                allowedfilenames.add(line.split(',')[0].replace('\'', '').replace('[', ''))

    print(f"Loaded {len(allowedfilenames)} allowed filenames from {allowlistfilename}.")

    copycounter = 0
    #copy allowed files into finalcorpus folder, maintaining publisher subfolders
    for publisher in os.listdir(folderpath):
        if publisher in publisherlist:
            publisherfolder = os.path.join(folderpath, publisher)
            if os.path.isdir(publisherfolder):
                finalpublisherfolder = os.path.join(finalcorpusfolder, publisher)
                if not os.path.exists(finalpublisherfolder):
                    os.makedirs(finalpublisherfolder)
                for filename in tqdm(os.listdir(publisherfolder), desc=f"Copying files for {publisher}"):
                    if filename in allowedfilenames:
                        sourcefile = os.path.join(publisherfolder, filename)
                        destfile = os.path.join(finalpublisherfolder, filename)
                        shutil.copy2(sourcefile, destfile)
                        copycounter += 1
    
    print(f"Copied {copycounter} allowed papers into {finalcorpusfolder}.")
    for pub in publisherlist:
        pubfolder = os.path.join(finalcorpusfolder, pub)
        if os.path.exists(pubfolder):
            numfiles = len([f for f in os.listdir(pubfolder) if os.path.isfile(os.path.join(pubfolder, f))])
            print(f"  {numfiles} files copied for publisher {pub}.")
        else:
            print(f"  No files copied for publisher {pub}.")
    
    #also copy the paperallowlist.txt file into the finalcorpus folder for reference
    shutil.copy2(allowlistfilename, os.path.join(finalcorpusfolder, 'paperallowlist.txt'))


if __name__ == "__main__":
    main()