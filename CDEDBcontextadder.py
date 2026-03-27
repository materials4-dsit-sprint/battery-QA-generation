"""

Script to retrieve contexts for records in a ChemDataExtractor-generated database from the original paper files.

.. codeauthor:: original code by Zongqian Li, adapted and extended by A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def createunitlist(unit):
    """
    Function that takse a raw unit and returns a list of all possible unit permutations that could be found in raw CDE-processed paper text.
    """

    #create all possible unit permutations - each one has a space between each character
    if len(unit) <= 1:
        unitslist = [unit]
    
    elif len(unit) > 1:
        unitslist = []

        #number of gaps between characters = len(s) - 1
        num_gaps = len(unit) - 1

        #iterate over all 2^(n-1) combinations of spaces
        for i in range(2 ** num_gaps):
            result = unit[0]
            for gap in range(num_gaps):
                #check if bit 'gap' is set in i
                if i & (1 << gap):
                    result += " "
                result += unit[gap + 1]
            unitslist.append(result)

        import re
        for i in unitslist[:]:
            #use regex to find units where any dash is followed by a space and then a number
            if re.search(r'[\u002D\u2010\u2011\u2012\u2013\u2014\u2212]\s+\d', i):
                #remove this unit from the list
                unitslist.remove(i)
                continue
            #also remove permutations where 'vs.' has had spaces added inside
            if re.search(r'v(\s+s\s+|\s+s|s\s+)\.', i):
                unitslist.remove(i)
                continue
            #and where 'versus' has had spaces added inside
            if re.search(r'v(er\s+s\s+u\s+|e\s+rs\s+u\s+|e\s+r\s+su\s+|e\s+r\s+s\s+u)s', i):
                unitslist.remove(i)
                continue

            #remove any where multiple spaces in a row exist
            if re.search(r'\s{2,}', i):
                unitslist.remove(i)
                continue
        
    return unitslist


def createanswerslist(answer):
    """
    Function that takes a list of answers and creates a list of all possible answer permutations that could be found in raw CDE-processed paper text.
    """

    answerslist = []

    #first remove spaces from answers that do not contain a comma, as CDE often removes spaces from values that do not contain commas but leaves spaces in values that do contain commas
    answer = answer.replace(" ,", ",") #remove extra pre-comma spaces
    if ',' not in answer:
        #remove any spaces not surrounding 'and' or 'to'
        import re
        answer = re.sub(r'(?<!\s)(?<!and)(?<!to)\s+(?!\s)(?!and)(?!to)', '', answer)
    
    answerslist.append(answer)
    #add permutation when x in answer, one with spaces around x
    if 'x' in answer:
        answerslist.append(answer.replace('x', ' x '))
    
    #handle approximation symbols
#    approx_symbols = ['\u223c', '\u2248', '~', '≈', '<', '>', '≤', '≥']
#    for symbol in approx_symbols:
#        if symbol in answer:
#            answerslist.append(answer.replace(symbol, ' '+symbol+' '))
#            answerslist.append(answer.replace(symbol, ''))


    #now if answer contains a dash create permutations with all other possible dashes
    import re
    for ananswer in answerslist[:]:
        if re.search(r'[\u002D\u2010\u2011\u2012\u2013\u2014\u2212]', ananswer):
            #create permutations by adding versions with dash replaced by each other possible dashes, with and without spaces surrounding dash
            for dash in ['\u002D', '\u2010', '\u2011', '\u2012', '\u2013', '\u2014', '\u2212']:
                new_answer = re.sub(r'[\u002D\u2010\u2011\u2012\u2013\u2014\u2212]', dash, ananswer)
                answerslist.append(new_answer)
                new_answer2 = re.sub(r'[\u002D\u2010\u2011\u2012\u2013\u2014\u2212]', ' '+dash+' ', answer)
                answerslist.append(new_answer2)
    
    #remove duplicates
    answerslist = list(set(answerslist))

    return answerslist


def find_index(answer, paragraphs):
    """
    Find the index of the answer in the paragraphs.
    
    Args:
        answer (str): the answer for the QA pair
        paragraphs (str): the reference paper extracted by ChemDataExtractor
    
    Returns:
        indices (List[int]): a list of indices for the answer in the paragraphs
    """
    beg = 0
    indices = []
    while True:
        try:
            indices.append(paragraphs.index(answer, beg))
            beg = paragraphs.index(answer, beg) + 1
        except:
            break
    return indices


def determine_context(answers, paragraphs, num1, num2):
    """
    Find the context for the QA pair.
    
    Args:
        answer (str): the list of possible answers for the QA pair
        paragraphs (str): the text of the paper in one string 
        num1 (int): the number of additional sentences before the context
        num2 (int): the number of additional sentences after the context
    
    Returns:
        contexts (List[str]): a list of contexts for the QA pair
    """
    
    dot_indices = []
    paragraphs = paragraphs + " "
    
    #first finding sentence breaks
    #loop through all paper text
    for n in list(range(0, len(paragraphs))):
        #find where sentences end by looking for ". " (full stop followed by space, exluding cases where full stop is part of "et al.", "e.g.", "i.e.", "etc.", "vs.", "cf.", "Fig.", "fig.", "Ref.", "ref.")
        if paragraphs[n:n+2] == ". " and paragraphs[n-5:n] != "et al" and paragraphs[n-3:n] != "e.g" and paragraphs[n-3:n] != "i.e" and paragraphs[n-3:n] != "etc" and paragraphs[n-2:n] != "vs" and paragraphs[n-2:n] != "cf" and paragraphs[n-3:n] != "Fig" and paragraphs[n-3:n] != "fig" and paragraphs[n-3:n] != "Ref" and paragraphs[n-3:n] != "ref":
            dot_indices.append(n) #record sentence end indices
    if dot_indices[0] != 0:
        dot_indices = [0] + dot_indices
    if dot_indices[-1] != len(paragraphs)-1:
        dot_indices.append(len(paragraphs)-1)

    #print("\nNumber of sentences in paper:", len(dot_indices)-1)
    
    contexts = []
    for answer in answers:
        answer_indices = find_index(answer, paragraphs)

        for answer_index in answer_indices:
            first = 0
            second = len(dot_indices)-1
            for m in list(range(0, len(dot_indices))):
                if dot_indices[m] > dot_indices[first] and dot_indices[m] < answer_index:
                    first = m
                if dot_indices[m] < dot_indices[second] and dot_indices[m] > answer_index:
                    second = m
                    break
            if first-num1 < 0:
                first = 0
            else:
                first = first-num1
            if second+num2 > len(dot_indices)-1:
                second = len(dot_indices)-1
            else:
                second = second+num2
            contexts.append(paragraphs[dot_indices[first]:dot_indices[second]+1].lstrip(".").strip(" "))
        
    return contexts


def main():
    """
    Main script to generate QA pairs dataset from a ChemDataExtractor-generated database.
    Operates as follows:
    1. Load the ChemDataExtractor-generated database and papers.
    2. For each paper in the database, find the corresponding paper.
    3. For each property in the database, check if the value is present in the extracted paragraphs.
    4. If the value is present, create a QA pair with the question based on the property and the answer being the value.
    5. Additionally, create a second-turn QA pair that asks about the material associated with the property value.
    6. Save the generated QA pairs in a new dataset.
    """

    #preliminaries
    from numpy import linspace
    import json
    import jsonlines
    from chemdataextractor import Document
    from chemdataextractor.reader.elsevier import ElsevierXmlReader
    from chemdataextractor.reader.rsc import RscHtmlReader
    from pprint import pprint
    from tqdm import tqdm

    foldername = input("Please input the name of the folder where the files are stored: ")

    #first loading CDE database
    databases = []
    databasename = foldername + '/' + input("Please input the name of the CDE database file: ")
    with open(databasename, "r+", encoding = "utf-8") as f:
        if databasename.endswith('.jsonl'):
            for item in jsonlines.Reader(f):
                databases.append(item)
            newdatabasename = databasename.replace('.jsonl', '_withcontexts.jsonl')
        elif databasename.endswith('.json'):
            string = f.read()
            databases = json.loads(string)
            newdatabasename = databasename.replace('.json', '_withcontexts.json')
        elif databasename.endswith('.csv'):
            import csv
            reader = csv.DictReader(f)
            databases = [row for row in reader]
            newdatabasename = databasename.replace('.csv', '_withcontexts.csv')
    
    print("Number of extracted data records:", len(databases))

    #now loading reference papers the records were extracted from
    #here expected json file contains a list of dictionaries, each entry contains the DOI
    papers = []
    print('\nAssuming papers dictionary to be in .json format.')
    papersfilename = foldername + '/' + '_papersdict.json'#input("Please input the name of the CDE papers dictionary json file: ")
    with open(papersfilename, "r+", encoding = "utf-8") as f:
        #loading 'papers' as list of dictionaries
        string = f.read()
        papers = json.loads(string)

    #build a lookup dictionary for later - O(1) per lookup
    paperlookup = {
        papers[p]["doi"].lower().strip(): papers[p] 
        for p in papers}

    print(f'Successfully loaded {papersfilename}.')
    print(f"Number of reference papers listed in {papersfilename}: {len(papers)}")


    #now retrieve contexts for each record in the database
    #1) loop through records in database
    #2) for each record, find the corresponding paper using the DOI
    #3) for the property in the record, retrieve all paragraphs in which all relevant raw values are found
    #     (for each paragraph, check all of the required values for that property are present)

    propertyrequiredvaluesdict = {
        'Capacity': ['Name', 'Raw_unit', 'Raw_value', 'Specifier'],
        'Voltage': ['Name', 'Raw_unit', 'Raw_value', 'Specifier'],
        'Coulombic Efficiency': ['Name', 'Raw_unit', 'Raw_value', 'Specifier'],
    }

    newdatabase = []

    print('\n-------------------------')
    print('RETRIEVING CONTEXTS')
    print('-------------------------')

    papernotfound = 0
    errorloadingpaper = 0
    singlecontextfound = 0
    multiplecontextsfound = 0
    recordssofar = 0
    partialmatchcount = 0
    unitmatchcount = 0
    valuematchcount = 0
    nospecnamecount = 0

    #loop through records
    for record in tqdm(databases):

        #every 500 records, save the new database with retrieved contexts so far, to avoid losing progress in case of error/crash
        if (singlecontextfound+multiplecontextsfound) % 500 == 0 and (singlecontextfound+multiplecontextsfound) > 0:
            with open(newdatabasename, "w+", encoding = "utf-8") as f:
                if newdatabasename.endswith('.jsonl'):
                    writer = jsonlines.Writer(f)
                    writer.write_all(newdatabase)
                elif newdatabasename.endswith('.json'):
                    json.dump(newdatabase, f, indent=4)
                elif newdatabasename.endswith('.csv'):
                    import csv
                    writer = csv.DictWriter(f, fieldnames=newdatabase[0].keys())
                    writer.writeheader()
                    writer.writerows(newdatabase)
            print(f"\nSaved progress: {singlecontextfound+multiplecontextsfound} records with contexts retrieved so far.")
            print('\nStats so far: ')
            print(f" - Number of records with retrieved contexts: {singlecontextfound+multiplecontextsfound} out of {recordssofar}")
            print(f' - {(singlecontextfound+multiplecontextsfound)/recordssofar*100:.2f}% of records have retrieved contexts.')
            print(f' - Paper not found errors: {papernotfound}')
            print(f' - Paper loading errors: {errorloadingpaper}')
            print(f' - Context not found: {recordssofar - singlecontextfound - multiplecontextsfound}')
            print(f'   - Partial match (unit or answer found but no context): {partialmatchcount}')
            print(f'   - Unit match: {unitmatchcount}')
            print(f'   - Value match: {valuematchcount}')
            print(f' - Single context found: {singlecontextfound}')
            print(f' - Multiple contexts found: {multiplecontextsfound}')
            print(f' - Context removed due to no specifier or name: {nospecnamecount}')
        
        #loop through papers to find the one corresponding to the record's DOI, with progress bar
        recordssofar += 1
        foundpaper = False
        doi = record["DOI"].lower().strip()

        if doi in paperlookup:
            paper = paperlookup[doi]
            foundpaper = True
            
            #correct paper found, now load the extracted paragraphs for this paper
            #first generate the correct filename of the xml/html
            if paper['publisher'] == "elsevier":
                filename = foldername + '/elsevier/'+doi.replace('/', '_') + ".xml"
            elif paper['publisher'] == "rsc":
                filename = foldername + '/rsc/'+doi.lower().replace('/', '_') + ".html"

            #now load the paper as a CDE object
            try:
                if paper['publisher'] == "elsevier":
                    doc = Document.from_file(filename, readers=[ElsevierXmlReader()])
                elif paper['publisher'] == "rsc":
                    doc = Document.from_file(filename, readers=[RscHtmlReader()])
                #print("\nSuccessfully loaded paper file:", filename)
            except:
                #print("\nError loading paper file:", filename)
                errorloadingpaper += 1
                #newdatabase.append(record) #add record to new database without contexts
                continue
            
            #create list of paragraph text objects from the paper
            paragraphs = [paraobject.text for paraobject in doc.paragraphs]
            paragraphstext = " ".join(paragraphs)

            #create answer - raw text plus raw unit
            
            #create all possible unit permutations - each one has a space between each character
            unit = record["Raw_unit"]
            unitslist = createunitlist(unit)

            #create all possible answer permutations
            answer = record["Raw_value"]
            answerslist = createanswerslist(answer)
            #also add processed value in case
            answerslist.append(record["Value"])

            #now create answer set of all possible answer with all possible units (with a space)
            answer_set = []
            for aunit in unitslist:
                for ananswer in answerslist:
                    answer_set.append(ananswer+' '+aunit)
                    answer_set.append(ananswer+aunit)
                    answer_set.append(ananswer + ' ( ' + aunit + ' )')
                    answer_set.append(ananswer + ' (' + aunit + ')')
            #print(answer_set)

            #now serve paragraphs and answer to determine_context function
            contexts = determine_context(answer_set, paragraphstext, 2, 2)
           
            #add context(s) to record and add to new database
            newrecord = record.copy()

            #make sure contexts also contain the compound name and specifier
            #print(record["Name"], record["Specifier"])
            prevlen = len(contexts)
            if record["Specifier"] != 'None' and record["Name"] != 'None':
                contexts = [c for c in contexts if record["Name"] in c and record["Specifier"] in c]
                #print(record["Name"], record["Specifier"])
            elif record["Name"] == 'None':
                contexts = [c for c in contexts if record["Specifier"] in c]
            elif record["Specifier"] == 'None':
                contexts = [c for c in contexts if record["Name"] in c]
            if len(contexts) < prevlen:
                nospecnamecount += 1

            #and remove duplicate contexts
            if len(contexts) >1:
                contexts = list(set(contexts))

            if len(contexts) == 1:
                #print(" -- 1 context found for record with DOI:", record["DOI"])
                singlecontextfound += 1
            elif len(contexts) > 1:
                #print(" -- Multiple contexts found for record with DOI:", record["DOI"])
                multiplecontextsfound += 1

            if len(contexts) == 0:
                #print(answer_set)
                #print(" -- No contexts found for record with DOI:", record["DOI"])
                #test if any unit or answers are present
                unitmatch = False
                valuematch = False
                for aunit in unitslist:
                    if find_index(aunit, paragraphstext) != []:
                        #print(f"Unit {aunit} found in paper but no context retrieved for record with DOI: {record['DOI']}")
                        unitmatch = True
                for ananswer in answerslist:
                    if find_index(ananswer, paragraphstext) != []:
                        #print(f"Answer {ananswer} found in paper but no context retrieved for record with DOI: {record['DOI']}")
                        valuematch = True
                if valuematch or unitmatch:
                    partialmatchcount += 1
                    #print('\n===================')
                    #print('\n', record['Name'], answer_set)
                    #print('\n', paragraphstext)
                if valuematch:
                    valuematchcount += 1
                if unitmatch:
                    unitmatchcount += 1
                unitmatch = False
                valuematch = False

                pass

            #if contexts found then add to record and add record to new database
            if len(contexts) > 0:
                newrecord["contexts"] = contexts
                newdatabase.append(newrecord)
                
        if not foundpaper:
            #print("\nNo corresponding paper found for record with DOI:", record["DOI"])
            papernotfound += 1
        foundpaper = False
    
    print(f"\nNumber of records with retrieved contexts: {singlecontextfound+multiplecontextsfound} out of {len(databases)}")
    print(f'{(singlecontextfound+multiplecontextsfound)/len(databases)*100:.2f}% of records have retrieved contexts.')

    #now save the final database with newly-retrieved contexts for each record as a new database
    with open(newdatabasename, "w+", encoding = "utf-8") as f:
        if newdatabasename.endswith('.jsonl'):
            writer = jsonlines.Writer(f)
            writer.write_all(newdatabase)
        elif newdatabasename.endswith('.json'):
            json.dump(newdatabase, f, indent=4)
        elif newdatabasename.endswith('.csv'):
            import csv
            writer = csv.DictWriter(f, fieldnames=newdatabase[0].keys())
            writer.writeheader()
            writer.writerows(newdatabase)
    print(f"\nNew database with contexts successfully saved as {newdatabasename}.")


if __name__ == "__main__":
    main()
