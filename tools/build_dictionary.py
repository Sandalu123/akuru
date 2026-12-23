"""Build assets/dict/words.txt.gz from the word-frequency file of github.com/kasunw22/sinhala-para-dict (MIT).
  build_dictionary.py path/to/all_counts.txt
The file is "word,count", most frequent first. One word per line is written, in the same order."""
import gzip, os, re, sys

LIMIT = 50000
WORD = re.compile("[\u0d85-\u0dc6][\u0d82-\u0df3\u200d]+")
# a joiner is only valid after the hal mark, and a consonant takes only one vowel sign
BAD_JOIN = re.compile("(?<!\u0dca)\u200d|[\u0dca-\u0ddf]{2}")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "dict", "words.txt.gz")

def main(source):
    words, seen = [], set()
    with open(source, encoding="utf-8-sig", errors="ignore") as f:
        for line in f:
            w = line.rpartition(",")[0].strip()
            if w not in seen and WORD.fullmatch(w) and not BAD_JOIN.search(w):
                seen.add(w); words.append(w)
                if len(words) == LIMIT:
                    break
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f, gzip.GzipFile("", "wb", 9, f, mtime=0) as z:
        z.write("\n".join(words).encode("utf-8"))
    print(len(words), "words ->", os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
