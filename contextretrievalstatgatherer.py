"""

Script to gather statistics about context retrieval for a CDE database.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""

def main():
    """
    Main function to gather and print statistics about context retrieval for a CDE database.
    """

    #first open the CDE database dictionary .jsons and load them
    import json
    filename = input("Enter the filename of the CDE database dictionary .jsons to gather statistics about: ")
    filename = filename.replace('.json', '') 
    ogfilename = filename + '.json' #ensure the filename ends with .json
    contextsfilename = filename + '_withcontexts.json' #ensure the filename ends with .json

    with open(ogfilename, "r") as f:
        ogdbdict = json.load(f)
    
    with open(contextsfilename, "r") as f:
        contextsdbdict = json.load(f)

    #calculate statistics about context retrieval
    #how many records have contexts, frequency of multiple contexts
    num_records = len(ogdbdict)
    num_with_contexts = sum(1 for record in contextsdbdict if record['contexts'])
    num_without_contexts = num_records - num_with_contexts

    from collections import Counter
    num_contexts_per_record = Counter(len(record['contexts']) for record in contextsdbdict)

    print(f"\nTotal records: {num_records}")
    print(f"Records with contexts retrieved: {num_with_contexts} ({num_with_contexts / num_records:.2%})")
    print(f"Records without contexts retrieved: {num_without_contexts} ({num_without_contexts / num_records:.2%})")
    print("\nFrequency of number of contexts retrieved per record:")
    #print in order of number of contexts, and print percentage too. If more than 5 then group into '5+' category
    for num_contexts, freq in sorted(num_contexts_per_record.items()):
        if num_contexts > 5:
            #add all of the frequencies of records with more than 5 contexts together
            total_freq = sum(freq for num_contexts, freq in num_contexts_per_record.items() if num_contexts > 5)
            print(f"  6+ contexts: {total_freq} records ({total_freq / num_records:.2%})")
            break
        else:
            print(f"  {num_contexts} contexts: {freq} records ({freq / num_records:.2%})")


if __name__ == "__main__":
    main()