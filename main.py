from collections import defaultdict

import html
import math
import re


def read_nouns(max_words, n):
    # https://www.dict.cc/translation_file_request.php
    with open('de-en.txt') as file:
        count = 0
        for line in file:
            line = line.strip()
            if line.startswith('#'): continue
            if len(line) == 0: continue

            parts = line.split('\t')
            if len(parts) < 3: continue
            word, kind = parts[0], parts[2]
            if kind != 'noun': continue
            word = html.unescape(word)

            if '{m}' in word:
                gender = 'm'
            elif '{n}' in word:
                gender = 'n'
            elif '{f}' in word:
                gender = 'f'
            else:
                continue

            word = re.sub(r'\(.*?\)', '', word)
            word = re.sub(r'\[.*?\]', '', word)
            word = re.sub(r'\{.*?\}', '', word)
            word = re.sub(r'\<.*?\>', '', word)
            word = ' '.join(word.split())

            if ',' in word: continue
            if ' ' in word: continue
            if len(word) == 0: continue

            word = word.ljust(n, '*')
            yield gender, word

            count += 1
            if count > max_words: break


def to_ngrams(word, n):
    assert n > 0 and n <= len(word)

    ngrams = []
    for i in range(len(word) - n + 1):
        ngram = word[i:i + n]
        ngrams.append(ngram)

    return ngrams


def to_suffix_prefix(word, n):
    # yield '^' + word[:+n]
    yield word[-n:]


def main():
    n = 4

    max_labels = 1000

    figure_width = 200
    max_words = float('+inf')

    # fn_analyze = to_ngrams
    fn_analyze = to_suffix_prefix


    print('[I] computing stats')
    stats = defaultdict(lambda: defaultdict(int))
    for gender, word in read_nouns(max_words, n):
        for label in fn_analyze(word, n):
            stats[gender][label] += 1


    print('[I] determining labels')
    totals = defaultdict(int)
    for values in stats.values():
        for label, count in values.items():
            totals[label] += count
    labels = sorted(totals.items(), key=lambda x: x[1], reverse=True)
    labels = labels[:max_labels]
    labels = [label for label, _ in labels]


    print('[I] clustering results')
    def gender_group(label):
        counts = [
            (gender, stats[gender][label] / totals[label])
            for gender in ['m', 'n', 'f']
        ]
        total = sum(count for _, count in counts)
        counts.sort(key=lambda x: x[1], reverse=True)
        return counts
    labels.sort(key=gender_group, reverse=True)


    print('[I] determining points')
    points = {'m': [], 'n': [], 'f': []}
    for gender, data in points.items():
        for label in labels:
            data.append(stats[gender][label])


    print('[I] normalizing points')
    for i in range(len(labels)):
        total = 0
        total += points['m'][i]
        total += points['n'][i]
        total += points['f'][i]
        assert total > 0

        points['m'][i] /= total
        points['n'][i] /= total
        points['f'][i] /= total


    print('[I] plotting')
    import matplotlib.pyplot as plt
    with plt.xkcd():
        plt.rcParams['font.family'] = 'monospace'
        fig, axes = plt.subplots(layout='constrained', figsize=(figure_width, 5))
        axes.margins(x=0, tight=True)
        xlabels = [
            str(totals[label]) + '-' + label
            for label in labels
        ]
        res = axes.grouped_bar(points, tick_labels=xlabels, group_spacing=1)
        for container in res.bar_containers:
            axes.bar_label(container, fmt='', padding=3)
        axes.legend(loc='center', bbox_to_anchor=(0, 1.1), ncols=len(points))
        plt.xticks(rotation=60)
        plt.savefig('plot.png', dpi=300)


if __name__ == '__main__':
    main()
