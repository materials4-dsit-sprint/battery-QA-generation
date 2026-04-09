"""

Utility functions for the CDEEC pipeline.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""


def getyorninput(prompt):
    """
    Gets input from user for yes/no questions for a given prompt.
    Takes upper or lower case N/Y/No/Yes and returns Boolean.
    """
    
    while True:
        prompt = prompt.strip().replace('Y/N:', '[Y/n]')  # Normalize input (remove spaces, convert to uppercase)
        if 'Y/N' not in prompt.upper():
            prompt += ' [Y/n] '
        if not prompt.endswith(' '):
            prompt += ' '
        user_input = input(prompt).upper().strip()

        if user_input in ['Y', 'YES']:
            return True
        elif user_input in ['N', 'NO']:
            return False
        else:
            print("Error: Please enter 'Y' or 'N'.")


def import_extraction_input_file(inputfilename, scrape, extraction, postproc):
    """
    Accesses and reads extractionsetup.txt containing extraction settings,
    and returns the settings (as settings_dict) and the model list.
    If no input file found, sets settings for relevant process (scraping, extraction or postprocessing).
    """

    import json

    #ensuring input has .txt extension
    inputfilename = inputfilename.strip('.txt')+'.txt'

    #reading input json file
    try:
        with open(inputfilename, 'r') as file:
            settings_dict = json.load(file)

    #if no input file found, set settings for relevant process
    except:
        print(f'No {inputfilename} file found.')

        #for when scraping is run directly
        if scrape:
            from inputgeneratorscript_v3 import getyorninput
            if getyorninput('Run webscraping? Y/N '):
                from inputgeneratorscript_v3 import getwebscrapeinputs
                scrapers, searchterm, maxpapers, outputfolder = getwebscrapeinputs()
                settings_dict = {}
                settings_dict["ifscrape"] = True
                settings_dict["ifreadout"] = True
                settings_dict["scrapers"] = scrapers
                settings_dict["searchterm"] = searchterm
                settings_dict["maxpapers"] = maxpapers
                settings_dict["outputfolder"] = outputfolder
                settings_dict['combdate'] = 'test'
                settings_dict["filenameext"] = None
            else:
                print('Not running webscraping. Exiting.')
                exit()

        #for when extractionscriptauto is run directly
        elif extraction:
            from inputgeneratorscript_v3 import getyorninput
            if getyorninput('Run extraction on test sentences? Y/N '):
                settings_dict = {}
                settings_dict["ifextract"] = True
                settings_dict["ifreadout"] = True
                settings_dict["runtarget"] = 'testsentence'
                settings_dict["folderpath"] = None
                settings_dict["scrapers"] = None
                settings_dict["fullmodellist"] = True
                settings_dict["modellisttouse"] = 'Full'
                settings_dict["ifreadout"] = True
                settings_dict["timeout"] = None
                settings_dict["combdate"] = 'test' #using as flag for no input file and testsentences
                settings_dict["filenameext"] = 'test'
                settings_dict['jsonfilename'] = 'testsentencesjson'
                settings_dict["ifpostprocess"] = True #only set as true so doesn't move files
                
                if getyorninput('Save output as json? Y/N '):
                    settings_dict["saveasjson"] = True
                else:
                    settings_dict["saveasjson"] = False

                if getyorninput('Print tokens and tags for troubleshooting? Y/N '):
                    settings_dict["troubleshoot"] = True
                else:
                    settings_dict["troubleshoot"] = False

            else: 
                exit()

        #for when postprocessing is run directly
        elif postproc:
            from inputgeneratorscript_v3 import getyorninput
            settings_dict = {}
            settings_dict["ifpostprocess"] = True
            settings_dict['ifreadout'] = True
            settings_dict['combdate'] = 'test'
            settings_dict['filenameext'] = None
            
            if getyorninput('Postprocess test sentences? Y/N '):
                settings_dict["runtarget"] = 'testsentence'
                settings_dict['jsonfilename'] = 'testsentencesjson'
                settings_dict['usetitles'] = False
            
            else:
                settings_dict['jsonfilename'] = input('Enter json filename to read from (without .json extension): ')
                if getyorninput('Use paper titles for rxntype extraction? Y/N '):
                    settings_dict['usetitles'] = True
                else:
                    settings_dict['usetitles'] = False

            if getyorninput('Prepare records for evaluation? Y/N '):
                settings_dict['ifevaluate'] = True
            else:
                settings_dict['ifevaluate'] = False

        else:
            exit()
            
    return settings_dict


def getfilename(settings_dict):
    """
    Function to get filename from setup dictionary.
    If file is run directly, will ask for filename.
    """
    
    #get filename from settings_dict
    #check if 'folderpath' and 'filenameext' are in settings_dict
    if ('folderpath' in settings_dict and 'outputfolder' in settings_dict) and (settings_dict['folderpath'] != settings_dict['outputfolder']):
        if settings_dict['filenameext'] is not None:
            filename = (settings_dict['folderpath'].split('/')[-1]).strip('./') + '_' + settings_dict['combdate'] + '_' + settings_dict['filenameext'] + '.json'
        elif settings_dict['filenameext'] is None:
            filename = (settings_dict['folderpath'].split('/')[-1]).strip('./') + '_' + settings_dict['combdate'] + '.json'
    elif ('folderpath' in settings_dict and 'outputfolder' in settings_dict) and (settings_dict['folderpath'] == settings_dict['outputfolder']):
        if settings_dict['filenameext'] is not None:
            filename = settings_dict['folderpath'] + '/' + (settings_dict['folderpath'].split('/')[-1]).strip('./') + '_' + settings_dict['combdate'] + '_' + settings_dict['filenameext'] + '.json'
        elif settings_dict['filenameext'] is None:
            filename = settings_dict['folderpath'] + '/' + (settings_dict['folderpath'].split('/')[-1]).strip('./') + '_' + settings_dict['combdate'] + '.json'


    elif settings_dict['jsonfilename'] == 'testsentencesjson':
        filename = settings_dict['jsonfilename']
        if not filename.endswith('.json'):
            filename += '.json'
        

    else:
        filename = input("Enter the filename of the json file to post process: ")
        if not filename.endswith('.json'):
            filename += '.json'
    
    return filename


def set_json_filename(settings_dict):
    """
    Takes settings_dict, defines json filename and extension, 
    and creates empty json file with that name, if one does not already exist
    """
    
    import os

    #create filename
    jsonfilename = settings_dict['folderpath']+'/'+(settings_dict['folderpath'].split('/')[-1]).strip('./')+'_'+settings_dict['combdate']

    #add extension
    if settings_dict["filenameext"] != None:
        jsonfilename = jsonfilename+'_'+settings_dict["filenameext"]
    
    #check if json file already exists
    if not os.path.isfile(jsonfilename+'.json'):
        #create empty json file
        with open(jsonfilename+'.json', 'w') as newfile:
            pass

    return jsonfilename


def printwebscrapersettings(settings_dict):
    """
    Prints the webscraper settings to the console.
    """
    
    print('\n=================')
    print('WEBSCRAPER SCRIPT')
    print('=================')
    print('\nWebscraper settings:')
    print('     ifscrape =', settings_dict['ifscrape'])
    print('     scrapers =', settings_dict['scrapers'])
    print('     searchterm =', settings_dict['searchterm'])
    print('     maxpapers =', settings_dict['maxpapers'])
    print('     outputfolder =', settings_dict['outputfolder'])
    print('     combdate =', settings_dict['combdate'])


def printextractionsettings(settings_dict, modellist):
    """
    Prints the extraction settings to the console.
    """

    print('\n=================')
    print('EXTRACTION SCRIPT')
    print('=================')
    print('\nExtraction settings: ')
    print('     combdate =', settings_dict['combdate'])
    print('     ifextract =', settings_dict['ifextract'])
    print('     timeout =', settings_dict['timeout'])
    print('     fullmodellist =', settings_dict['fullmodellist'])
    print('     runtarget =', settings_dict['runtarget'])
    if settings_dict['runtarget'] == 'folder':
        print('     folderpath =', settings_dict['folderpath'])
    print('     saveasjson =', settings_dict['saveasjson'])
    if settings_dict['saveasjson']:
        print('     filenameext =', settings_dict['filenameext'])
    print('     troubleshoot =', settings_dict['troubleshoot'])
    print('\nSelected models:')
    for i in modellist:
        print('     ',i)


def printpostprocsettings(settings_dict):
    """
    Prints the postprocessing settings to the console.
    """
    
    print('\n=================')
    print('PRELIMINARY POSTPROCESSING SCRIPT')
    print('=================')
    print('\nPreliminary postprocessing settings:')
    print('     combdate =', settings_dict['combdate'])
    print('     ifpostprocess =', settings_dict['ifpostprocess'])
    print('     usetitles =', settings_dict['usetitles'])
    print('     ifevaluate =', settings_dict['ifevaluate'])


def move_extraction_files(settings_dict, readout):
    """
    Moving relevant extraction files:
    - extractionsetup.txt
    - tde_log.txt
    - log.txt
    - geckodriver.log (if scraping)
    to the extraction directory.
    """
    
    import os
    
    try:
        if settings_dict["runtarget"] == 'folder':
            folderpath = settings_dict['folderpath'] 
            os.rename('extractionsetup.txt', folderpath+'/extractionsetup.txt') #moves setup script into working folder 
            os.rename('tde_log.txt', folderpath+'/tde_log.txt') 
            os.rename('log.txt', folderpath+'/log.txt')
            if settings_dict['filenameext'] is not None:
                os.rename(folderpath+'_'+settings_dict['filenameext']+'_'+settings_dict['combdate']+'_processed.json', folderpath+'/'+folderpath+'_'+settings_dict['filenameext']+'_'+settings_dict['combdate']+'_processed.json')
                os.rename(folderpath+'_'+settings_dict['filenameext']+'_'+settings_dict['combdate']+'_processed_info.txt',folderpath+'/'+folderpath+'_'+settings_dict['filenameext']+'_'+settings_dict['combdate']+'_processed_info.txt')
            else:
                os.rename(folderpath+'_'+settings_dict['combdate']+'_processed.json', folderpath+'/'+folderpath+'_'+settings_dict['combdate']+'_processed.json')
                os.rename(folderpath+'_'+settings_dict['combdate']+'_processed_info.txt', folderpath+'/'+folderpath+'_'+settings_dict['combdate']+'_processed_info.txt')
            if readout:
                print('Files moved from working directory to extraction directory.')
        elif (settings_dict["runtarget"] == 'file') or (settings_dict["runtarget"] == 'testsentence'):
            if readout:
                print('\n - ERROR MOVING FILES: extracted from test sentences or single paper so no files moved from working directory.')
        else:
            if readout:
                print('\n - ERROR MOVING FILES: Could not move files as no extraction.')

        if settings_dict["ifscrape"]:
            try:
                os.rename('geckodriver.log', folderpath+'/geckodriver.log')
            except:
                if readout:
                    print('\n - ERROR MOVING FILES: Could not move geckodriver.log as it does not exist in working directory.')

        if readout:
            print('\n')

    except:
        if readout:
            print('\n - ERROR: did not move files.')


def loadrecordsjson(jsonfilename, settings_dict):
    """
    Function to load json file containing records. Exits if json is empty or does not exist.
    """
    
    import json
    import os

    readout = settings_dict['ifreadout']

    if "folderpath" in settings_dict:
        jsonfilename = settings_dict["folderpath"]+'/'+jsonfilename
    else:
        #if no output folder in settings_dict, assume jsonfilename is just the filename
        pass

    if not os.path.exists(jsonfilename):
        if readout:
            print("The file", jsonfilename, "does not exist.")
        exit()

    if readout:
        print('\nLoading', jsonfilename, '...')

    try:
        with open(jsonfilename) as f:
            data = json.load(f)

        if len(data) == 0:
            if readout:
                print("\nThe json file is empty or contains no records. Terminating.")
            exit()

    except:
        if readout:
            print("\nError reading the json file. Please check the file format and content.")
        exit()

    return data


def saveupdatedrecords(alteredrecords, filename, endstring):
    """
    Function to save updated records after processing as json.
    Saves as filename + '_processed.json'.
    """

    import json

    outputfilename = filename.replace('.json', endstring)

    with open(outputfilename, 'w') as f:
        json.dump(alteredrecords, f, indent = 2)
        f.close()


def completenessthresholdpreflatten(record, toprint):
    """
    Function to print and return completeness criteria for a given property type a 
    for a record before flattening.
    """

    #set a from the first key in the record dictionary
    a = list(record.keys())[0]

    if toprint:
        print(f'COMPLETENESS: For {a} property model, the record is considered complete if the following elements are present:')

    if a == 'TafelSlope':
        completeness = ['Catalyst compound name', 'Reaction type', 'Tafel Slope value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                                 'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                                 'Value': record[a].get('value', None),
                                 'Units': record[a].get('units', None),
                                 'ReferenceElectrode': record[a].get('reference_electrode', None)
                                 }

    if a == 'CurrentDensity':
        completeness = ['Catalyst compound name', 'Reaction type', 'Current Density value and units', 'Overpotential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                                     'OverpotentialValue': record[a]['overpotential']['CurrentDensityOverpotential'].get('value', None),
                                     'OverpotentialUnits': record[a]['overpotential']['CurrentDensityOverpotential'].get('units', None),
                                     'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                                     'Value': record[a].get('value', None),
                                     'Units': record[a].get('units', None),
                                     'ReferenceElectrode': record[a].get('reference_electrode', None)
                                     }

    if a == 'AltCurrentDensityOverpotential':
        completeness = ['Catalyst compound name', 'Reaction type', 'Current Density value and units', 'Overpotential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                                                'Value': record[a].get('value', None),
                                                'Units': record[a].get('units', None),
                                                'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                                                'CurrentDensityValue': record[a]["currentdensity"].get('value', None),
                                                'CurrentDensityUnits': record[a]["currentdensity"].get('units', None),
                                                'ReferenceElectrode': record[a].get('reference_electrode', None)
                                                }


    if a == 'ExchangeCurrentDensity':
        completeness = ['Catalyst compound name', 'Reaction type', 'Exchange Current Density value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                                    'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                                    'Value': record[a].get('value', None),
                                    'Units': record[a].get('units', None),
                                    'ReferenceElectrode': record[a].get('reference_electrode', None)
                                    }

    if a == 'TurnOverNumber':
        completeness = ['Catalyst compound name', 'Reaction type', 'Turnover Number value and units', 'Time value and units', 'Mass/moles of catalyst used and units']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                                    'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                                    'Value': record[a].get('value', None),
                                    'Time': record[a].get('time', None),
                                    'Mass': record[a].get('quantity_mass', None),
                                    'Moles': record[a].get('quantity_moles', None)
                                    }

    if a == 'TurnOverFrequency':
        completeness = ['Catalyst compound name', 'Reaction type', 'Turnover Frequency value and units', 'Overpotential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                                        'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                                        'Value': record[a].get('value', None),
                                        'Units': record[a].get('units', None),
                                        'Overpotential': record[a].get('overpotential', None),
                                        'ReferenceElectrode': record[a].get('reference_electrode', None)
                                        }

    if a == 'TurnOverFrequency0':
        completeness = ['Catalyst compound name', 'Reaction type', 'Intrinsic Turnover Frequency value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                                            'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                                            'Value': record[a].get('value', None),
                                            'Units': record[a].get('units', None),
                                            'ReferenceElectrode': record[a].get('reference_electrode', None)
                                            }

    if a == 'OnsetPotential':
        completeness = ['Catalyst compound name', 'Reaction type', 'Onset Potential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst']['Catalyst']['compound']['Compound'].get('names', None),
                            'ReactionType': record[a]['catalyst']['Catalyst'].get('reaction_proc', None),
                            'Value': record[a].get('value', None),
                            'Units': record[a].get('units', None),
                            'ReferenceElectrode': record[a].get('reference_electrode', None)
        }

    return completeness, entriestocheck


def completenessthresholdpostflatten(record, toprint):
    """
    Function to print and return completeness criteria for a given property type a 
    for a record before flattening.
    """

    #set a from the first key in the record dictionary
    a = list(record.keys())[0]

    if toprint:
        print(f'COMPLETENESS: For {a} property model, the record is considered complete if the following elements are present:')

    if a == 'TafelSlope':
        completeness = ['Catalyst compound name', 'Reaction type', 'Tafel Slope value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                                 'ReactionType': record[a]['catalyst'].get('reaction', None),
                                 'Value': record[a].get('value', None),
                                 'Units': record[a].get('units', None),
                                 'ReferenceElectrode': record[a].get('reference_electrode', None)
                                 }

    if a == 'CurrentDensity':
        completeness = ['Catalyst compound name', 'Reaction type', 'Current Density value and units', 'Overpotential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                                     'CurrentDensityValue': record[a].get('value', None),
                                     'CurrentDensityUnits': record[a].get('units', None),
                                     'ReactionType': record[a]['catalyst'].get('reaction', None),
                                     'OverpotentialValue': record[a]['overpotential'].get('value', None),
                                     'OverpotentialUnits': record[a]['overpotential'].get('units', None),
                                     'ReferenceElectrode': record[a].get('reference_electrode', None)
                                     }

    if a == 'AltCurrentDensityOverpotential':
        completeness = ['Catalyst compound name', 'Reaction type', 'Current Density value and units', 'Overpotential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                                                'CurrentDensityValue': record[a].get('value', None),
                                                'CurrentDensityUnits': record[a].get('units', None),
                                                'ReactionType': record[a]['catalyst'].get('reaction', None),
                                                'OverpotentialValue': record[a]["overpotential"].get('value', None),
                                                'OverpotentialUnits': record[a]["overpotential"].get('units', None),
                                                'ReferenceElectrode': record[a].get('reference_electrode', None)
                                                }


    if a == 'ExchangeCurrentDensity':
        completeness = ['Catalyst compound name', 'Reaction type', 'Exchange Current Density value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                                    'ReactionType': record[a]['catalyst'].get('reaction_proc', None),
                                    'Value': record[a].get('value', None),
                                    'Units': record[a].get('units', None),
                                    'ReferenceElectrode': record[a].get('reference_electrode', None)
                                    }

    if a == 'TurnOverNumber':
        completeness = ['Catalyst compound name', 'Reaction type', 'Turnover Number value and units', 'Time value and units', 'Mass/moles of catalyst used and units']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                                    'ReactionType': record[a]['catalyst'].get('reaction_proc', None),
                                    'Value': record[a].get('value', None),
                                    'Time': record[a].get('time', None),
                                    'Mass': record[a].get('quantity_mass', None),
                                    'Moles': record[a].get('quantity_moles', None)
                                    }

    if a == 'TurnOverFrequency':
        completeness = ['Catalyst compound name', 'Reaction type', 'Turnover Frequency value and units', 'Overpotential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                                        'ReactionType': record[a]['catalyst'].get('reaction_proc', None),
                                        'Value': record[a].get('value', None),
                                        'Units': record[a].get('units', None),
                                        'Overpotential': record[a].get('overpotential', None),
                                        'ReferenceElectrode': record[a].get('reference_electrode', None)
                                        }

    if a == 'TurnOverFrequency0':
        completeness = ['Catalyst compound name', 'Reaction type', 'Intrinsic Turnover Frequency value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                                            'ReactionType': record[a]['catalyst'].get('reaction_proc', None),
                                            'Value': record[a].get('value', None),
                                            'Units': record[a].get('units', None),
                                            'ReferenceElectrode': record[a].get('reference_electrode', None)
                                            }

    if a == 'OnsetPotential':
        completeness = ['Catalyst compound name', 'Reaction type', 'Onset Potential value and units', 'Reference Electrode']
        entriestocheck = {'CompoundName': record[a]['catalyst'].get('names', None),
                            'ReactionType': record[a]['catalyst'].get('reaction_proc', None),
                            'Value': record[a].get('value', None),
                            'Units': record[a].get('units', None),
                            'ReferenceElectrode': record[a].get('reference_electrode', None)
        }

    return completeness, entriestocheck


def evaluateandprintcompletenessthreshold(record, toprint, preflatten):
    """
    Function to print the elements required to meet the completeness threshold for evaluation, and evaluate whether the record meets it.
    If toprint is True, prints the threshold for the property type.
    Returns True if record meets completeness threshold, False if not. Also returns list of missing fields.
    """

    #different record shapes pre and post flattening
    if preflatten:
        completeness, entriestocheck = completenessthresholdpreflatten(record, toprint)
    else:
        completeness, entriestocheck = completenessthresholdpostflatten(record, toprint)

    ifcomplete = True

    missingfields = []

    if toprint:
        for aspect in completeness:
            print(f'  - {aspect}')
    #exception if TON as only one of moles/mass required
    if list(record.keys())[0] == 'TurnOverNumber':
        for criterion in list(entriestocheck.values())[0:5]:
            if criterion == None:
                missingfields.append(list(entriestocheck.keys())[list(entriestocheck.values()).index(criterion)])
                ifcomplete = False
        if ifcomplete == True:
            if list(entriestocheck.values())[-2] == None and list(entriestocheck.values())[-1] == None:

                ifcomplete = False
            else:
                ifcomplete = True
    #for all other properties any missing criterion makes record incomplete
    else:
        for criterion in list(entriestocheck.values()):
            if criterion == None:
                missingfields.append(list(entriestocheck.keys())[list(entriestocheck.values()).index(criterion)])
                ifcomplete = False

    return ifcomplete, missingfields


def loadpaperwithCDE(filelocation, suppressreadout = False):
    """
    Function to load HTML or XML file, read as CDE document.
    """

    from chemdataextractor import Document
    from chemdataextractor.reader.elsevier import ElsevierXmlReader
    from chemdataextractor.reader.rsc import RscHtmlReader
    
    try:
        doc = open(filelocation, 'rb')
    except:
        return None, True

    try:
        if '.xml' in filelocation:
            d = Document.from_file(doc, readers=[ElsevierXmlReader()])
        elif '.html' in filelocation:
            d = Document.from_file(doc, readers=[RscHtmlReader()])
        error_read = False

    except:
        if not suppressreadout:
            print('Error reading paper')
        d = None
        error_read = True

    return d, error_read


def load_json(file_path):
    """
    Function to load json file and return data as dictionary.
    """

    import json

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    
    except json.JSONDecodeError:
        print(f"Invalid JSON in file: {file_path}")


def save_json(data, filepath):
    """
    Function to save data as json file.
    """

    import json

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except:
        print(f"Error saving JSON file.")