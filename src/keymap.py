"""Helakuru phonetic key map, grouped for the Help window. Every entry is verified against the
engine by tools/check_keymap.py, so the help can never drift from the real behaviour."""

SECTIONS = [
    ("Vowels", [
        ("අ", ["a"]), ("ආ", ["aa"]), ("ඇ", ["A"]), ("ඈ", ["Aa", "AA"]), ("ඉ", ["i"]), ("ඊ", ["ii"]),
        ("උ", ["u"]), ("ඌ", ["uu"]), ("ඍ", ["R"]), ("ඎ", ["Ru"]), ("එ", ["e"]), ("ඒ", ["ee"]),
        ("ඓ", ["ai"]), ("ඔ", ["o"]), ("ඕ", ["oo"]), ("ඖ", ["au", "ou"]),
    ]),
    ("Consonants", [
        ("ක", ["ka"]), ("ග", ["ga"]), ("ච", ["cha"]), ("ජ", ["ja"]), ("ට", ["ta"]), ("ඩ", ["da"]),
        ("ත", ["tha"]), ("ද", ["dha", "qa"]), ("න", ["na"]), ("ණ", ["Na"]), ("ප", ["pa"]), ("බ", ["ba"]),
        ("ම", ["ma"]), ("ය", ["ya"]), ("ර", ["ra"]), ("ල", ["la"]), ("ළ", ["La"]), ("ව", ["wa", "va"]),
        ("ස", ["sa"]), ("ශ", ["sha"]), ("ෂ", ["Sa", "Sha"]), ("හ", ["ha"]), ("ෆ", ["fa"]),
    ]),
    ("Mahaprana & special", [
        ("ඛ", ["kha"]), ("ඝ", ["gha"]), ("ඡ", ["chha"]), ("ඨ", ["Ta"]), ("ඪ", ["Da"]), ("ථ", ["thha"]),
        ("ධ", ["dhha"]), ("ඵ", ["pha"]), ("භ", ["bha"]),
        ("ඟ", ["zga"]), ("ඦ", ["zja"]), ("ඬ", ["zda"]), ("ඳ", ["zdha", "zqa"]), ("ඤ", ["zka"]),
        ("ඥ", ["zha"]), ("ඹ", ["Ba"]), ("ළු", ["Lu"]),
    ]),
    ("Vowel signs (on ක)", [
        ("ක්", ["k"]), ("ක", ["ka"]), ("කා", ["kaa"]), ("කැ", ["kA"]), ("කෑ", ["kAa", "kAA"]),
        ("කි", ["ki"]), ("කී", ["kii"]), ("කු", ["ku"]), ("කූ", ["kuu"]), ("කෘ", ["kru"]), ("කෲ", ["kruu"]),
        ("කෙ", ["ke"]), ("කේ", ["kee"]), ("කෛ", ["kai"]), ("කො", ["ko"]), ("කෝ", ["koo"]), ("කෞ", ["kau"]),
        ("කඃ", ["kaH"]), ("කං", ["kax", "kazn"]), ("ක්‍ය", ["kya"]), ("ක්‍ර", ["kra"]),
    ]),
]

EXAMPLES = ["amma", "ammaa", "sinhala", "lankaava", "pusthakaya", "vidyaalaya", "kaaryaalaya",
            "sathya", "kriya", "shreeshta", "bhaashaava", "ganga", "puzkaanandha"]
