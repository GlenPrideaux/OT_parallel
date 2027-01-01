import csv, json, re, argparse
from pathlib import Path
from definitions import *
# Matches Unicode letters OR Hebrew cantillation/vowel marks (\u0591-\u05C7)
CHAR = r"(?:[^\W\d_]|[\u0591-\u05C7])"
JOINER = r"['’\-\u05BE]"  # Includes Hebrew maqaf (\u05BE) if needed, or remove \u05BE to split on it

WORD_RE = re.compile(
    rf"(?<!{CHAR})(?<!\d)(?<!_){CHAR}+(?:{JOINER}{CHAR}+)*(?!{CHAR})(?!\d)(?!_)"
)
NUMBER_RE = re.compile(r"\b\d+(/\d*)?\b")

def count_re_matches(dict, target):
    n = 0
    for v in dict:
        n = n + len(re.findall(target, dict[v]))
    return n
def count_matches(dict, target):
    n = 0
    for v in dict:
        n = n + dict[v].count(target)
    return n

def count_words(string):
    return len(WORD_RE.findall(string))+len(NUMBER_RE.findall(string))-2;

def count_fn_words(dict):
    n = 0;
    for v in dict:
        parts = dict[v].split(FOOTNOTE_DELIM)
        if(len(parts)>1):
            for i in range(1, len(parts), 2):
                fn = parts[i].strip()
                if fn:
                    n = n + count_words(fn)
    return n
def count_non_fn_words(dict):
    n = 0;
    for v in dict:
        parts = dict[v].split(FOOTNOTE_DELIM)
        for i in range(0, len(parts), 2):
            fn = parts[i].strip()
            if fn:
                n = n + count_words(fn)
    return n

def main():
    parser = argparse.ArgumentParser(description="Count chapters, verses and words")
    parser.add_argument("book", help="book name")
    parser.add_argument("--source", "-s", default = "Brenton", help = "web or Brenton or Prideaux: check which input"
    )

    args = parser.parse_args()

    ROOT = Path(__file__).resolve().parents[1]

    INDEX = ROOT / "index.mk"
    with INDEX.open(newline="", encoding="utf-8") as f:
        web = None
        for r in csv.DictReader(f, delimiter=' ', fieldnames=['bookid','equal','book','web','webbe','Brenton','Prideaux']):
            if args.book.strip().replace(' ','_').lower() == r["book"].strip().lower():
                web = r["web"]
                webbe = r["webbe"]
                brenton = r["Brenton"]
                prideaux = r["Prideaux"]
                break
    if web == None:
        raise ValueError(f"No match found for book name: {args.book}")

    #print(f"web={web}\nwebbe={webbe}\nbrenton={brenton}\nprideaux={prideaux}\n\n")
    # use the mapping override file ... if it doesn't exist fall back to the generated mapping file
        
    MT = ROOT / web
    MTB = ROOT / webbe
    LXX = ROOT / brenton
    Prideaux = ROOT / prideaux

    if args.source.lower() == "web":
        source = MT
    elif args.source.lower() == "webbe":
        source = MTB
    elif args.source.lower() == "prideaux":
        source = Prideaux
    elif args.source.lower() == "brenton":
        source = LXX
    else:
        raise ValueError("Invalid source: we only recognise web, webbe, Brenton and Prideaux.")

    dict = json.loads(source.read_text(encoding="utf-8"))

    
    chap = re.search(r"^.*?(?=:)", next(reversed(dict))).group()
    print(f"Chapters:\t{chap}")
    print(f"Total Verses:\t{len(dict)}")
    words = count_non_fn_words(dict)
    print(f"Words   \t{words}")
    paras = count_matches(dict, STYLE_PARA)
    if(paras > 0):
        print(f"Paragraphs:\t{paras}")
    fns = count_matches(dict, FOOTNOTE_DELIM)//2
    if(fns > 0):
        fnw = count_fn_words(dict)
        print(f"Footnotes:\t{fns} ({fnw} words)")
    xrs = count_matches(dict, XREF_DELIM)//2
    if(xrs > 0):
        print(f"Cross refs:\t{xrs}")
    if(fns > 0):
        print(f"(Note: word count excludes footnotes.)")
    
if __name__ == "__main__":
    main()
