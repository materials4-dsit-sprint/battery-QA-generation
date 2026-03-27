"""

Script to print statistics about and sample questions from a QA dictionary .json.
Prints statistics and sampled questions in a human readable format to terminal.

.. codeauthor:: A. Finlay Gerrand (afg36@cam.ac.uk)

"""


def print_sample(sample):
    for i, qa in enumerate(sample, 1):
        print(f"--- QA {i} ---")
        print(f"Title:    {qa['title']}")
        print(f"Question: {qa['question']}")
        print(f"Impossible: {qa['is_impossible']}")
        if not qa['is_impossible']:
            texts = [a['text'] for a in qa['answers']]
            print(f"Answers:  {texts}")
        print(f"Context snippet: ...{qa['context'][:200]}...")
        print()


def main():
    """
    Overall function to sample questions from a QA dictionary .json and print them in a human readable format to terminal.
    """

    import json
    import random
    from pipelineutils import getyorninput

    #first load the CDE database
    filename = input("Enter the filename of the QA dictionary .json to sample questions from: ")
    filename = filename.replace('.json', '') + '.json' #ensure the filename ends with .json
    with open(filename, "r") as f:
        qadict = json.load(f)

    #first calculate statistics. How many Qs, How many impossible Qs, how many answers, how many unique contexts, how many unique papers?
    num_qs = sum(len(para['qas']) for entry in qadict['data'] for para in entry['paragraphs'])
    num_impossible_qs = sum(qa['is_impossible'] for entry in qadict['data'] for para in entry['paragraphs'] for qa in para['qas'])
    num_answers = sum(len(qa['answers']) for entry in qadict['data'] for para in entry['paragraphs'] for qa in para['qas'])
    unique_contexts = set(para['context'] for entry in qadict['data'] for para in entry['paragraphs'])
    unique_papers = set(entry['doi'] for entry in qadict['data'])
    #also calculate frequencies of number of answers per Q
    from collections import Counter
    answer_counts = Counter(len(qa['answers']) for entry in qadict['data'] for para in entry['paragraphs'] for qa in para['qas'])
    print(f"\nTotal questions: {num_qs}")
    print(f"Answerable questions: {num_qs - num_impossible_qs}")
    print(f"Impossible questions: {num_impossible_qs}")
    print(f" - Ratio of answerable to impossible: {(num_qs - num_impossible_qs) / num_impossible_qs:.2f}")
    print(f"Total answers: {num_answers}")
    print(f"Unique contexts: {len(unique_contexts)}")
    print(f"Unique papers: {len(unique_papers)}")
    print('Answer count frequencies:')
    for count, freq in sorted(answer_counts.items()):
        print(f"  {count} answers: {freq} questions")

    #sample questions from the dictionary and print them in a human readable format
    if getyorninput("Do you want to sample questions from the dictionary and print them? (y/n): "):
        num_samples = int(input("Enter the number of questions to sample: "))
    
        # Flatten all QA pairs with their context and metadata
        all_qas = []
        for entry in qadict['data']:
            for para in entry['paragraphs']:
                context = para['context']
                for qa in para['qas']:
                    all_qas.append({
                        'title': entry['title'],
                        'doi':   entry.get('doi', ''),
                        'context': context,
                        'question': qa['question'],
                        'answers': qa['answers'],
                        'is_impossible': qa['is_impossible'],
                        'id': qa['id']
                    })

        sample = random.sample(all_qas, min(num_samples, len(all_qas)))
        print_sample(sample)


if __name__ == "__main__":
    main()