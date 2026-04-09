"""

Script to generate QA pairs dataset from a ChemDataExtractor-generated database.
It processes records from the database, generates answerable and unanswerable questions,
and creates a JSON file in SQuAD format.

.. codeauthor:: original code by Odysseas Sierepeklis adapted, extended and generalised by A. Finlay Gerrand (afg36@cam.ac.uk)

"""

import pandas as pd
import json
from tqdm import tqdm
import numpy as np
import os
import random
import argparse
import logging

from pipelineutils import load_json, save_json, getyorninput


def provisions_generation(databasefilename, iftemperature, provisions_folder='provisions'):
    """
    Function to generate 'provisions' files from database. If already generated, loads them.
    These are:
    1) specifiers_set_per_model.json: a dictionary with models as keys and lists of their specifiers as values
    2) models_set.json: a list of all property models in the database
    3) compounds_set.json: a list of all compound names in the database
    4) value_and_units_set.json: a list of all raw_value + raw_units combinations in the database
    5) value_and_units_set_per_model.json: a dictionary with models as keys and lists of their raw_value + raw_units combinations as values
    
    And for databases with temperatures for each property:
    6) temperatures_not_room.json: a list of all raw_temp_value + raw_temp_units
    """

    #first check if provisions files already exist, if not generate them
    if os.path.exists(os.path.join(provisions_folder, "specifiers_set_per_model.json")):
        print("Provisions files already exist. Loading them.")
        specifiers_set_per_model = load_json(os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1] + "_specifiers_set_per_model.json"))
        models_set = load_json(os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1] + "_models_set.json"))
        compounds_set = load_json(os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1] + "_compounds_set.json"))
        value_and_units_set = load_json(os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1] + "_value_and_units_set.json"))
        value_and_units_set_per_model = load_json(os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1] + "_value_and_units_set_per_model.json"))
        if iftemperature:
            temperatures_not_room = load_json(os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1] + "_temperatures_not_room.json"))
        print("Provisions files loaded from folder: ", provisions_folder)
        
        if not iftemperature:
            return specifiers_set_per_model, models_set, compounds_set, value_and_units_set, value_and_units_set_per_model
        elif iftemperature:
            return specifiers_set_per_model, models_set, compounds_set, value_and_units_set, value_and_units_set_per_model, temperatures_not_room

    #first load the database file as a list of dictionaries, each of which corresponds to a record 
    #in the database. The keys of the dictionaries are the column names of the database.
    if databasefilename.endswith('.csv'):
        db = pd.read_csv(databasefilename)
    elif databasefilename.endswith('.jsonl'):
        db = pd.read_json(databasefilename, lines=True)
    elif databasefilename.endswith('.json'):
        db = pd.read_json(databasefilename)

    #now generate the provisions files
    specifiers_set_per_model = {}
    models_set = set()
    compounds_set = set()
    value_and_units_set = set()
    value_and_units_set_per_model = {}
    if iftemperature:
        temperatures_not_room = set()

    print("\nGenerating provisions files from database...")
    #loop through each record with progress bar
    for i in tqdm(range(len(db))):
        
        #retrieve relevant data from record (tweak this for CDE DB format)
        record = db.iloc[i]
        try:
            model = record['Property']
            specifier = record['Specifier']
            compound_name = record['Name']
            raw_value = record['Raw_value']
            raw_units = record['Raw_unit']
            value_and_units = f"{raw_value} {raw_units}".strip()
        except:
            print(f"Error retrieving data from record {i}. Check the column names and format of the database.")
            continue

        models_set.add(model)
        compounds_set.add(compound_name)
        value_and_units_set.add(value_and_units)

        if model not in specifiers_set_per_model:
            specifiers_set_per_model[model] = set()
        if specifier != 'None':
            specifiers_set_per_model[model].add(specifier)

        if model not in value_and_units_set_per_model:
            value_and_units_set_per_model[model] = set()
        value_and_units_set_per_model[model].add(value_and_units)

        if iftemperature:
            raw_temp_value = record['raw_temp_value']
            raw_temp_units = record['raw_temp_units']
            temperature = f"{raw_temp_value} {raw_temp_units}".strip()
            if not temperature.startswith('room'):
                temperatures_not_room.add(temperature)
        
    #convert sets to lists for json serialization
    models_set = list(models_set)
    compounds_set = list(compounds_set)
    value_and_units_set = list(value_and_units_set)
    for model in specifiers_set_per_model:
        specifiers_set_per_model[model] = list(specifiers_set_per_model[model])
    for model in value_and_units_set_per_model:
        value_and_units_set_per_model[model] = list(value_and_units_set_per_model[model])
    if iftemperature:
        temperatures_not_room = list(temperatures_not_room)

    #save provisions files as json
    print('\n')
    save_json(specifiers_set_per_model, os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1]+"_specifiers_set_per_model.json"))
    save_json(models_set, os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1]+"_models_set.json"))
    save_json(compounds_set, os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1]+"_compounds_set.json"))
    save_json(value_and_units_set, os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1]+"_value_and_units_set.json"))
    save_json(value_and_units_set_per_model, os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1]+"_value_and_units_set_per_model.json"))
    if iftemperature:
        save_json(temperatures_not_room, os.path.join(provisions_folder, databasefilename.split('.')[0].split('/')[1]+"_temperatures_not_room.json"))
    print("Provisions files generated and saved in folder: ", provisions_folder)

    if iftemperature:
        return specifiers_set_per_model, models_set, compounds_set, value_and_units_set, value_and_units_set_per_model, temperatures_not_room
    elif not iftemperature:
        return specifiers_set_per_model, models_set, compounds_set, value_and_units_set, value_and_units_set_per_model


def recover_leading_spaces(text, chars, start=0, current="", results=None):
    """
    Recursively insert spaces before specified characters in a string.

    Args:
        text (str): The original text to process.
        chars (str): Characters before which spaces should be inserted.
        start (int): The current index in the text being processed.
        current (str): The current state of the processed text.
        results (list): A list to collect the combinations.

    Returns:
        list: A list of combinations with spaces inserted before specified characters.
    """
    if results is None:
        results = [text]
    
    if start >= len(text) or len(results) >= 10:
        if len(results) < 10:
            results.append(current)
        return results
    
    if text[start] in chars:
        if len(results) < 10:
            if start > 0:
                recover_leading_spaces(text, chars, start + 1, current + " " + text[start], results)
            if len(results) < 10:
                recover_leading_spaces(text, chars, start + 1, current + text[start], results)
    else:
        recover_leading_spaces(text, chars, start + 1, current + text[start], results)
    
    return results


import re

def remove_leading_and_trailing_spaces(text, lead_remove, trail_remove):
    """
    Remove leading and trailing spaces around specified characters.

    Args:
        text (str): The original text to process.
        lead_remove (str): Characters to remove leading spaces from.
        trail_remove (str): Characters to remove trailing spaces from.

    Returns:
        list: A list of variations of the text with spaces removed.
    """
    texts = []

    for lead_char in list(lead_remove) + ['']:
        text = re.sub(f"\s{lead_char}", f"{lead_char}", text)
        for trail_char in list(trail_remove) + ['']:
            text = re.sub(f"{trail_char}\s", f"{trail_char}", text)
            if text not in texts:
                texts.append(text)
    
    return texts


import uuid
from typing import List

def generate_unique_id(existing_ids: List[str]) -> str:
    """
    Generate a new unique custom ID.
    Args:
        existing_ids (List[str]): A list of existing IDs to check against.
    Returns:
        str: A new unique ID.
    """
    
    while True:
        new_id = uuid.uuid4().hex
        if new_id not in existing_ids:
            return new_id


from typing import Any, Dict, List, Optional

def find_key_by_value(element: Any, dictionary: Dict[Any, List[Any]]) -> Optional[Any]:
    """
    Find the key in a dictionary for a given element in its values.
    Args:
        element: The element to search for in the dictionary values.
        dictionary (Dict[Any, List[Any]]): The dictionary to search in.
    Returns:
        Optional[Any]: The key if the element is found, None otherwise.
    """
    return next((key for key, values in dictionary.items() if element in values), None)


def setup_argparse():
    parser = argparse.ArgumentParser(description="Convert CDE database to QA dataset")
    parser.add_argument("--input_csv", default="../CDEdatabase/db_for_QA.csv", help="Path to input file")
    parser.add_argument("--output_json", default="CDE-QA.json", help="Path to output JSON file")
    parser.add_argument("--provisions_folder", default="provisions", help="Path to provisions folder")
    parser.add_argument("--version", choices=["v1", "v2"], default="v2", help="Version of the dataset")
    parser.add_argument("--unanswerable_percentage", type=float, default=1.75, help="Percentage of unanswerable questions")
    parser.add_argument("--log_level", choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"], default="INFO", help="Logging level")
    return parser.parse_args()


def setup_logging(log_level):
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f"Invalid log level: {log_level}")
    logging.basicConfig(level=numeric_level, format='%(asctime)s - %(levelname)s - %(message)s')


candidates_for_leading_space_addition = r"Kcm"
candidates_for_leading_space_removal = r"K/-%:×"
candidates_for_trailing_space_removal = r"~/-<>%:×"

random.seed(42) # for reproducibility

def clean_value_and_units(units_if_any):
    units_if_any = units_if_any[:-1] if units_if_any.endswith("(") else units_if_any
    return units_if_any.strip()


def resolve_ZT_dashes(record):
    return f" {record['Raw_unit']}" if record['Raw_unit'] != "-" else ""


def get_material_answer(record):
    return (record['Name']).strip()


def get_value_and_units_answer(record):
    # NB leading space if there are units
    units_if_any = resolve_ZT_dashes(record)
    units_if_any = clean_value_and_units(units_if_any)
    return f"{record['Raw_value'].strip()} {units_if_any}"


def get_temperature_answer(record):
    if record['raw_temp_value'] != "-":
        temperature_answer = f"{record['raw_temp_value'].strip()} {record['raw_temp_units'].strip()}"
    else:
        temperature_answer = f"{record['raw_room_temperature'].strip()}"
    return temperature_answer[:-1] if temperature_answer.endswith("(") else temperature_answer


def pick_one_from_synonyms(synonyms):
    if not isinstance(synonyms, list):
        return synonyms
    
    # return the longest entry (but not more than 3 words) that doesn't start with 'room' or ends with ')'
    filtered_synonyms = [s for s in synonyms if not s.startswith('room') and not s.endswith(')') and not (len(s.split()) > 3)]
    if not filtered_synonyms:
        return random.choice(synonyms)
    
    return max(filtered_synonyms, key=len)


def find_all_possible_answer_starts(context, answer):
    start = 0
    answer_starts = []

    while True:
        start = context.find(answer, start)
        if start == -1:  # No more occurrences
            break
        answer_starts.append(start)
        start += 1  # Move past this match

    return answer_starts


def df_record_to_QAs(record, iftemperature):
    """
    Convert a database record to question-answer pairs.

    Args:
        record (pd.Series): A row from the CDE database.

    Returns:
        tuple: A tuple containing two lists - questions and answers.
    """

    # every record is a single occurance, no synonyms

    #units_if_any = resolve_ZT_dashes(record)
    #units_if_any = clean_value_and_units(units_if_any)

    A1_valunits = get_value_and_units_answer(record)
    
    if iftemperature:
        Q2_temperature = f"At what temperature was the value of {A1_valunits} recorded?"
        A2_temperature = get_temperature_answer(record)
        
        Q3_specifier = f"Which property was recorded to be {A1_valunits} at {A2_temperature}?"
    elif not iftemperature:
        Q3_specifier = f"Which property was recorded to be {A1_valunits}?"
    
    A3_selected_specifier = record['Specifier']
    if A3_selected_specifier != "None":
        if iftemperature:
            Q4_material = f"Which material was recorded to have a {A3_selected_specifier} of {A1_valunits} at {A2_temperature}?"
        elif not iftemperature:
            Q4_material = f"Which material was recorded to have a {A3_selected_specifier} of {A1_valunits}?"
        
        A4_material = get_material_answer(record)
        
        if iftemperature:
            questions = [Q2_temperature, Q3_specifier, Q4_material]
            answers = [A2_temperature, A3_selected_specifier, A4_material]
        elif not iftemperature:
            questions = [Q3_specifier, Q4_material]
            answers = [A3_selected_specifier, A4_material]
    else:
        if iftemperature:
            questions = [Q2_temperature, Q3_specifier]
            answers = [A2_temperature, A3_selected_specifier]
        elif not iftemperature:
            questions = [Q3_specifier]
            answers = [A3_selected_specifier]

    return questions, answers
        

# specifier (property) -> compound_name -> raw_value + raw_units -> temperature

# randomly choose a different specifier, compound, value and units, or temperature kind
# if the chosen one is already in the context, call the function Recursively to choose another one
def get_unfindable_datapoint(datapoint, datapoint_kind, context, provisionsdict=[]):
    """
    Generate an unfindable datapoint for creating unanswerable questions.

    Args:
        datapoint (str): The original datapoint.
        datapoint_kind (str): The type of datapoint ('specifier', 'compound', 'value_and_units', or 'temperature').
        context (str): The context in which the datapoint should not be found.

    Returns:
        str: An unfindable datapoint of the specified kind.
    """
    
    #first create provisionsdict variables from the dictionary
    if provisionsdict != []:
        compounds_set = provisionsdict['compounds_set']
        models_set = provisionsdict['models_set']
        specifiers_set_per_model = provisionsdict['specifiers_set_per_model']
        value_and_units_set_per_model = provisionsdict['value_and_units_set_per_model']
        value_and_units_set = provisionsdict['value_and_units_set'] 
        if "temperatures_not_room" in provisionsdict:
            temperatures_not_room = provisionsdict['temperatures_not_room']


    # get a specifier from a different model (because a specifier from the same model should still have an answer?)
    if datapoint_kind == "specifier" and datapoint != "None":
        try:
            model_from_specifier = [model for model in models_set if datapoint.strip() in specifiers_set_per_model[model]][0]
        except IndexError:
            print(f"Specifier >{datapoint}< not found in any model's specifiers. (check specifiers_set_per_model)")
            return "None"
        different_model = random.choice([m for m in models_set if m != model_from_specifier])
        different_specifier = random.choice(specifiers_set_per_model[different_model])
        if different_specifier in context:
            # print(f"Found specifier >{different_specifier}< (changed from {datapoint}) in '{context}' (should not be there)")
            get_unfindable_datapoint(datapoint, datapoint_kind, context)
        else:
            return different_specifier
        
    if datapoint_kind == "compound":
        different_compound = random.choice(compounds_set)
        if different_compound in context:
            # print(f"Found compound >{different_compound}< (changed from {datapoint}) in '{context}' (should not be there)")
            get_unfindable_datapoint(datapoint, datapoint_kind, context)
        else:
            return different_compound
        
    # get value and units from the same model (unlikely to coincide with the original one)
    if datapoint_kind == "value_and_units":
        model_from_value_and_units = find_key_by_value(datapoint, value_and_units_set_per_model)
        if not model_from_value_and_units:
            print(f"Value and units [{datapoint}] not found in any model's raw_values. Pick randomly.")
            model_from_value_and_units = random.choice(models_set)
        
        different_value_and_units = random.choice(value_and_units_set_per_model[model_from_value_and_units])
        if different_value_and_units in context:
            # print(f"Found valunits >{different_value_and_units}< (changed from {datapoint}) in '{context}' (should not be there)")
            # run again until we get a different one. Can get stuck in infinite loop?
            get_unfindable_datapoint(datapoint, datapoint_kind, context)
        else:
            return different_value_and_units
        
    if datapoint_kind == "temperature":
        # ignore the room temperature cases because they are too frequent (and it's hard to pick out their synonyms)
        different_temperature = random.choice(temperatures_not_room)
        if different_temperature in context:
            # print(f"Found temperature >{different_temperature}< (changed from {datapoint}) in '{context}' (should not be there)")
            get_unfindable_datapoint(datapoint, datapoint_kind, context)
        else:
            return different_temperature
    

# using a choice between which single datapoint to sabotage. Could also do it with possibility for multiple ones
def df_record_to_unanswerable_QAs(record, iftemperature, provisionsdict=[]):
    """
    Generate unanswerable questions from a database record.

    Args:
        record (pd.Series): A row from the thermoelectric database.

    Returns:
        tuple: A tuple containing two lists - unanswerable questions and empty answers.
    """
    context = record['contexts']
    
    # returns 3 unanswerable QAs per record
    unanswerable_questions = []

    # actual answers
    A1_valunits = get_value_and_units_answer(record)
    if iftemperature:
        A2_temperature = get_temperature_answer(record)
    A3_selected_specifier = record['Specifier']
    # material answer not needed, just remains unanswered

    # Q2: unfindable value and units -> looking for temperature
    unfindable_valunits = get_unfindable_datapoint(A1_valunits, "value_and_units", context, provisionsdict)
    if iftemperature:
        unanswerable_Q2_temperature = f"At what temperature was the value of {unfindable_valunits} recorded?"
        unanswerable_questions.append(unanswerable_Q2_temperature)
    # print(f"unanswerable_Q2_temperature: {unanswerable_Q2_temperature}")

    # Q3: unfindable value and units, or temperature -> looking for specifier
    # choose to sabotage valunits or temperature
    if not iftemperature:
        unfindable_valunits = get_unfindable_datapoint(A1_valunits, "value_and_units", context, provisionsdict)
        unanswerable_Q3_specifier = f"Which property was recorded to be {unfindable_valunits}?"# at {A2_temperature}?"
    elif iftemperature:
        sabotage_choice = random.choice([1,2])
        if sabotage_choice == 1:
            unfindable_valunits = get_unfindable_datapoint(A1_valunits, "value_and_units", context, provisionsdict)
            unanswerable_Q3_specifier = f"Which property was recorded to be {unfindable_valunits}?"# at {A2_temperature}?"
        else:
            unfindable_temperature = get_unfindable_datapoint(A2_temperature, "temperature", context, provisionsdict)
            unanswerable_Q3_specifier = f"Which property was recorded to be {A1_valunits} at {unfindable_temperature}?"

    unanswerable_questions.append(unanswerable_Q3_specifier)
    # print(f"unanswerable_Q3_specifier: {unanswerable_Q3_specifier}")

    # Q4: unfindable value and units, temperature, or specifier -> looking for material
    # choose to sabotage valunits, temperature, or specifier
    if not iftemperature:
        if A3_selected_specifier != "None":
            sabotage_choice = random.choice([1,2])
            if sabotage_choice == 1:
                unfindable_valunits = get_unfindable_datapoint(A1_valunits, "value_and_units", context, provisionsdict)
                unanswerable_Q4_material = f"Which material was recorded to have a {A3_selected_specifier} of {unfindable_valunits}?"# at {A2_temperature}?"
            else:
                unfindable_specifier = get_unfindable_datapoint(A3_selected_specifier, "specifier", context, provisionsdict)
                unanswerable_Q4_material = f"Which material was recorded to have a {unfindable_specifier} of {A1_valunits}?"# at {A2_temperature}?"
    
    if iftemperature:
        if A3_selected_specifier != "None":
            sabotage_choice = random.choice([1,2,3])
            if sabotage_choice == 1:
                unfindable_valunits = get_unfindable_datapoint(A1_valunits, "value_and_units", context, provisionsdict)
                unanswerable_Q4_material = f"Which material was recorded to have a {A3_selected_specifier} of {unfindable_valunits}?"# at {A2_temperature}?"
            elif sabotage_choice == 2:
                unfindable_temperature = get_unfindable_datapoint(A2_temperature, "temperature", context, provisionsdict)
                unanswerable_Q4_material = f"Which material was recorded to have a {A3_selected_specifier} of {A1_valunits} at {unfindable_temperature}?"
            else:
                unfindable_specifier = get_unfindable_datapoint(A3_selected_specifier, "specifier", context, provisionsdict)
                unanswerable_Q4_material = f"Which material was recorded to have a {unfindable_specifier} of {A1_valunits}?"# at {A2_temperature}?"

        unanswerable_questions.append(unanswerable_Q4_material)
        # print(f"unanswerable_Q4_material: {unanswerable_Q4_material}")

    no_answers = ["" for _ in unanswerable_questions]
    return unanswerable_questions, no_answers


def main():
    """
    Main execution of the script. It proceeds as follows:
    1. Loads/creates provisions files to assist with generating unanswerable questions
    2. Loads the CDE-generated database
    3. Processes each record to retrieve context (and shorten it if required, or discard it if it's too long)
    4. Generates answerable and unanswerable questions for each record
    5. Creates a SQuAD-format JSON file with the generated QA pairs
    6. Saves the dataset and provides statistics on the conversion process
    """

    #first generate provisions files (if not already generated)
    #check if provisions files already exist, if not generate them
    if getyorninput("Default database name, provisions folder and filenames? Y/N: "):
        provisions_folder = "provisions"
        databasename = "./db_for_QA.csv"
        print('Using default database name, provisions folder and filenames:')
    else: 
        foldername = input("Enter the name of the folder containing the files/folders to work with: ")
        databasename = foldername + '/' + input("Enter the name of the database file (including extension .csv/.json/.jsonl): ")
        provisions_folder = foldername + '/' + input("Enter the name of the provisions folder (e.g. provisions): ")
    
    print(f"Using database name: {databasename}")
    print(f"Using provisions folder: {provisions_folder}")
    iftemperature = getyorninput("Does the database contain required temperature information for each record? Y/N: ")
    
    #create provisions folder if it doesn't exist
    if not os.path.exists(provisions_folder):
        os.makedirs(provisions_folder)

    #load/generate provisions files
    if not iftemperature:
        specifiers_set_per_model, models_set, compounds_set, value_and_units_set, value_and_units_set_per_model = provisions_generation(databasename, iftemperature, provisions_folder=provisions_folder)
        provisionsdict = {'specifiers_set_per_model': specifiers_set_per_model, 'models_set': models_set, 'compounds_set': compounds_set, 'value_and_units_set': value_and_units_set, 'value_and_units_set_per_model': value_and_units_set_per_model}
    elif iftemperature:
        specifiers_set_per_model, models_set, compounds_set, value_and_units_set, value_and_units_set_per_model, temperatures_not_room = provisions_generation(databasename, iftemperature, provisions_folder=provisions_folder)
        provisionsdict = {'specifiers_set_per_model': specifiers_set_per_model, 'models_set': models_set, 'compounds_set': compounds_set, 'value_and_units_set': value_and_units_set, 'value_and_units_set_per_model': value_and_units_set_per_model, 'temperatures_not_room': temperatures_not_room}
    logging.info("Provisions files generated.")
    print("Provisions files successfully generated/loaded.")

    #now proceeding with the main function to generate the QA dataset
    #prelims
    args = setup_argparse()
    setup_logging(args.log_level)
    
    random.seed(42) # for reproducibility  
    version = args.version
    percentage_of_unanswerable_questions = args.unanswerable_percentage
    
    QA_Dataset = {"data": [], "version": version}
    count_ = 0
    answers_starts_not_found = []
    answers_starts_not_found_per_property = {p: [] for p in models_set}
    number_of_answerable_questions = 0
    number_of_unanswerable_questions = 0
    number_of_multi_index_answers = 0
    contextistoolongcounter = 0
    toomanyanswerscount = 0

    logging.info(f"Number of unique compounds: {len(compounds_set)}")
    print(f"Number of unique compounds: {len(compounds_set)}")
    logging.info(f"Number of unique value and units: {len(value_and_units_set)}")  
    print(f"Number of unique value and units: {len(value_and_units_set)}")

    #loading database
    try:
        if databasename.endswith('.csv'):
            db = pd.read_csv(databasename)
        elif databasename.endswith('.jsonl'):
            db = pd.read_json(databasename, lines=True)
        elif databasename.endswith('.json'):
            db = pd.read_json(databasename)
    except FileNotFoundError:
        logging.error(f"Input database file not found: {databasename}")
        print(f"Input database file not found: {databasename}")
        raise
    except pd.errors.EmptyDataError:
        logging.error(f"Input database file is empty: {databasename}")
        print(f"Input database file is empty: {databasename}")
        raise

    #big loop through all records
    recordcount = 0                        
    for i in tqdm(range(len(db))):
        recordcount += 1
        #every 10000 print stats
        if recordcount % 10000 == 0:
            print(f"\nProcessing record {recordcount}/{len(db)}...")
            print('Current statistics:')
            print('Total number of questions so far: ', count_)
            print('Failed answerable questions so far: ', len(answers_starts_not_found))
            print('Percentage of failed answerable questions so far: ', len(answers_starts_not_found)/number_of_answerable_questions*100.0 if number_of_answerable_questions > 0 else 0)
            print('Number of answerable questions so far: ', number_of_answerable_questions)
            print('Number of unanswerable questions so far: ', number_of_unanswerable_questions)
            print('Number of multi-index answers so far: ', number_of_multi_index_answers)
            print('Number of contexts that were too long so far: ', contextistoolongcounter)
            print('Question breakdown:')
            print(' - \"Which property had X value\" : ', len([q for q in QA_Dataset['data'] if any('Which property was recorded to be' in qa['question'] for qa in q['paragraphs'][0]['qas'])]))
            print(' - \"Which material had X property\" : ', len([q for q in QA_Dataset['data'] if any('Which material was recorded to have a' in qa['question'] for qa in q['paragraphs'][0]['qas'])]))
            print(' - unanswerable \"Which property had X value\" : ', len([q for q in QA_Dataset['data'] if any('Which property was recorded to be' in qa['question'] and qa['is_impossible'] for qa in q['paragraphs'][0]['qas'])]))
            print(' - unanswerable \"Which material had X property\" : ', len([q for q in QA_Dataset['data'] if any('Which material was recorded to have a' in qa['question'] and qa['is_impossible'] for qa in q['paragraphs'][0]['qas'])]))

        record = db.iloc[i]
        # this is not true. there exist duplicates. should I get a hash from the context?
        entry_dict = {'title': f'{"sentence" if version == "v1" else "paragraph"}{f"{i+1}".zfill(3)}',
                      'doi': record['DOI'].replace('-', '/', 1).replace('/', '/', 1).replace('.txt', '').replace('.html', '').replace('.xml', ''),
                      'paragraphs': []}
        
        # NB I only have one paragraph per entry (title)
        paragraphs = [{'context': "", 'qas': []}]
        
        #loading context
        if len(record['contexts']) == 1:
            context = record['contexts'][0]
        elif len(record['contexts']) > 1:
            #contextistoolongcounter += 1
            #continue
            
            #first remove contexts containing http, then combine
            record['contexts'] = [c for c in record['contexts'] if 'http' not in c]
            fullcombcontext = " ".join(record['contexts'])
            #count number of spaces in fullcombcontext and if more than 450, split full by '.' 
            #and remove first and last sentence and check again
            if fullcombcontext.count(' ') > 450:
                sentences = fullcombcontext.split('.')
                fullcombcontext = '. '.join(sentences[1:-1])
                if fullcombcontext.count(' ') > 480:
                    #logging.warning(f"Context for record {i} is too long even after removing first and last sentences.")
                    contextistoolongcounter += 1
                    #skip record as no context to work with
                    continue

            context = fullcombcontext


        #create answerable questions:
        questions, answers = df_record_to_QAs(record, iftemperature)

        for question, answer in zip(questions, answers):

            # processed answers contains possible variations of the answer (e.g. with leading spaces)
            # but only one could be found in the context
            processed_answers = recover_leading_spaces(answer, candidates_for_leading_space_addition)
            processed_answers.extend(remove_leading_and_trailing_spaces(answer,
                                        candidates_for_leading_space_addition,
                                        candidates_for_leading_space_removal))
            
            found_answer = False

            for processed_answer in processed_answers:
                answer_start = context.find(processed_answer)
                if answer_start != -1:
                    # if one is found, try and find all the possible answer starts. Not optimal but the code was already set up for it
                    answer_start_options = find_all_possible_answer_starts(context, processed_answer)
                    if len(answer_start_options) > 1:
                        number_of_multi_index_answers += 1
                        # print(f"Multiple answer starts found for question: {question} with answer: {answer}")
                        # print(f"Context: {context}")
                        # print(f"Answer starts: {answer_start_options}")
                        # print()
                        answers_for_data = []
                        for answer_start_option in answer_start_options:
                            answers_for_data.append({'text': processed_answer, 'answer_start': answer_start_option})
                    else:
                        answers_for_data = [{'text': processed_answer, 'answer_start': answer_start}]

                    #only add QA if number of answer starts is less than 4
                    if len(answers_for_data) > 4:
                        #logging.warning(f"Skipping question due to too many answer start options ({len(answer_start_options)}): {question} with answer: {answer} in context: {context}")
                        toomanyanswerscount += 1
                        found_answer = True # to avoid adding to the answers_starts_not_found list, even though we are not adding the QA pair to the dataset
                        break
            
                    uuid_ = generate_unique_id([q['id'] for q in paragraphs[0]['qas']])
                    paragraphs[0]['qas'].append({'question': question, 'id': f"{uuid_}",
                                                'answers': answers_for_data,
                                                'is_impossible': False})
                    count_ += 1
                    found_answer = True
                    number_of_answerable_questions += 1
                    break

            if not found_answer:
                answers_starts_not_found.append([question, answer, context])
                answers_starts_not_found_per_property[record['Property']].append([question, answer, context])

                # if record['model'] == 'ZT':
                    # ZT has the most problems, so print the failed cases
                    # print(f"Answer not found for question: {question} with answer: {answer}")
                    # print(f"Context: {context}")
                    # print()
                    

        # unanswerable questions (subset):
        if version == "v2":
            unanswerable_questions, no_answers = df_record_to_unanswerable_QAs(record, iftemperature, provisionsdict)
            # random subset of unanswerable questions based on percentage (typically 50%)
            # Dynamically the percentage. Because unanswerable questions never fail (so always 2/3 per record available to choose from (3 if iftemperature))
            # while answerable questions can fail if the answer_start isn't found within the context (so always fewer than 3)
            if number_of_answerable_questions == 0:
                print("No answerable questions found yet.")
                adjusted_percentage = 0
            else:
                adjusted_percentage = percentage_of_unanswerable_questions * (number_of_answerable_questions - len(answers_starts_not_found)) / number_of_answerable_questions
            # manual adjustment
            # adjusted_percentage = 2.74 / 6
            random_subset_of_unanswerable_questions = (uq for uq in unanswerable_questions if random.random() <= adjusted_percentage)

            for question in random_subset_of_unanswerable_questions:
                uuid_ = generate_unique_id([q['id'] for q in paragraphs[0]['qas']])
                paragraphs[0]['qas'].append({'question': question, 'id': f"{uuid_}",
                                             'answers': [{'text': [], 'answer_start': []}],
                                             'is_impossible': True})
                number_of_unanswerable_questions += 1
                count_ += 1

        # add to dataset
        paragraphs[0]['context'] = context
        entry_dict['paragraphs'].extend(paragraphs)
        QA_Dataset['data'].append(entry_dict)
    
    # end of big loop ^

    #some grammatical postprocessing
    coulombicrepcount = 0
    pluralcount = 0
    articlecount = 0
    #loop through questions 
    for entry in QA_Dataset['data']:
        for paragraph in entry['paragraphs']:
            for qa in paragraph['qas']:
                if 'coulombic' in qa['question'] or 'Coulombic' in qa['question']:
                    #replace 'coulombic' with 'coulombic efficiency' in questions
                    qa['question'] = qa['question'].replace('coulombic of', 'coulombic efficiency of')
                    qa['question'] = qa['question'].replace('Coulombic of', 'Coulombic efficiency of')
                    coulombicrepcount += 1
                if 'conductivities' in qa['question'] or 'capacities' in qa['question'] or 'energies' in qa['question'] or 'efficiencies' in qa['question']:
                    #if plural remove the a
                    qa['question'] = qa['question'].replace('have a', 'have')
                    pluralcount += 1
                if 'electr' in qa['question'] or 'energ' in qa['question']:
                    #if specifier starts with vowel replace a with an
                    qa['question'] = qa['question'].replace('have a electr', 'have an electr')
                    qa['question'] = qa['question'].replace('have a energ', 'have an energ')
                    articlecount += 1

    #print stats at end
    print(f"\nProcessing record {recordcount}/{len(db)}...")
    print('Current statistics:')
    print('Total number of questions so far: ', count_)
    print('Failed answerable questions so far: ', len(answers_starts_not_found))
    print('Percentage of failed answerable questions so far: ', len(answers_starts_not_found)/number_of_answerable_questions*100.0 if number_of_answerable_questions > 0 else 0)
    print('Number of answerable questions so far: ', number_of_answerable_questions)
    print('Number of unanswerable questions so far: ', number_of_unanswerable_questions)
    print('Number of multi-index answers so far: ', number_of_multi_index_answers)
    print('Number of questions skipped due to too many answer start options: ', toomanyanswerscount)
    print('Number of contexts that were too long so far: ', contextistoolongcounter)
    print('Minor adjustments in post:')
    print(' - Number of questions with \"coulombic\" replaced with \"coulombic efficiency\": ', coulombicrepcount)
    print(' - Number of questions with plural specifiers adjusted: ', pluralcount)
    print(' - Number of questions with article adjusted: ', articlecount)
    print('Question breakdown:')
    print(' - \"Which property had X value\" : ', len([q for q in QA_Dataset['data'] if any('Which property was recorded to be' in qa['question'] for qa in q['paragraphs'][0]['qas'])]))
    print(' - \"Which material had X property\" : ', len([q for q in QA_Dataset['data'] if any('Which material was recorded to have a' in qa['question'] for qa in q['paragraphs'][0]['qas'])]))
    print(' - unanswerable \"Which property had X value\" : ', len([q for q in QA_Dataset['data'] if any('Which property was recorded to be' in qa['question'] and qa['is_impossible'] for qa in q['paragraphs'][0]['qas'])]))
    print(' - unanswerable \"Which material had X property\" : ', len([q for q in QA_Dataset['data'] if any('Which material was recorded to have a' in qa['question'] and qa['is_impossible'] for qa in q['paragraphs'][0]['qas'])]))

   # example entry
    logging.debug(f"Example entry: {QA_Dataset['data'][0]}")
    logging.info(f"Total number of questions: {count_}")
    logging.info(f"Failed answerable questions: {len(answers_starts_not_found)}. Percentage failed: {len(answers_starts_not_found)/number_of_answerable_questions*100.0:.2f}%")
    logging.info(f"Number of answerable questions: {number_of_answerable_questions}. Multiples of records: {number_of_answerable_questions/len(db):.2f}")
    logging.info(f"Number of unanswerable questions: {number_of_unanswerable_questions}. Multiples of records: {number_of_unanswerable_questions/len(db):.2f}")
    logging.info("Answers not found per property: %s", {p: len(answers_starts_not_found_per_property[p]) for p in answers_starts_not_found_per_property})
    logging.info(f"Number of multi-index answers: {number_of_multi_index_answers}")

    with open(foldername+'/'+"not_found_answers_per_property.json", 'w') as f:
        json.dump(answers_starts_not_found_per_property, f, indent=4)

    # saving:
    save_name = foldername + '/' + args.output_json

    if not os.path.exists(save_name):
        save_json(QA_Dataset, save_name)
        logging.info(f"File saved: {save_name}")
        save_json(answers_starts_not_found, foldername+'/'+"not_found_answers.json")
    else:
        logging.warning(f"File {save_name} already exists")

        response = input("Do you want to overwrite the file? (y/n): ")

        if response.lower() == "y":
            save_json(QA_Dataset, save_name)
            save_json(answers_starts_not_found, foldername+'/'+"not_found_answers.json")
            logging.info("File overwritten")
        else:
            logging.info("File not saved")

if __name__ == "__main__":
    main()