"""

Script to filter, extract and visualise statistics about papers downloaded by webscraper_v3.py, 
for Elsevier and RSC publishers.
Filters out unwanted or incomplete papers from a folder of downloaded papers and returns an allowlist of DOIs.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def isincomplete(paperstring):
    """
    Checks if a paper is incomplete.
    Returns True if paper is incomplete, False otherwise.
    """

    #RSC case
    if "(Note: The full text of this document is currently only available in the" in paperstring:
        return True

    #Elsevier case
    elif "<xocs:rawtext" in paperstring:
        return True

    return False


def isnotfullpaper(paperstring, folder):
    """
    Checks articletype, if a paper is a full paper and not a review.
    Returns True if paper is not a full paper, False if it is.
    """

    preelsarticletypelist = ['fla', 'sco']
    elsarticletypelist = []
    for i in preelsarticletypelist:
        i = i.upper()
        i = i + ' (Els)'
        elsarticletypelist.append(i)
    prerscarticletypelist = ['Paper', 'Communication', 'Research Article', 'Edge Article']
    rscarticletypelist = []
    for i in prerscarticletypelist:
        i = i + ' (RSC)'
        rscarticletypelist.append(i)

    #Elsevier
    if folder == 'elsevier':

        if f"<xocs:document-subtype>" in paperstring:
            articletypestring = paperstring.split(f"<xocs:document-subtype>")[1].split("</xocs:document-subtype>")[0]
            articletypestring = articletypestring.upper()
            articletype = articletypestring + ' (Els)'
        else:
            articletype = 'NA'
        
        allowedpapertype = False
        for atype in elsarticletypelist:
            if articletype == atype:
                allowedpapertype = True

        #now swap acronym for full articletype name
        # fla -> Full Length Article, sco -> Short Communication, rev -> Review
        if articletype.startswith('FLA'):
            articletype = 'Full Length Article (Els)'
        elif articletype.startswith('SCO'):
            articletype = 'Short Communication (Els)'
        elif articletype.startswith('REV'):
            articletype = 'Review (Els)'
        elif articletype.startswith('DIS'):
            articletype = 'Discussion (Els)'
        elif articletype.startswith('CHP'):
            articletype = 'Book Chapter (Els)'
        elif articletype.startswith('ERR'):
            articletype = 'Errata (Els)'
        elif articletype.startswith('EDI'):
            articletype = 'Editorial (Els)'
        elif articletype.startswith('NWS'):
            articletype = 'News (Els)'
        elif articletype.startswith('CNF'):
            articletype = 'Conference Abstract (Els)'
        elif articletype.startswith('DAT'):
            articletype = 'Data Article (Els)'
        elif articletype.startswith('COR'):
            articletype = 'Correspondence (Els)'
        elif articletype.startswith('PRE'):
            articletype = 'Product Review (Els)'
        elif articletype.startswith('CRP'):
            articletype = 'Case Report (Els)'

        if not allowedpapertype:
            return True, articletype

    #RSC        
    elif folder == 'rsc':
        articletype = 'RSC'  #default
        if '(Note: The full text of this document is currently only available in the' in paperstring:
            return True, articletype
        
        if "<div class=\"article_info\">" in paperstring:
            #extract the string in brackets after Article Type:
            articletypestring = paperstring.split("<div class=\"article_info\">")[1].split("</div>")[0]
            #select the part in brackets after </a>
            articletype = articletypestring.split("</a>")[1].split("(")[1].split(")")[0].strip() + ' (RSC)'
            
        allowedpapertype = False
        for atype in rscarticletypelist:
            if articletype == atype:
                allowedpapertype = True

        if not allowedpapertype:
            return True, articletype

    return False, articletype


def istoobig(paperpath):
    """
    Checks if a paper is too big (e.g., exceeds a certain file size).
    Returns True if paper is too big, False otherwise.
    """

    import os

    thresholdsize = 1000000
    filesize = os.path.getsize(paperpath)

    if filesize > thresholdsize:
        return True

    return False


def loadpaperfromfolder(paperpath):
    """
    Loads a paper at a specified path from a folder of downloaded papers.
    """

    with open(paperpath, 'r') as f:
        paper = f.read()

    return paper


def savepaperlist(paperlist, outputfilename):
    """
    Saves a list of papers to a text file.
    """
    with open(outputfilename, 'w') as f:
        for paper in paperlist:
            f.write(f"{paper}\n")

    print(f"\nSaved paper list to {outputfilename}.")


def importwebscrapedjson(filename):
    """
    Function to import a JSON file of webscraped papers and return as a dictionary.
    """
    import json

    with open(filename, 'r') as f:
        data = json.load(f)

    return data


def collectyearstats(data):
    """
    Function to collect statistics on number of papers per year from imported data.
    """

    from collections import Counter

    years = []

    for record in data:
        years.append(data[record]['searchmetadata']['date'][0:4])  # Extract year from date string and append to list

    print(data[list(data.keys())[-1]])

    year_counts = Counter(years)

    return year_counts


def collectyearstatslist(paperlist):
    """
    Function that collects numbers of papers by year from a list of papers, total and by publisher.
    """

    from collections import Counter
    years = []
    rsc_years = []
    elsevier_years = []

    for paper in paperlist:
        year = paper[2][0:4] if paper[2] != 'NA' else 'NA'
        years.append(year)
        if paper[1] == 'rsc':
            rsc_years.append(year)
        elif paper[1] == 'elsevier':
            elsevier_years.append(year)
    
    year_counts = Counter(years)
    rsc_year_counts = Counter(rsc_years)
    elsevier_year_counts = Counter(elsevier_years)

    return year_counts, rsc_year_counts, elsevier_year_counts


def plotpapersbyyear(year_counts, rsc_year_counts, elsevier_year_counts, folderpath, figname, largestfullyear, yearrange):
    """
    Function to plot number of papers per year as a bar chart.
    For each year plots total and by publisher.
    """

    import matplotlib.pyplot as plt

    #years = sorted(year_counts.keys())
    #years = list(range(int(yearrange[0]), int(yearrange[1])+1))
    years = list(range(int(yearrange[0]), int(2027)))

    #if year not present in rsc or elsevier counts, set to 0
    rsc_counts = [rsc_year_counts.get(str(year), 0) for year in years]
    elsevier_counts = [elsevier_year_counts.get(str(year), 0) for year in years]

    #plot rsc and elsevier stacked bars, so total is sum of both
    plt.bar(years, rsc_counts, label='RSC')
    plt.bar(years, elsevier_counts, label='Elsevier', bottom=[i for i in rsc_counts])
    plt.legend(loc = 'upper left')
    #limit y axis to largest yearly total in full list rounded to nearest 1000 (rounds up)
    if largestfullyear > 4000:
        plt.ylim(0, largestfullyear + (1000 - largestfullyear % 1000))
    elif largestfullyear > 100:
        plt.ylim(0, largestfullyear + (10 - largestfullyear % 10))
    else:
        plt.ylim(0, largestfullyear)
    plt.xlabel('Year')
    plt.ylabel('Number of Papers')
    plt.title('Number of Papers per Year')
    #ticks only at years that are divisible by 5, up to 2026
    plt.xticks([year for year in years if year % 5 == 0], [str(year) for year in years if year % 5 == 0], rotation=45)
    #plt.xticks(years, [str(y) for y in years], rotation=45)
    plt.tight_layout()

    #save figure
    plt.savefig(folderpath+'/papersbyyear_'+figname+'.png', dpi = 300)
    plt.close()


def plotfilesizebarchart(paperlist, folderpath, figname, largestfilesizefreqin):
    """
    Takes a list of papers and plots a bar chart of the filesize distribution.
    """

    import os
    import numpy as np
    
    #loops through paperlist, gets filesize of each paper
    for paper in paperlist:
        filename = paper[0]
        folder = paper[1]
        paperpath = folderpath + '/' + folder + '/' + filename
        filesize = os.path.getsize(paperpath)
        paper.append(filesize)  #append filesize to paper list entry

    sizedata = [paper[4] for paper in paperlist]
    
    #get histogram data to find largest frequency for y limit
    bins, bin_edges = np.histogram(sizedata, bins=40, range=(0,2000000))
    largestfilesizefreqout = bins.max()
    largestfilesizefreq = max(largestfilesizefreqin, largestfilesizefreqout)

    #now plot the bar chart
    import matplotlib.pyplot as plt
    import numpy as np
    plt.hist(sizedata, bins=40, range=(0,2000000))
    plt.xlabel('File Size (bytes)')
    plt.ylabel('Number of Papers')
    plt.title('File Size Distribution')
    if largestfilesizefreq > 25:
        plt.ylim(0, largestfilesizefreq + (10 - largestfilesizefreq % 10))
    elif largestfilesizefreq <= 25:
        plt.ylim(0, largestfilesizefreq)
    plt.tight_layout()
    plt.savefig(folderpath+'/papersbysize_'+figname+'.png', dpi = 300)
    plt.close()

    return largestfilesizefreqout


def group_small_types(articletypestats, catstoexcludefromgrouping = []):
    """
    A function to group smaller article types into 'Other' if they are less than 2% of total.
    Excludes specified allowed article types from grouping.
    """
    total = sum(articletypestats.values())
    threshold = 0.02 * total
    new_stats = {}
    other_count = 0
    atypelist = []
    for atype, count in articletypestats.items():
        if atype not in atypelist:
            atypelist.append(atype)
        if count < threshold and atype not in catstoexcludefromgrouping:
            other_count += count
        else:
            new_stats[atype] = count
    if other_count > 0:
        new_stats['Other'] = other_count

    return new_stats, atypelist


def plotarticletypepiechartsbypublisher(fullarticletypestats, allowarticletypestats, folderpath, iffiltering):
    """
    Function to plot side by side pie charts of article types for elsevier articles, one for full list one for allowlist.
    """

    import matplotlib.pyplot as plt
    import numpy as np

    filtering = iffiltering
    if not filtering:        
        print("Filtering not carried out so plotting a single pie chart of article types for full list.")

    #first group smaller article types into 'Other' if less than 2% of total
    allowarticletypestats_notuse, articletypelist = group_small_types(allowarticletypestats)
    fullarticletypestats, fullgroupedarticletypelist = group_small_types(fullarticletypestats, articletypelist)

    #creating label and sector size lists
    full_labels = list(fullarticletypestats.keys())
    full_sizes = list(fullarticletypestats.values())
    full_total = sum(full_sizes)
    if filtering:
        allow_labels = list(allowarticletypestats.keys())
        allow_sizes = list(allowarticletypestats.values())
        allow_total = sum(allow_sizes)

    # create a consistent color mapping for all labels appearing in either pie
    all_labels = list(full_labels)
    cmap = plt.get_cmap('tab20')  # choose a colormap with enough distinct colors
    colors_for_all = [cmap(i) for i in range(len(all_labels))]
    color_map = dict(zip(all_labels, colors_for_all))

    full_colors = [color_map[l] for l in full_labels]
    if filtering:
        allow_colors = [color_map[l] for l in allow_labels]
        
    
    #calculations to allow lines to be superimposed on pie chart to separate the final and first sectors, and the final lower case and first upper case paper types
    #first find the angle of the line separating the final and first sectors in each pie chart
    full_cumsum = np.cumsum(full_sizes)
    full_total = full_cumsum[-1]
    full_angle = 360.0 * full_cumsum[-1] / full_total
    full_angle_rad = np.deg2rad(full_angle+90) #convert to radians
    
    if filtering:
        #same for allow list
        allow_cumsum = np.cumsum(allow_sizes)
        allow_total = allow_cumsum[-1]
        allow_angle = 360.0 * allow_cumsum[-1] / allow_total
        allow_angle_rad = np.deg2rad(allow_angle+90)

    #calculations to separate the Elsevier and RSC sectors of the pie chart
    #find the index of the last elsevier label in each pie chart
    for label in full_labels:
        if ('Els') in label:
            last_els_full = label
    last_els_full_index = full_labels.index(last_els_full)
    full_angle2 = 360.0 * full_cumsum[last_els_full_index] / full_total
    full_angle2_rad = np.deg2rad(full_angle2+90) #convert to radians

    if filtering:
        #same for allow list
        for label in allow_labels:
            if ('Els') in label:
                last_els_allow = label
        last_els_allow_index = allow_labels.index(last_els_allow)
        allow_angle2 = 360.0 * allow_cumsum[last_els_allow_index] / allow_total
        allow_angle2_rad = np.deg2rad(allow_angle2+90)

    if filtering:
        #creating plot containing two pie chart subplots for allow and full lists
        fig, (ax1, ax2) = plt.subplots(1, 2)
        
        ax1.pie(full_sizes, colors=full_colors, startangle=90, textprops ={'fontsize': 6})
        #ax1.pie(full_sizes, labels=full_labels, colors=full_colors, autopct=lambda pct: str(int(round(pct * full_total / 100.0))), startangle=90, textprops ={'fontsize': 6})
        ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
        ax1.set_title('Full List', y=0.78)

        ax2.pie(allow_sizes, colors=allow_colors, startangle=90, textprops ={'fontsize': 6})
        #ax2.pie(allow_sizes, labels=allow_labels, colors=allow_colors, autopct=lambda pct: str(int(round(pct * allow_total / 100.0))), startangle=90, textprops ={'fontsize': 6})
        ax2.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
        ax2.set_title('Allow List', y=0.78)

        #draw superimposed lines
        ax1.plot([0, np.cos(full_angle_rad)], [0, np.sin(full_angle_rad)], color='black', linewidth=2)
        ax2.plot([0, np.cos(allow_angle_rad)], [0, np.sin(allow_angle_rad)], color='black', linewidth=2)

        #draw lines
        ax1.plot([0, np.cos(full_angle2_rad)], [0, np.sin(full_angle2_rad)], color='black', linewidth=2)
        ax2.plot([0, np.cos(allow_angle2_rad)], [0, np.sin(allow_angle2_rad)], color='black', linewidth=2)

        # build a single legend placed to the centre-left outside the subplots
        from matplotlib.patches import Patch
        handles = [Patch(facecolor=color_map[label], label=label) for label in all_labels]
        # move subplots right to make room for the legend at the left
        fig.subplots_adjust(left=0.28, right=0.98, top=0.92, bottom=0.06)
        # place legend centred on the left outside the axes area; tweak bbox_to_anchor x for more/less space
        fig.legend(handles, [h.get_label() for h in handles],
                   loc='center left', bbox_to_anchor=(0, 0.5),
                   fontsize='x-small', frameon=False)

        fig.suptitle('Article Types Distributions', fontsize=14, fontweight='bold', x = 0.55, y=0.88)
        plt.savefig(folderpath + '/papersbyarticletype_piecharts.png', dpi=300, bbox_inches='tight')
    
    elif not filtering:
        #plot single pie chart for full list
        #pie chart with full list, equal aspect ratio
        plt.pie(full_sizes, colors=full_colors, startangle=90, textprops ={'fontsize': 6})
        plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
        plt.title('Article Types Distribution')

        #now superimposing the lines on the charts
        plt.plot([0, np.cos(full_angle_rad)], [0, np.sin(full_angle_rad)], color='black', linewidth=2)

        #now superimposing the lines separating Elsevier and RSC sectors on the charts
        plt.plot([0, np.cos(full_angle2_rad)], [0, np.sin(full_angle2_rad)], color='black', linewidth=2)

        #now add legend
        from matplotlib.patches import Patch
        handles = [Patch(facecolor=color_map[label], label=label) for label in all_labels]
        plt.legend(handles, [h.get_label() for h in handles],
                     loc='center left', bbox_to_anchor=(1, 0.5),
                     fontsize='x-small', frameon=False)
    
        plt.savefig(folderpath + '/papersbyarticletype_piechart.png', dpi=300, bbox_inches='tight')


def loadlists(folderpath):
    """
    Loads previously saved lists from text files in folderpath, if they exist. 
    Returns the lists as a tuple. If they aren't found, returns empty lists.
    """

    paperfulllist = []
    paperallowlist = []
    readererrorlist = []
    try:
        with open(folderpath+'/readererrorlist.txt', 'r') as f:
            print('Loading reader error list...')
            for line in f:
                line = line.strip()
                parts = line.strip("[]").split(", ")
                papername = parts[0].strip("'")
                folder = parts[1].strip("'")
                date = parts[2].strip("'")
                articletype = parts[3].strip("'")
                readererrorlist.append([papername, folder, date, articletype])
    except:
        print("No reader error list found.")
        readererrorlist = []

    try:
        with open(folderpath+'/paperfulllist.txt', 'r') as f:
            print('Loading full paper list...')
            for line in f:
                line = line.strip()
                parts = line.strip("[]").split(", ")
                papername = parts[0].strip("'")
                folder = parts[1].strip("'")
                date = parts[2].strip("'")
                articletype = parts[3].strip("'")
                paperfulllist.append([papername, folder, date, articletype])
    except:
        print("No full paper list found.")
        paperfulllist = []

    try:
        with open(folderpath+'/paperallowlist.txt', 'r') as f:
            print('Loading paper allow list...')
            for line in f:
                line = line.strip()
                parts = line.strip("[]").split(", ")
                papername = parts[0].strip("'")
                folder = parts[1].strip("'")
                date = parts[2].strip("'")
                articletype = parts[3].strip("'")
                paperallowlist.append([papername, folder, date, articletype])
    except:
        print("No allow list found so assuming no filtering was carried out.")
        paperallowlist = []

    return paperfulllist, paperallowlist, readererrorlist


def loadstats(folderpath):
    """
    Loads previously saved stats from text files in folderpath, if they exist.
    Returns the stats as a dictionary. If they aren't found, returns an empty dictionary.
    """

    filteringstats = {}
    try:
        with open(folderpath+'/filteringstats.txt', 'r') as f:
            for line in f:
                if line.startswith("Filtering stats:"):
                    continue
                elif line.strip() == "":
                    continue
                else:
                    statname = line.split(":")[0].strip()
                    statvalue = int(line.split(":")[1].strip())
                    filteringstats[statname] = statvalue
    except:
        pass

    return filteringstats


def main():
    """
    Main function to filter and extract statistics from webscraped JSON files.

    It operates as follows:
    1) For each folder,
    - load paper and create doc object/read paper with CDE
    - extract date
    - add doi, publisher and year to full list dict
    2) If doesn't fail tests or show reader error then also add to allow list
    3) Optionally perform filtering by date and remove duplicates that overlap with some second corpus
    4) Save full list, allow list
    5) From lists, calculate stats and print
    6) Plot full list, allow list by year and by publisher
    """
    
    import os
    from tqdm import tqdm
    from pipelineutils import getyorninput

    #get folderpath
    folderpath = input("Enter the path to the folder of downloaded papers to filter and gather statistics about: ")

    loadprev = getyorninput("\nLoad previously saved paper lists and stats? Y/N: ")
    if loadprev:
        needsprocessing = True
        
        #load stats and allow/full lists
        print('Loading previously saved full and allow paper lists...')
        paperfulllist, paperallowlist, readererrorlist = loadlists(folderpath)
        if len(paperfulllist) == 0:
            print('No previously saved full paper list found, will need to process papers in folder to create this list.')
            exit()
        elif len(paperallowlist) > 0:
            filtering = True
        else:
            filtering = False
        count = len(paperfulllist) + len(readererrorlist)
        
        if filtering:
            print('Loading previously saved filtering stats...')
        else:
            print('Loading previously saved reader error stats...')

        filteringstats = loadstats(folderpath)

        filteringstats['totalpapers'] = count
        filteringstats['allowedpapers'] = len(paperallowlist)
        filteringstats['readererrors'] = len(readererrorlist)
        
        needsprocessing = getyorninput("\nContinue processing with these as a checkpoint? Y/N: ")

    elif not loadprev:
        needsprocessing = True

    if needsprocessing:
        if not loadprev:
            print('\nNo previously saved lists or stats loaded, starting fresh processing of papers in folder.')
            filtering = getyorninput("\nPerform filtering of papers? Y/N: ")
            paperfulllist = [] #list of papers with no reader error
            paperallowlist = []
            readererrorlist = [] #list of papers with reader errors
            filteringstats = {'totalpapers': 0,
                          'readererrors': 0,
                          'incompletepapers': 0,
                          'notfullpapers': 0,
                          'toobigpapers': 0,
                          'disalloweddatepapers': 0,
                          'duplicatepapers': 0,
                          'allowedpapers': 0}
            count = 0
        
        already_processed = {p[0] for p in paperfulllist} | {p[0] for p in readererrorlist}
        
        if filtering:
            print('\nWill perform filtering and calculate statistics.')
        else:
            print('\nWill only calculate statistics with no filtering.')
        
        #cycle through files in publisher folders in folderpath and check they end in '.xml' or '.html'
        from pipelineutils import loadpaperwithCDE
        for folder in ['elsevier', 'rsc']:
            if not os.path.exists(folderpath+'/'+folder):
                print(f"Folder {folderpath+'/'+folder} does not exist, skipping...")
                continue
            paperlist = os.listdir(folderpath+'/'+folder)

            for paper in tqdm(paperlist, desc=f'Processing papers in {folder} folder', unit='paper'):
                if paper in already_processed:
                    continue
                count += 1
                if count % 500 == 0 and count > 0:
                    #print current filtering stats
                    if filtering:
                        print("\nFiltering stats:")
                    else:
                        print("\nReader error stats:")
                    print(f"  Total papers processed with no reader error: {filteringstats['totalpapers']}")
                    print(f"  Reader errors: {filteringstats['readererrors']}")
                    if filtering:
                        print(f"  Incomplete papers: {filteringstats['incompletepapers']}")
                        print(f"  Not allowed/full papers: {filteringstats['notfullpapers']}")
                        print(f"  Too big papers: {filteringstats['toobigpapers']}")
                        print(f"  Disallowed date papers: {filteringstats['disalloweddatepapers']}")
                        print(f"  Duplicate papers: {filteringstats['duplicatepapers']}")
                        print(f"  Papers allowed: {filteringstats['allowedpapers']}")
                    #save statistics to text file
                    statsfilename = folderpath + '/filteringstats.txt'
                    with open(statsfilename, 'w') as f:
                        if filtering:
                            f.write("Filtering stats:\n")
                        else:
                            f.write("Reader error stats:\n")
                        f.write(f"totalpapers: {filteringstats['totalpapers']}\n")
                        f.write(f"readererrors: {filteringstats['readererrors']}\n")
                        if filtering:
                            f.write(f"incompletepapers: {filteringstats['incompletepapers']}\n")
                            f.write(f"notfullpapers: {filteringstats['notfullpapers']}\n")
                            f.write(f"toobigpapers: {filteringstats['toobigpapers']}\n")
                            f.write(f"disalloweddatepapers: {filteringstats['disalloweddatepapers']}\n")
                            f.write(f"duplicatepapers: {filteringstats['duplicatepapers']}\n")
                            f.write(f"allowedpapers: {filteringstats['allowedpapers']}\n")

                    #save current list to text file
                    if filtering:
                        outputfilename = folderpath+'/paperallowlist.txt'
                        savepaperlist(paperallowlist, outputfilename.replace('.txt', '')+'.txt')
                    outputfilename = folderpath+'/paperfulllist.txt'
                    savepaperlist(paperfulllist, outputfilename.replace('.txt', '')+'.txt')
                    savepaperlist(readererrorlist, folderpath+'/readererrorlist.txt')

                #carry out filtering and stats collection
                if paper.endswith('.xml') or paper.endswith('.html'):
                    paperpath = folderpath+'/'+folder+'/'+paper
                    paperstring = loadpaperfromfolder(paperpath)
                    d, error_read = loadpaperwithCDE(paperpath, suppressreadout = True)
                    if not error_read:
                        filteringstats['totalpapers'] += 1
                        try:
                            date = d.metadata.date.replace('/', '-')
                            year = date[0:4] if date else 'NA'
                        except:
                            date = 'NA'
                            year = 'NA'
                        del d
                        notfullpaperbool, articletype = isnotfullpaper(paperstring, folder)
                        paperfulllist.append([paper, folder, date, articletype])
                        if filtering:
                            if notfullpaperbool:
                                filteringstats['notfullpapers'] += 1
                                continue
                            if isincomplete(paperstring):
                                filteringstats['incompletepapers'] += 1
                                continue
                            if istoobig(paperpath):
                                filteringstats['toobigpapers'] += 1
                                continue
                        #add to list of filenames of papers that pass the filter
                        filteringstats['allowedpapers'] += 1
                        paperallowlist.append([paper, folder, date, articletype])
                    else:
                        filteringstats['readererrors'] += 1
                        readererrorlist.append([paper, folder, 'NA', 'NA'])


    #if filtering by date
    if getyorninput("\nFilter papers by date? Y/N: "):
        from datetime import datetime
        dateformat = "%Y-%m-%d"
        startdateinput = input("Enter start date in format YYYY-MM-DD: ")
        enddateinput = input("Enter end date in format YYYY-MM-DD: ")
        print(f"\nFiltering to only include papers with dates on or after {startdateinput} and before {enddateinput}...")
        print(f"Number of papers before date filtering: {len(paperallowlist)}")
        try:
            startdate = datetime.strptime(startdateinput, dateformat)
            enddate = datetime.strptime(enddateinput, dateformat)
            if startdate > enddate:
                print("Start date is after end date, skipping date filtering.")
            else:
                #filter paperallowlist by date
                new_paperallowlist = []
                if filteringstats.get('disalloweddatepapers') is None:
                    filteringstats['disalloweddatepapers'] = 0
                for paper in paperallowlist:
                    try:
                        paperdate = datetime.strptime(paper[2], dateformat)
                        if startdate <= paperdate < enddate:
                            new_paperallowlist.append(paper)
                        else:
                            filteringstats['disalloweddatepapers'] += 1
                    except:
                        filteringstats['disalloweddatepapers'] += 1
                paperallowlist = new_paperallowlist
        except:
            print("Invalid date format, skipping date filtering.")
        print(f"Number of papers after date filtering: {len(paperallowlist)}")


    #remove duplicates
    if getyorninput("\nRemove papers that overlap with a second corpus? Y/N: "):
        overlapfilename = input("Enter the path to the .txt file containing the list of papers to check for overlap: ")
        overlapfilename = overlapfilename.strip().replace('.txt', '')+'.txt'
        doilist = []
        try:
            with open(overlapfilename, 'r') as f:
                #each line is a list of the form ['doi', 'title', 'publisher', 'date'], we want to load a list of dicts where each dict has doi as the name and keys of publisher, date, article type
                for line in f:
                    line = line.strip().replace('[', '').replace(']', '').replace('\'', '').replace('.xml', '').replace('.html', '').replace('_', '/')
                    parts = line.split(', ')
                    doi = parts[0]
                    doilist.append(doi)
                print(f"Loaded {len(doilist)} DOIs from second corpus file.")
            new_paperallowlist = []
            if filteringstats.get('duplicatepapers') is None:
                filteringstats['duplicatepapers'] = 0
            for paper in tqdm(paperallowlist):
                doi = paper[0].replace('.xml', '').replace('.html', '').replace('_', '/')
                if doi in doilist:
                    filteringstats['duplicatepapers'] += 1
                else:
                    new_paperallowlist.append(paper)
            paperallowlist = new_paperallowlist
            print(f"Number of papers after removing overlaps with second corpus: {len(paperallowlist)}")
        except:
            print("Error loading overlap file, skipping overlap filtering.")

    
    #print filtering stats
    if filtering:
        print("\nFiltering stats:")
    else:
        print("\nReader error stats:")
    print(f"  Total papers processed with no reader error: {filteringstats['totalpapers']}")
    print(f"  Reader errors: {filteringstats['readererrors']}")
    if filtering:
        print(f"  Incomplete papers: {filteringstats['incompletepapers']}")
        print(f"  Not allowed/full papers: {filteringstats['notfullpapers']}")
        print(f"  Too big papers: {filteringstats['toobigpapers']}")
        print(f"  Disallowed date papers: {filteringstats['disalloweddatepapers']}")
        print(f"  Duplicate papers: {filteringstats['duplicatepapers']}")
        print(f"  Papers allowed: {filteringstats['allowedpapers']}")
                    

    #save statistics to text file
    statsfilename = folderpath + '/filteringstats.txt'
    with open(statsfilename, 'w') as f:
        if filtering:
            f.write("Filtering stats:\n")
        else:
            f.write("Reader error stats:\n")
        f.write(f"totalpapers: {filteringstats['totalpapers']}\n")
        f.write(f"readererrors: {filteringstats['readererrors']}\n")
        if filtering:
            f.write(f"incompletepapers: {filteringstats['incompletepapers']}\n")
            f.write(f"notfullpapers: {filteringstats['notfullpapers']}\n")
            f.write(f"toobigpapers: {filteringstats['toobigpapers']}\n")
            f.write(f"disalloweddatepapers: {filteringstats['disalloweddatepapers']}\n")
            f.write(f"duplicatepapers: {filteringstats['duplicatepapers']}\n")
            f.write(f"allowedpapers: {filteringstats['allowedpapers']}\n")

    #save list to text file
    if filtering:
        outputfilename = folderpath+'/paperallowlist.txt'
        savepaperlist(paperallowlist, outputfilename.replace('.txt', '')+'.txt')
    outputfilename = folderpath+'/paperfulllist.txt'
    savepaperlist(paperfulllist, outputfilename.replace('.txt', '')+'.txt')
    outputfilename = folderpath+'/readererrorlist.txt'
    savepaperlist(readererrorlist, outputfilename.replace('.txt', '')+'.txt')


    #proceed with new or saved paper lists
    full_year_stats, full_rsc_year_stats, full_elsevier_year_stats = collectyearstatslist(paperfulllist)
    allow_year_stats, allow_rsc_year_stats, allow_elsevier_year_stats = collectyearstatslist(paperallowlist)

    #order year stats lists by year
    full_year_stats = dict(sorted(full_year_stats.items()))
    full_rsc_year_stats = dict(sorted(full_rsc_year_stats.items()))
    full_elsevier_year_stats = dict(sorted(full_elsevier_year_stats.items()))
    allow_year_stats = dict(sorted(allow_year_stats.items()))
    allow_rsc_year_stats = dict(sorted(allow_rsc_year_stats.items()))
    allow_elsevier_year_stats = dict(sorted(allow_elsevier_year_stats.items()))

    #count number of each article type in lists
    full_article_type_stats = {}
    for paper in paperfulllist:
        articletype = paper[3]
        if articletype not in full_article_type_stats:
            full_article_type_stats[articletype] = 0
        full_article_type_stats[articletype] += 1
    allow_article_type_stats = {}
    for paper in paperallowlist:
        articletype = paper[3]
        if articletype not in allow_article_type_stats:
            allow_article_type_stats[articletype] = 0
        allow_article_type_stats[articletype] += 1

    #print stats and save the largest yearly total
    largestfullyear = 0
    largestyear = ''
    print("\nNumber of papers per year in full list:")
    for year, count in full_year_stats.items():
        print(f"  {year}: {count}")
        if count > largestfullyear:
            largestfullyear = count
            largestyear = year
    print(' - Largest yearly total in full list:', largestyear, 'with', largestfullyear)

    numerical_years = [int(year) for year in full_year_stats.keys() if year.isdigit()]
    yearrange = [min(numerical_years), max(numerical_years)]

    print(' - Range of years in full list:', yearrange[0], '-', yearrange[1])
    print("\nNumber of papers of each article type in full list:")
    for articletype, count in full_article_type_stats.items():
        print(f"  {articletype}: {count}")

    if filtering:
        print("\nNumber of papers per year in allow list:")
        for year, count in allow_year_stats.items():
            print(f"  {year}: {count}")
        print("\nNumber of papers of each article type in allow list:")
        for articletype, count in allow_article_type_stats.items():
            print(f"  {articletype}: {count}")

    print('\nNumber of papers for each publisher in full list:')
    totalrsc = sum(full_rsc_year_stats.values())
    totalels = sum(full_elsevier_year_stats.values())
    print(f"  Full RSC: {totalrsc}")
    print(f"  Full Elsevier: {totalels}")
    if filtering:
        print('\nNumber of papers for each publisher in allow list:')
        totalrsca = sum(allow_rsc_year_stats.values())
        totalelsa = sum(allow_elsevier_year_stats.values())
        print(f"  Allow RSC: {totalrsca}, {totalrsc-totalrsca} removed")
        print(f"  Allow Elsevier: {totalelsa}, {totalels-totalelsa} removed")
    print('\nTotal papers in full list:', len(paperfulllist))
    if filtering:
        print('Total papers in allow list:', len(paperallowlist))


    plotpapersbyyear(full_year_stats, full_rsc_year_stats, full_elsevier_year_stats, folderpath, 'fulllist', largestfullyear, yearrange)
    if filtering:
        plotpapersbyyear(allow_year_stats, allow_rsc_year_stats, allow_elsevier_year_stats, folderpath, 'allowlist', largestfullyear, yearrange)

    #also plot bar chart of filesizes
    largestfilesizefreq = 0
    largestfilesizefreq = plotfilesizebarchart(paperfulllist, folderpath, 'fulllist', largestfilesizefreq)
    if filtering:
        largestfilesizefreq = plotfilesizebarchart(paperallowlist, folderpath, 'allowlist', largestfilesizefreq)

    plotarticletypepiechartsbypublisher(full_article_type_stats, allow_article_type_stats, folderpath, filtering)


if __name__ ==  "__main__":
    main()