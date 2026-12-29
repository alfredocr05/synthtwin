"""THE TEXT ZONE OF THE INSIDE RECORD (lane TYPES-24): a cell that carries a structure of its own is written in the real column's own templates.

WHY. The description publishes no value of free text, and none of a
label's rare tail, so its twin writes filler there (`!!!!! !!!!`) and
stand-ins (`group-7`); it writes record numbers off the real by an
opening figure no real one uses, whatever else the layout asks (an
IPv4 octet past 255, a UUID's version figure moved, a key's check
figure wrong). Code written on the real table then fails on the twin:
a script that splits `sys=141;dia=74;hr=81` on its marks, parses a
JSON cell or a waveform `[0.512, -0.034, ...]`, reads `BP 141/74 L
arm`, maps `5 mars 2023` to a date, checks a key's Luhn figure or
reads a URL's path finds nothing it can read. The inside record never
leaves the computer and the twin is the only thing Safe Harbor binds
(the owner, 2026-11-18), so the record may hold what such a cell is
made of, and the twin may wear it.

WHAT THE ZONE HOLDS, a column at a time (`entry_of`):

* THE WORDS EVERY TEMPLATE IS BUILT FROM: a run of letters is kept only
  where `floor` different people (rows, where no column names a person)
  write it; every other run of letters is a slot the twin fills with
  letters of its own, and every number is a slot. A person's name, held
  by one person's rows, is never kept.
* THE TEMPLATES: a cell with its kept words and marks as written and
  each slot in its place (`sys=<n>;dia=<n>;hr=<n>`), kept only where
  `floor` different people write it, with how many rows wear it; each
  slot's numbers (their census where they are few, else their quantile
  function on `GRID` points, never past the real ends), the ranks of
  each row's numbers together (so the numbers of one cell keep their
  relation: a pressure's two readings, a waveform's shape), and the
  lengths and letters of its made-up words. A DATE IN A TEMPLATE -- a
  day, a month's name in English, French, German, Spanish, Italian,
  Portuguese or Dutch, and a year -- is a slot of its own: the zone
  holds how many rows hold each year, month and weekday, and the twin
  draws a year, month and weekday by those counts and makes up the day
  of the month (the owner's rule of 2026-11-18), written with the
  column's own spelling of the month.
* THE FREE CELLS: a cell no kept template fits is drawn from a chain of
  kept words, marks and slots, two tokens of context, cut at the length
  the description's twin gave it.
* FOR A COLUMN OF RECORD NUMBERS (`MODE_IDENTIFIER`): the templates of
  its runs of figures, letters, hexadecimal or base-64 characters, each
  place's characters, a short run's census (a line number `01` to
  `12`), a template every real cell of which passes the Luhn check or
  reads as an IPv4 address, and THE MARK THAT KEEPS EVERY TWIN VALUE OFF
  THE REAL: the first run of figures whose first figure takes a value no
  real cell of the template opens it with (read over every row, not the
  sample), or, for an IPv4 address, a first number no real cell holds;
  a template with no such place is written only where its free places
  hold at least `ENTROPY_BITS` bits, and the twin checks still read
  every twin value against every real one. A key of figures alone
  whose every opening figure is a real key's is written at its own
  width as a number no real key is (`ABSENT_KEY_WIDTH`). A key of two
  runs or more (a ZIP+4 code, a list of record numbers, a device's
  identifier) holds no run of `OPENING_RUN` figures, nor of as many
  letters and figures holding a figure, that a real cell of the column
  holds (`run_readings`, the filter's `runs`): kept off the real as a
  whole, its five figures were still a real ZIP code, its lot a real
  device's.
* FOR A COLUMN OF A PERSON'S DETAILS (`MODE_DETAIL`, lane TEXTZONE):
  street addresses, telephone numbers, e-mail and web addresses, names
  and record numbers holding a key, written in their real layouts with
  only the column's layout words kept (`_detail_kept`) and every other
  word made up from `NEUTRAL_WORDS` that no real cell writes; each value
  exactly as long as the description's twin's and holding a piece no
  real cell holds (`_detail_plan`): such a made-up word, a long run
  opening off the real, or a short number no real cell of its template
  holds there -- a telephone number's area code and exchange always.

HOW THE TWIN USES IT (`write_column`): each different value of the
description's twin's column (outside the spellings it keeps: the
published levels and missing spellings) is written again as one new
value, so the column keeps how many different values it has, how many
rows hold each, which rows share one, how many of its cells are all
figures or of a code's alphabet, and each value's length (the
description's own facts of free text); a column whose cells the
description held as dates in disguise (`MODE_HELD`) has as many of its
blank cells filled as the real column held values there. Every number
is drawn inside the real column's ends, every made-up word differs
from every kept word, a run of five figures or more opens with a figure
no real run of its width opens with, and a template's tail value that a
label column writes stays under the floor (it never becomes a level the
description does not publish).

Nothing here prints, logs or raises a value of the zone. No randomness
is imported: the draws are SplitMix64 streams of the seed and the
column's name, so the same zone and seed write the same bytes.
"""

import dataclasses
import typing

from synthtwin import date_counts, parsing

ZONE = "text"
VERSION = 1
MODE_FREE = "free"
MODE_TAIL = "tail"
MODE_IDENTIFIER = "identifier"
MODE_HELD = "held"
MODE_CENSUS = "census"
MODE_DETAIL = "detail"
# A keyed value column whose key blocks the description holds as record numbers (lane CAT-C): an identifier entry a
# held level, its rows written in that level's real layout (`write_keyed`).
MODE_KEYED = "keyed"
# A column of numbers too large or too small for a double, written in one scientific form (lane CAT-D): the form and
# how the sizes spread, the twin's values drawn in it (`_magnitude_written`).
MODE_MAGNITUDE = "magnitude"
MODES = (MODE_FREE, MODE_TAIL, MODE_IDENTIFIER, MODE_HELD, MODE_CENSUS, MODE_DETAIL, MODE_KEYED, MODE_MAGNITUDE)
# A measurement column's spellings are dealt from the real census where it holds at most this many (`MODE_CENSUS`).
CENSUS_SPELLINGS = 1000
# The rows a column's templates are learned from: every row up to this many, else rows at an even stride.
SAMPLE_CAP = 20000
# The rows of a template whose numbers are kept; the ranks of a cell's numbers kept together, at most.
SLOT_SAMPLE = 4000
JOINT_CAP = 1000
# How far each rank of a cell's numbers is moved from the real row's it is drawn beside (`_ranks`).
BANDWIDTH = 0.04
# A slot's numbers kept as a census where they hold at most this many different spellings, else on a grid.
CENSUS_CAP = 200
GRID = 201
RANK = 1000
# The free cells a chain is learned from, and the tokens of one cell it reads.
FREE_CAP = 5000
TOKENS_CAP = 4000
# Draws of one value before the zone takes the nearest it found, then searches a template's census.
TRIES = 24
FREE_TRIES = 3
# Values longer than this are not held to keep the column's values apart (`_fresh`).
FRESH_CAP = 200
BALANCE_TRIES = 200000
SEARCH_CAP = 200000
# A template with no place to keep its values off the real is written only with at least this much room.
ENTROPY_BITS = 64
# The most words a column's templates keep as written (the record holds lists no longer than its grid).
KEPT_WORDS = 1000
# A template's share of a label's tail rows below which the tail keeps its stand-ins.
TAIL_SHARE = 0.5
# A tail of lists (`M54.5;I10;K21.9`): the marks between items, the spaced ones first; the share of the tail's cells
# that hold the mark and of its items the floor of people write, below which the tail is no list.
LIST_MARKS = ("; ", ";", " | ", "|", ", ", ",")
LIST_SHARE = 0.9
# The most runs of the items each value holds, in the real order, the record keeps (past them: a census by size).
LIST_RUNS = 2000
# A short run of figures a key repeats (a line number) is drawn from its census when it holds at most this many.
RUN_CENSUS_CAP = 32
RUN_CENSUS_WIDTH = 3
# A run of figures this long or longer opens with a figure no real run of its width opens with.
OPENING_RUN = 5
# A run of nine figures is read as a ZIP+4 code written without its hyphen, as the description's ZIP reach reads one
# (`taxonomy._safe_harbor_kind`: five figures, or nine): its first five figures are a ZIP code (`run_readings`).
ZIP_PLUS_FOUR_FIGURES = 9
ZIP_FIGURES = 5
# A column's nine-figure runs open with at most this many different ZIP codes (half the 100,000 five-figure ones, so
# a draw can keep off them); past it, or past `RUNS_MOST`, the column keeps the description's own cells
# (`RUNS_WITHHELD`, Codex's review of release 40i, item 1).
HEADS_MOST = 50000
# A filter of real runs the record could not hold (`_identifier_facts`): the column keeps the description's own cells.
RUNS_WITHHELD = "withheld"
# The most characters a value drawn again in its own form is widened by before the zone writes it empty
# (`_drawn_in_its_form`: never the value the filters may hold).
WIDEN_MOST = 8
_GOLDEN = 0x9E3779B97F4A7C15
_MASK = (1 << 64) - 1
_DIGITS = "0123456789"
_HEX_LOWER = "0123456789abcdef"
_HEX_UPPER = "0123456789ABCDEF"
_BASE64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
_LOWER = "abcdefghijklmnopqrstuvwxyz"
_UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# The marks a template's key is joined with; a cell holding one is read as no template.
_SEP = "\x00"
_LIT = "\x01"
_NUM = "\x02"
_WORD = "\x03"
_DATE = "\x04"
_RUN = "\x05"
_START = "\x06"
_END = "\x07"
_APART = "\x08"
_MARKS = (_SEP, _LIT, _NUM, _WORD, _DATE, _RUN, _START, _END, _APART)
# The words a date's day, month and year may stand apart by, and the marks.
_DATE_FILLERS = ("de", "del", "do", "da", "of", "le", "the")

# A PERSON'S DETAILS (`MODE_DETAIL`): a column the twin checks read as a person's details -- street addresses, e-mail
# addresses, telephone numbers, web addresses, record numbers holding a key -- is written in its real layouts with every
# word that could name somebody made up from `NEUTRAL_WORDS`. A word is kept as written only where it is the column's
# layout: a word of `DETAIL_VOCABULARY` (a street's suffix, a web scheme, a top-level domain, a unit), a label of a
# reserved domain (`RESERVED_DOMAINS`, `RESERVED_TOP`: no person's and no employer's), or a word at least
# `LAYOUT_SHARE` of the rows read write outside any host or mail domain (`chart` in every chart link) -- and in every
# case at least the floor of different people write it.
LAYOUT_SHARE = 0.5
# A report's headings (`_heading_at`) are its layout only where at least this many different ones meet `LAYOUT_SHARE`
# (release 39's outside review, item 2).
HEADINGS_LEAST = 2
DETAIL_VOCABULARY = frozenset((
    "http", "https", "ftp", "sftp", "mailto", "www",
    "com", "org", "net", "edu", "gov", "mil", "int", "info", "biz", "io", "co", "us", "uk", "ca", "au", "de", "fr", "nl",
    "es", "it", "ie", "nz", "in", "jp", "br", "mx", "ch", "se", "no", "dk", "fi", "be", "at", "pl", "pt",
    "st", "street", "ave", "avenue", "av", "rd", "road", "blvd", "boulevard", "dr", "drive", "ln", "lane", "ct",
    "court", "place", "ter", "terrace", "way", "cir", "circle", "pkwy", "parkway", "hwy", "highway", "sq",
    "square", "trl", "trail", "pike", "loop", "aly", "alley", "plz", "plaza", "cres", "crescent", "row", "walk",
    "n", "s", "e", "w", "ne", "nw", "sw", "north", "south", "east", "west", "northeast", "northwest",
    "southeast", "southwest", "apt", "apartment", "unit", "ste", "suite", "fl", "floor", "bldg", "building", "rm",
    "room", "po", "box", "p", "o", "pob",
))
RESERVED_DOMAINS = (("example", "com"), ("example", "org"), ("example", "net"))
# The marks a word of a link's path or query stands after (`_detail_entry`'s layout share).
_LINK_MARKS = ("/", "?", "&", "=", "#")
RESERVED_TOP = frozenset(("example", "test", "invalid", "localhost"))
# The made-up words a person's detail is written with: everyday things, no person's or place's name (none a common
# given name), no month, no word of `DETAIL_VOCABULARY`; a column keeps only those none of its real cells writes (`_neutral_left`).
NEUTRAL_WORDS = (
    "ant", "bay", "bee", "bog", "bud", "bun", "cob", "cod", "cog", "cot", "cub", "cup", "den", "dew", "dot", "eel",
    "elk", "emu", "fen", "fig", "fir", "fob", "fox", "gem", "gnu", "gum", "hay", "hen", "hob", "hub", "hut", "ink",
    "jar", "jet", "jib", "keg", "koi", "lea", "lid", "lob", "log", "mop", "mug", "nib", "nog", "nut", "oar", "oat",
    "orb", "owl", "pan", "paw", "pea", "peg", "pod", "pot", "rim", "rug", "rye", "sap", "sod", "tin", "tor", "tub",
    "urn", "vat", "vim", "wad", "wax", "web", "wok", "yak", "yam", "yew",
    "acre", "aloe", "apex", "arch", "axle", "bark", "barn", "bass", "bead", "bean", "beet", "bell", "bolt", "bran",
    "brew", "brim", "bulb", "buoy", "calf", "cart", "cask", "cave", "chip", "clam", "coal", "coin", "colt", "cone",
    "cork", "crab", "crag", "crow", "cube", "cusp", "dais", "dart", "disc", "dock", "dome", "drum", "duck", "dune",
    "dusk", "fawn", "felt", "fern", "flag", "flax", "foal", "foam", "fork", "gale", "glen", "goat", "gong", "gulf",
    "gull", "hail", "hare", "harp", "hawk", "haze", "heap", "helm", "hemp", "hilt", "hive", "hoop", "horn", "husk",
    "isle", "jute", "kale", "kelp", "kiln", "kiwi", "knot", "lamp", "leaf", "lens", "lime", "loam", "loft", "lute",
    "lynx", "malt", "mane", "mast", "mesa", "mica", "mink", "mint", "mist", "moat", "mole", "moss", "moth", "mule",
    "nest", "newt", "oboe", "orca", "oven", "palm", "peak", "pear", "plow", "plum", "pond", "puma", "quay", "rake",
    "reed", "reef", "reel", "rind", "robe", "rope", "ruff", "rush", "sail", "salt", "sand", "seal", "seed", "shed",
    "silk", "sill", "silt", "sink", "slab", "sled", "sloe", "slug", "snow", "sock", "soil", "soup", "spur", "stag",
    "stem", "swan", "tack", "tank", "tarn", "teal", "tent", "thaw", "tide", "toad", "tray", "tuba", "tuft", "tusk",
    "twig", "vane", "vase", "vine", "vole", "wasp", "weed", "wick", "wing", "wisp", "wool", "yarn", "yolk", "zinc",
    "acorn", "agate", "alder", "anvil", "apple", "aster", "atoll", "attic", "badge", "bagel", "banjo", "basin",
    "beach", "berry", "birch", "bison", "blaze", "bloom", "brick", "brook", "brush", "bugle", "cabin", "cairn",
    "camel", "canal", "cedar", "cello", "chalk", "chord", "churn", "cider", "cliff", "cloud", "clove", "cocoa",
    "comet", "crane", "cream", "creek", "crest", "crumb", "delta", "dingo", "drift", "eagle", "easel", "ember",
    "fable", "fence", "ferry", "finch", "fjord", "flame", "flint", "flute", "frost", "fruit", "gable", "gecko",
    "glade", "globe", "goose", "gourd", "grain", "grape", "grass", "grove", "heath", "hedge", "heron", "hinge",
    "igloo", "inlet", "jetty", "kayak", "kazoo", "koala", "krill", "larch", "latch", "ledge", "lemon", "lemur",
    "lilac", "linen", "llama", "lodge", "lotus", "mango", "maple", "marsh", "melon", "mocha", "moose", "nacre",
    "oasis", "ocean", "okapi", "onion", "orbit", "otter", "panel", "pansy", "peach", "pecan", "petal", "piano",
    "plaid", "plank", "plume", "porch", "prism", "quail", "quill", "quilt", "raven", "rhino", "ridge", "sable",
    "scarf", "scone", "sedge", "shale", "shell", "shore", "shrub", "skiff", "skunk", "slate", "sloop", "slope",
    "sloth", "snail", "spade", "spire", "spoon", "spray", "squid", "stalk", "steam", "stone", "stork", "storm",
    "straw", "sugar", "swale", "tango", "tapir", "thyme", "tiger", "topaz", "torch", "tower", "trout", "tulip",
    "tweed", "umber", "vapor", "vault", "viper", "wagon", "waltz", "whale", "wharf", "wheat", "wheel", "yeast",
    "acacia", "almond", "anchor", "antler", "badger", "bamboo", "barley", "basalt", "beacon", "beaver", "bobcat",
    "bonnet", "bonsai", "breeze", "bridge", "bronze", "burrow", "button", "cactus", "candle", "canopy", "canyon",
    "carbon", "cashew", "castle", "cicada", "citrus", "clover", "cobalt", "coffee", "condor", "copper", "cotton",
    "cougar", "coyote", "cradle", "crayon", "desert", "dinghy", "falcon", "fennel", "fiddle", "flower", "forest",
    "fossil", "garden", "garnet", "gopher", "gravel", "guitar", "harbor", "hearth", "hollow", "iguana", "indigo",
    "island", "jaguar", "jungle", "kettle", "lagoon", "lichen", "lizard", "locket", "lupine", "magnet", "mallow",
    "marble", "marlin", "meadow", "meteor", "mitten", "mussel", "nectar", "nutmeg", "orchid", "oriole", "osprey",
    "oyster", "paddle", "papaya", "parrot", "pebble", "pepper", "pigeon", "pillar", "pollen", "poplar", "puffin",
    "quartz", "quince", "rabbit", "radish", "raisin", "ribbon", "ripple", "saddle", "salmon", "sandal", "sesame",
    "shrimp", "sorbet", "sorrel", "sponge", "spruce", "squash", "stream", "summit", "sunset", "teapot", "thatch",
    "timber", "tinder", "tomato", "toucan", "tunnel", "turnip", "turtle", "velvet", "walnut", "walrus", "window",
    "wombat", "yarrow", "yogurt", "zephyr",
    "avocado", "balloon", "biscuit", "blossom", "bramble", "buffalo", "cabbage", "cabinet", "caramel", "caravan",
    "cassava", "catfish", "chamber", "chimney", "coconut", "compass", "cornice", "cottage", "cricket", "crystal",
    "cypress", "diamond", "dolphin", "emerald", "feather", "firefly", "gazelle", "giraffe", "glacier", "gondola",
    "granite", "hammock", "harvest", "hickory", "juniper", "kestrel", "lantern", "leather", "lettuce", "lobster",
    "mammoth", "meerkat", "mustard", "oatmeal", "octopus", "orchard", "oregano", "origami", "ostrich", "pancake",
    "panther", "paprika", "parsley", "peacock", "pelican", "penguin", "plateau", "pottery", "prairie", "pudding",
    "pumpkin", "raccoon", "rainbow", "saffron", "sapling", "satchel", "seagull", "seaweed", "sherbet", "snapper",
    "sparrow", "spatula", "spinach", "sunbeam", "sundial", "tadpole", "termite", "thistle", "thunder", "tractor",
    "trellis", "trinket", "truffle", "trumpet", "vanilla", "verbena", "vintage", "warbler", "weather", "wetland",
    "whisker",
    "aardvark", "antelope", "blizzard", "bluebell", "bluebird", "broccoli", "bullfrog", "capybara", "cardigan",
    "cardinal", "carousel", "chestnut", "cinnamon", "clematis", "cucumber", "daffodil", "dumpling", "eggplant",
    "elephant", "feldspar", "fireside", "fishbowl", "flamingo", "foxglove", "gemstone", "goldfish", "hazelnut",
    "hedgehog", "hillside", "honeybee", "kangaroo", "keyboard", "lakeside", "lavender", "lemonade", "mackerel",
    "mandolin", "marigold", "mongoose", "moonbeam", "mosquito", "mountain", "mulberry", "nightjar", "notebook",
    "nuthatch", "obsidian", "oleander", "overcast", "parakeet", "pheasant", "pinafore", "pinecone", "porpoise",
    "primrose", "reindeer", "riverbed", "sandbank", "sapphire", "scorpion", "seahorse", "seashell", "snowfall",
    "sombrero", "squirrel", "starfish", "starling", "stingray", "sunlight", "sunshine", "tamarind", "teaspoon",
    "toboggan", "tortoise", "umbrella", "windmill", "woodland", "woodpile", "zucchini",
    "alligator", "arrowroot", "artichoke", "asparagus", "avalanche", "blackbird", "blueberry", "bumblebee",
    "buttercup", "butterfly", "chameleon", "chickadee", "cormorant", "crocodile", "dandelion", "dragonfly",
    "driftwood", "evergreen", "fireplace", "flagstone", "goldfinch", "grapevine", "heartwood", "honeycomb",
    "jellyfish", "limestone", "marmalade", "moonstone", "nectarine", "nightfall", "pineapple", "pinstripe",
    "pistachio", "porcupine", "rainstorm", "raspberry", "sandpiper", "sandstone", "saxophone", "snowflake",
    "starlight", "sunflower", "sweetcorn", "tangerine", "toadstool", "turquoise", "waterfall", "waterlily",
    "whirlwind",
    "blackberry", "bluebonnet", "bluebottle", "butterfish", "cloudberry", "cornflower", "cottonwood", "gooseberry",
    "kingfisher", "lemongrass", "lighthouse", "meadowlark", "peppercorn", "peppermint", "riverstone", "salamander",
    "silverfish", "starflower", "strawberry", "tumbleweed", "watercress", "wildflower", "woodpecker",
    "bottlebrush", "candlelight", "cherrystone", "copperplate", "grasshopper", "honeysuckle", "hummingbird",
    "marshmallow", "nightingale", "pomegranate", "rattlesnake", "silverberry", "thunderbolt", "thunderhead",
    "butterscotch", "pumpernickel", "thunderstorm",
)
# A template's cells are drawn to an exact length over at most this many slots and this many characters of them.
DETAIL_SLOTS = 16
DETAIL_REACH = 400
# A short whole number that keeps a template's cells off the real (a house number beside kept words alone, a telephone
# number's area code and exchange) holds at most this many figures.
ABSENT_WIDTH = 4
# The longest made-up word a slot is written at, and how far from its own length a value is written where no template
# can be that long.
DETAIL_WORD_LONGEST = 24
DETAIL_NEAREST = 64
# A key of figures alone no opening figure keeps off the real is written at its own width, as a number no real key is,
# where it holds at most this many figures (the real keys' numbers kept as a bitmap of ten to this power).
ABSENT_KEY_WIDTH = 5
# RECORD NUMBERS IN THEIR REAL LAYOUT (lane CAT-C): the record keeps, a column of record numbers at a time, a filter of
# its real keys (`_key_filter`: about `KEY_FILTER_BITS` bits a key, never fewer than `KEY_FILTER_LEAST` nor more than
# `KEY_FILTER_MOST` in all, at most `KEY_FILTER_HASHES` places a key), and each template's characters place by place
# over every row (`spread`). The twin draws a key in its template `LAYOUT_TRIES` times before it takes the mark's way;
# a template's places are widened, the last first, until its room holds `LAYOUT_ROOM` times the keys it writes beside
# the real ones.
KEY_FILTER_BITS = 16
KEY_FILTER_LEAST = 1 << 12
KEY_FILTER_MOST = 1 << 25
KEY_FILTER_HASHES = 11
# A column's filter of its real runs (lane HIPAAFIX-2) is sized for the different runs it holds, and holds at most this
# many at the filter's own rate of false alarms (`KEY_FILTER_BITS` bits a run under the cap): a filter sized for the
# rows filled with a list's every member set all its bits, and every key of every column read as real (Codex's review
# of release 40i, item 1).
RUNS_MOST = KEY_FILTER_MOST // KEY_FILTER_BITS
LAYOUT_TRIES = 48
LAYOUT_ROOM = 2
# THE PLACEHOLDER MEMBERS OF A COLUMN OF RECORD NUMBERS (lane CAT-D, `_members_of`): a member is written as a minus sign
# and one to `MEMBER_FIGURES` figures (`-1`, `-2`, `-99`), and a column writing more than `MEMBERS_MOST` different such
# values keeps none (its keys are then negative numbers, not placeholders).
MEMBER_FIGURES = 3
MEMBERS_MOST = 5
_BYTE_HEX = tuple(_HEX_LOWER[value // 16] + _HEX_LOWER[value % 16] for value in range(256))


class TextError(ValueError):
    """A text zone the writer cannot read (another version, a damaged entry): the twin keeps the description's cells."""


# -- the draws: SplitMix64, no random source imported -------------------------------------------------


def _mixed(value: int) -> int:
    z = (value + _GOLDEN) & _MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    return z ^ (z >> 31)


def _stream(seed: int, name: object, purpose: str) -> "list[int]":
    """A stream's state: the seed, the column's name and the draw's purpose, mixed character by character."""
    state = _mixed(seed & _MASK)
    for character in _text(name):
        state = _mixed(state ^ ord(character))
    state = _mixed(state ^ 0x5F)
    for character in purpose:
        state = _mixed(state ^ ord(character))
    return [state]


def _uniform(state: "list[int]") -> float:
    """The stream's next number in (0, 1)."""
    state[0] = (state[0] + _GOLDEN) & _MASK
    return ((_mixed(state[0]) >> 11) + 0.5) / 9007199254740992.0


def _below(state: "list[int]", count: int) -> int:
    """A whole number from 0 to `count` - 1, evenly."""
    if count <= 1:
        return 0
    return min(count - 1, int(_uniform(state) * count))


def _weighted(state: "list[int]", weights: "list[int]") -> int:
    """A place in `weights`, each as likely as its weight (all of them evenly where they sum to nought)."""
    total = 0
    for weight in weights:
        total = total + max(0, weight)
    if total <= 0:
        return _below(state, len(weights))
    point = _uniform(state) * total
    running = 0.0
    for place in range(len(weights)):
        running = running + max(0, weights[place])
        if point < running:
            return place
    return len(weights) - 1


def _digest(text: str) -> int:
    """A 64-bit digest of a text (SplitMix64 over its characters), for the zone's sets of values written."""
    state = _GOLDEN
    for character in text:
        state = _mixed(state ^ ord(character))
    return state


# -- reading a cell ------------------------------------------------------------------------------------


def _text(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell


def _is_digit(character: str) -> bool:
    return "0" <= character <= "9"


def _is_ascii_letter(character: str) -> bool:
    return "a" <= character <= "z" or "A" <= character <= "Z"


_SPACES = frozenset(" \t\n\r\x0b\x0c\xa0            "
                    "    　")
# Characters past ASCII read as marks, not letters, in a run of letters.
_MARKS_ABOVE_ASCII = frozenset("\xa1\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xab\xac\xad\xae\xaf\xb0\xb1\xb2\xb3\xb4\xb5\xb6"
                               "\xb7\xb8\xb9\xbb\xbc\xbd\xbe\xbf\xd7\xf7‐‑‒–—―‘"
                               "’‚“”„†‡•…‰′″‹›"
                               "€™←↑→↓−≤≥﻿")


def _is_space(character: str) -> bool:
    return character in _SPACES


def _is_letter(character: str) -> bool:
    """A letter of a word: an ASCII letter, or any character past ASCII that is no space and no common mark."""
    if _is_ascii_letter(character):
        return True
    return ord(character) > 127 and character not in _SPACES and character not in _MARKS_ABOVE_ASCII


def _lowered(word: str) -> str:
    """A word in small letters (`parsing.folded`, the package's one folding rule)."""
    return parsing.folded(word)


def _sign_may_open(tokens: "list[tuple[str, str]]") -> bool:
    """Whether a minus or plus before a figure here is a number's sign: at the start, after a space or an opening mark."""
    if not tokens:
        return True
    kind, written = tokens[len(tokens) - 1]
    return kind == "s" or (kind == "o" and written in "([{=:,;<>~")


def word_tokens(text: str) -> "list[tuple[str, str]]":
    """A cell as words, numbers, runs of space and single marks: ('w', word), ('n', number), ('s', space), ('o', mark).

    A number is a run of figures with its sign where one may open
    (`_sign_may_open`) and its figures after one point, unless the point
    is one of a dotted chain (`192.0.2.12`, `1.2.3`), whose runs stay
    apart. Raises TypeError for anything but text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    tokens: "list[tuple[str, str]]" = []
    count = len(text)
    at = 0
    while at < count:
        character = text[at]
        signed = (character == "-" or character == "+") and at + 1 < count and _is_digit(text[at + 1]) and \
            _sign_may_open(tokens)
        if _is_digit(character) or signed:
            end = at + 1
            while end < count and _is_digit(text[end]):
                end = end + 1
            dotted_before = at >= 2 and text[at - 1] == "." and _is_digit(text[at - 2])
            if end + 1 < count and text[end] == "." and _is_digit(text[end + 1]) and not dotted_before:
                after = end + 1
                while after < count and _is_digit(text[after]):
                    after = after + 1
                if not (after + 1 < count and text[after] == "." and _is_digit(text[after + 1])):
                    end = after
            tokens += [("n", text[at:end])]
            at = end
            continue
        if _is_letter(character):
            end = at + 1
            while end < count and _is_letter(text[end]):
                end = end + 1
            tokens += [("w", text[at:end])]
            at = end
            continue
        if _is_space(character):
            end = at + 1
            while end < count and _is_space(text[end]):
                end = end + 1
            tokens += [("s", text[at:end])]
            at = end
            continue
        tokens += [("o", character)]
        at = at + 1
    return tokens


def _run_style(cells: "list[str]") -> str:
    """How a column of keys is cut into runs: 'b64' (one base-64 run a cell), 'hex' (runs of hexadecimal) or 'plain'."""
    seen = 0
    base64 = 0
    hexadecimal = 0
    mixed_hex = 0
    for cell in cells:
        if not cell:
            continue
        seen = seen + 1
        body = cell
        while body[len(body) - 1:] == "=":
            body = body[: len(body) - 1]
        classes = 0
        lower = upper = digit = False
        only64 = len(body) >= 16 and len(cell) % 4 == 0
        only_hex = True
        alnum_run_mixed = False
        run_letter = run_digit = False
        for character in body:
            if "a" <= character <= "z":
                lower = True
            elif "A" <= character <= "Z":
                upper = True
            elif _is_digit(character):
                digit = True
            elif character != "+" and character != "/":
                only64 = False
            if not (_is_digit(character) or "a" <= character <= "f" or "A" <= character <= "F"):
                if _is_ascii_letter(character):
                    only_hex = False
                run_letter = run_digit = False
            elif _is_digit(character):
                run_digit = True
            else:
                run_letter = True
            if run_letter and run_digit:
                alnum_run_mixed = True
        classes = (1 if lower else 0) + (1 if upper else 0) + (1 if digit else 0)
        if only64 and classes >= 3:
            base64 = base64 + 1
        if only_hex:
            hexadecimal = hexadecimal + 1
            if alnum_run_mixed:
                mixed_hex = mixed_hex + 1
    if seen and base64 * 10 >= seen * 9:
        return "b64"
    if seen and hexadecimal == seen and mixed_hex * 2 >= seen:
        return "hex"
    return "plain"


def _key_shaped(cells: "list[str]") -> bool:
    """Whether nine cells in ten are keys: letters and figures, a run of four figures or more, joined by `-`, `_` or `/` alone."""
    seen = 0
    keys = 0
    for cell in cells:
        if not cell:
            continue
        seen = seen + 1
        figures = False
        shaped = True
        for kind, written in run_tokens(cell, "plain"):
            if kind == "d" and len(written) >= 4:
                figures = True
            elif kind == "o" and written not in ("-", "_", "/"):
                shaped = False
            elif kind == "s":
                shaped = False
        if shaped and figures:
            keys = keys + 1
    return seen > 0 and keys * 10 >= seen * 9


def run_tokens(text: str, style: str) -> "list[tuple[str, str]]":
    """A key cut into runs: ('d', figures), ('l', letters), ('h', hexadecimal), ('b', base 64), ('s', space), ('o', mark).

    Raises TypeError for anything but text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    tokens: "list[tuple[str, str]]" = []
    count = len(text)
    if style == "b64":
        body = text
        while body[len(body) - 1:] == "=":
            body = body[: len(body) - 1]
        if body:
            tokens += [("b", body)]
        for _place in range(count - len(body)):
            tokens += [("o", "=")]
        return tokens
    at = 0
    while at < count:
        character = text[at]
        if style == "hex" and (_is_digit(character) or "a" <= character <= "f" or "A" <= character <= "F"):
            end = at + 1
            while end < count and (_is_digit(text[end]) or "a" <= text[end] <= "f" or "A" <= text[end] <= "F"):
                end = end + 1
            tokens += [("h", text[at:end])]
            at = end
            continue
        if _is_digit(character):
            end = at + 1
            while end < count and _is_digit(text[end]):
                end = end + 1
            tokens += [("d", text[at:end])]
            at = end
            continue
        if _is_letter(character):
            end = at + 1
            while end < count and _is_letter(text[end]) and not _is_digit(text[end]):
                end = end + 1
            tokens += [("l", text[at:end])]
            at = end
            continue
        if _is_space(character):
            end = at + 1
            while end < count and _is_space(text[end]):
                end = end + 1
            tokens += [("s", text[at:end])]
            at = end
            continue
        tokens += [("o", character)]
        at = at + 1
    return tokens


def _joined(pieces: "list[str]", mark: str) -> str:
    """Pieces of text joined by a mark, written out (the offline audit reads a join of computed text as untraced)."""
    text = ""
    for place in range(len(pieces)):
        text = text + (mark if place else "") + f"{pieces[place]}"
    return text


def _padded(figures: str, width: int) -> str:
    """Figures with noughts in front up to a width."""
    while len(figures) < width:
        figures = "0" + figures
    return figures


def _holds_a_mark(text: str) -> bool:
    for character in text:
        if character in _MARKS:
            return True
    return False


# -- numbers ---------------------------------------------------------------------------------------------


def _number_parts(written: str) -> "tuple[str, str, str]":
    """A number token's sign, whole figures and figures after the point."""
    if not isinstance(written, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    sign = ""
    body = written
    if body[:1] == "-" or body[:1] == "+":
        sign = body[:1]
        body = body[1:]
    point = body.find(".")
    if point < 0:
        return sign, body, ""
    return sign, body[:point], body[point + 1:]


def _number_key(written: str) -> str:
    """A number slot's key: its figures after the point, and its whole width where it opens with a nought."""
    _sign, whole, after = _number_parts(written)
    padded = len(whole) if len(whole) > 1 and whole[:1] == "0" else 0
    return f"{len(after)}.{padded}"


def _number_value(written: str) -> float:
    sign, whole, after = _number_parts(written)
    value = float(int(whole or "0"))
    if after:
        value = value + int(after) / (10 ** len(after))
    return -value if sign == "-" else value


def _written_number(value: float, key: str, signed_plus: bool) -> str:
    """A number written with the slot's figures after the point and its padded width."""
    if not isinstance(key, str):
        raise TypeError("internal check: a slot's key is text")
    point = key.find(".")
    after = int(key[:point])
    padded = int(key[point + 1:])
    negative = value < 0
    magnitude = -value if negative else value
    scale = 10 ** after
    units = int(magnitude * scale + 0.5)
    whole = f"{units // scale}"
    while len(whole) < padded:
        whole = "0" + whole
    text = whole + ("." + _padded(f"{units % scale}", after) if after else "")
    if negative and units > 0:
        return "-" + text
    if negative and units == 0:
        return "-" + text
    return ("+" + text) if signed_plus and units > 0 else text


# -- the dates a template holds ---------------------------------------------------------------------------


def _month_of(word: str) -> int:
    """A month's number from its name, or from one or two figures 1 to 12; 0 for anything else."""
    if word and len(word) <= 2 and parsing.is_digit_text(word):
        value = int(word)
        return value if 1 <= value <= 12 else 0
    return date_counts.month_word(word)


def _named_month(word: str) -> int:
    """A month's number from its name alone (`date_counts.month_word`: English, short or full, and six languages more)."""
    return date_counts.month_word(word)


def _figures_dated(tokens: "list[tuple[str, str]]") -> "list[tuple[str, str]]":
    """A cell's tokens with its first date in figures as three slots (`2023-01-05`, `01/05/2023`, `5.3.2023`); else as they are.

    Three runs of figures behind one mark, the same both times (`-`, `/`
    or `.`): year, month and day, or a day and a month either way round
    (month first where both could be) and a year of four figures, naming
    a day of the calendar.
    """
    for place in range(len(tokens) - 4):
        kinds = [tokens[place + at][0] for at in range(5)]
        if kinds != ["n", "o", "n", "o", "n"]:
            continue
        mark = tokens[place + 1][1]
        if mark != tokens[place + 3][1] or mark not in ("-", "/", "."):
            continue
        first, second, third = tokens[place][1], tokens[place + 2][1], tokens[place + 4][1]
        if not (parsing.is_digit_text(first) and parsing.is_digit_text(second) and parsing.is_digit_text(third)):
            continue
        roles: "tuple[str, str, str]" = ("", "", "")
        if _a_year(first) and _month_of(second) and _a_day(third):
            roles = ("dy", "dm", "dd")
        elif _a_year(third) and len(first) <= 2 and len(second) <= 2:
            if _a_day(first) > 12 and _month_of(second):
                roles = ("dd", "dm", "dy")
            elif _month_of(first) and _a_day(second):
                roles = ("dm", "dd", "dy")
        if not roles[0]:
            continue
        values = {roles[0]: first, roles[1]: second, roles[2]: third}
        if not parsing.valid_date(_a_year(values["dy"]), _month_of(values["dm"]), _a_day(values["dd"])):
            continue
        changed = [token for token in tokens]
        changed[place] = (roles[0], first)
        changed[place + 2] = (roles[1], second)
        changed[place + 4] = (roles[2], third)
        return changed
    return tokens


def _days_in(year: int, month: int) -> int:
    if month == 2:
        leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
        return 29 if leap else 28
    return 30 if month in (4, 6, 9, 11) else 31


def _weekday(year: int, month: int, day: int) -> int:
    """Monday 0 to Sunday 6 (Zeller's congruence)."""
    if month < 3:
        month = month + 12
        year = year - 1
    zeller = (day + (13 * (month + 1)) // 5 + year + year // 4 - year // 100 + year // 400) % 7
    return (zeller + 5) % 7


def _a_day(written: str) -> int:
    if not written or len(written) > 2 or not parsing.is_digit_text(written):
        return 0
    value = int(written)
    return value if 1 <= value <= 31 else 0


def _a_year(written: str) -> int:
    if len(written) != 4 or not parsing.is_digit_text(written):
        return 0
    value = int(written)
    return value if 1900 <= value <= 2099 else 0


def _between_parts(tokens: "list[tuple[str, str]]", start: int, end: int) -> bool:
    """Whether the tokens strictly between two places are only spaces, marks and a date's filler words, at most four."""
    if end - start - 1 > 4:
        return False
    for place in range(start + 1, end):
        kind, written = tokens[place]
        if kind == "n":
            return False
        if kind == "w" and _lowered(written) not in _DATE_FILLERS:
            return False
    return True


def dated(tokens: "list[tuple[str, str]]") -> "list[tuple[str, str]]":
    """A cell's tokens with EVERY date as three slots: ('dd', day), ('dm', month), ('dy', year); else as they are.

    `_first_dated` again until no date is left (batch 4zz's fix round, the
    outside review's item 5: only a note's first date was made up, and a
    second, `discharge 2023-01-20`, kept its real figures as numbers).
    """
    for _round in range(len(tokens) + 1):
        changed = _first_dated(tokens)
        if changed == tokens:
            return tokens
        tokens = changed
    return tokens


def _first_dated(tokens: "list[tuple[str, str]]") -> "list[tuple[str, str]]":
    """A cell's tokens with its first date not yet read as three slots: ('dd', day), ('dm', month), ('dy', year).

    A month's name (`date_counts.month_word`) with a day of one or two figures and a
    year of four (1900 to 2099) beside it, apart only by spaces, marks
    and a date's filler words (`5 mars 2023`, `5. März 2023`, `5 de marzo
    de 2023`, `March 5, 2023`), naming a day of the calendar.
    """
    for place in range(len(tokens)):
        kind, written = tokens[place]
        if kind != "w" or not _named_month(written):
            continue
        month = _named_month(written)
        numbers = [at for at in range(max(0, place - 5), min(len(tokens), place + 6)) if tokens[at][0] == "n"]
        before = [at for at in numbers if at < place]
        after = [at for at in numbers if at > place]
        pairs: "list[tuple[int, int]]" = []
        if before and after:
            pairs += [(before[len(before) - 1], after[0])]
        if len(after) >= 2:
            pairs += [(after[0], after[1])]
        for day_at, year_at in pairs:
            day = _a_day(tokens[day_at][1])
            year = _a_year(tokens[year_at][1])
            if not day or not year or not parsing.valid_date(year, month, day):
                continue
            low = min(day_at, place)
            high = max(day_at, place)
            if not _between_parts(tokens, low, high) or not _between_parts(tokens, min(place, year_at),
                                                                              max(place, year_at)):
                continue
            changed = [token for token in tokens]
            changed[day_at] = ("dd", tokens[day_at][1])
            changed[place] = ("dm", written)
            changed[year_at] = ("dy", tokens[year_at][1])
            return changed
    return _figures_dated(tokens)


# -- learning a column -----------------------------------------------------------------------------------


# The forms of a cell the twin checks read as a telephone number or a person's name (`taxonomy.identifier_words_form`):
# a cell of words holding one is learned as no template and no chain (batch 4zz's fix round, the outside review's items
# 3 and 4: a note's telephone number was drawn back from its figures' census, and a titled name kept as a word).
_NAMES_OR_CALLS = ("a telephone number", "a title before a name", "a family name and an initial",
                   "a family name and a given name", "a name after a word naming a relative")


def _names_or_calls(cell: str) -> bool:
    """Whether a cell of words writes a telephone number or a person's name as the twin checks read them (C4)."""
    from synthtwin import taxonomy

    return taxonomy.identifier_words_form(cell, False) in _NAMES_OR_CALLS


def _rows_read(count: int) -> "list[int]":
    """The rows a column's templates are learned from: every row, or `SAMPLE_CAP` at an even stride."""
    if count <= SAMPLE_CAP:
        return [row for row in range(count)]
    return [(place * count) // SAMPLE_CAP for place in range(SAMPLE_CAP)]


def _people_add(held: "dict[str, list[int]]", key: str, person: int, floor: int) -> None:
    """Count one more person beside a key, up to `floor` different ones (the rest need not be told apart)."""
    if key not in held:
        held[key] = [person]
        return
    known = held[key]
    if len(known) >= floor or person in known:
        return
    held[key] = known + [person]


def _word_key(tokens: "list[tuple[str, str]]", kept: "set[str]") -> "tuple[str, list[tuple[str, str]]]":
    """A cell's template key under the kept words, and its slots in order: ('n', number), ('w', word), ('dd'|'dm'|'dy', ...)."""
    parts: "list[str]" = []
    slots: "list[tuple[str, str]]" = []
    for kind, written in tokens:
        if kind == "n":
            parts += [_NUM + _number_key(written)]
            slots += [("n", written)]
        elif kind == "w" and written not in kept:
            parts += [_WORD]
            slots += [("w", written)]
        elif kind == "dd" or kind == "dm" or kind == "dy":
            parts += [_DATE + kind]
            slots += [(kind, written)]
        else:
            parts += [_LIT + written]
    return _joined(parts, _SEP), slots


def _run_key(tokens: "list[tuple[str, str]]", kept: "set[str]") -> "tuple[str, list[tuple[str, str]]]":
    """A key's template under the kept letter runs, and its runs in order as slots."""
    parts: "list[str]" = []
    slots: "list[tuple[str, str]]" = []
    for kind, written in tokens:
        if kind == "o" or kind == "s" or (kind == "l" and written in kept):
            parts += [_LIT + written]
        else:
            parts += [_RUN + kind + f"{len(written)}"]
            slots += [(kind, written)]
    return _joined(parts, _SEP), slots


def _grid(values: "list[float]") -> "list[float]":
    ordered = sorted(values)
    last = len(ordered) - 1
    return [ordered[(point * last) // (GRID - 1)] for point in range(GRID)]


def _number_slot(written: "list[str]") -> "dict[str, object]":
    """A number slot: its key, whether its gains carry a plus, and its census or its quantile grid."""
    counts: "dict[str, int]" = {}
    for each in written:
        counts[each] = (counts[each] if each in counts else 0) + 1
    plus = False
    for each in counts:
        if each[:1] == "+":
            plus = True
    slot: "dict[str, object]" = {"k": "n", "key": _number_key(written[0]), "plus": plus}
    if len(counts) <= CENSUS_CAP:
        ordered = sorted((_number_value(each), each) for each in counts)
        slot["census"] = [[each, counts[each]] for _value, each in ordered]
    else:
        slot["grid"] = _grid([_number_value(each) for each in written])
    return slot


def _word_slot(written: "list[str]") -> "dict[str, object]":
    """A made-up word's slot: the lengths its real words take, their case and the letters they are made of."""
    lengths: "dict[str, int]" = {}
    cases: "dict[str, int]" = {}
    letters: "set[str]" = set()
    for each in written:
        size = f"{len(each)}"
        lengths[size] = (lengths[size] if size in lengths else 0) + 1
        case = _case_of(each)
        cases[case] = (cases[case] if case in cases else 0) + 1
        for character in each:
            if not _is_ascii_letter(character):
                letters |= {character}
    return {"k": "w", "lengths": lengths, "cases": cases, "letters": _joined(sorted(letters), "")[:64]}


def _case_of(word: str) -> str:
    upper = lower = 0
    for character in word:
        if "A" <= character <= "Z":
            upper = upper + 1
        elif "a" <= character <= "z":
            lower = lower + 1
    if upper and not lower:
        return "upper"
    if word[:1] and "A" <= word[:1] <= "Z" and upper == 1:
        return "title"
    return "lower"


def _rank_of(slot: "dict[str, object]", written: str) -> int:
    """A number's rank in its slot, 0 to `RANK`."""
    value = _number_value(written)
    if "census" in slot:
        census = typing.cast("list[list[object]]", slot["census"])
        total = 0
        below = 0
        found = 0
        for each, count in census:
            weight = int(f"{count}")
            if _number_value(f"{each}") < value:
                below = below + weight
            elif f"{each}" == written:
                found = weight
            total = total + weight
        return (RANK * (2 * below + found)) // max(1, 2 * total)
    grid = typing.cast("list[float]", slot["grid"])
    low = 0
    high = len(grid)
    while low < high:
        middle = (low + high) // 2
        if grid[middle] < value:
            low = middle + 1
        else:
            high = middle
    return min(RANK, (RANK * low) // max(1, len(grid) - 1))


def _calendar(rows: "list[list[tuple[str, str]]]") -> "dict[str, object]":
    """A date slot's counts by year, month and weekday, the month's own spelling and whether days are padded.

    Every date of a row is counted (each its three slots), and NONE IN A
    YEAR AT OR BEFORE THE YEAR CUT (`taxonomy.year_cutoff` of the
    reference year, 1937 for 2027; batch 4zz's fix round, the outside
    review's item 6: a held birth date `15 mars 1910` was written again in
    1910, a year that shows an age over 89), so no date is drawn in one.
    """
    from synthtwin import taxonomy

    cut = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
    cells: "dict[str, int]" = {}
    spellings: "dict[str, dict[str, int]]" = {}
    padded = 0
    short = 0
    for slots in rows:
        day = month = year = 0
        word = ""
        for kind, written in slots:
            if kind == "dd":
                day = _a_day(written)
                if day < 10:
                    if len(written) == 2:
                        padded = padded + 1
                    else:
                        short = short + 1
            elif kind == "dm":
                month = _month_of(written)
                word = written
            elif kind == "dy":
                year = _a_year(written)
            if not (day and month and year):
                continue
            if year > cut:
                key = f"{year}.{month}.{_weekday(year, month, day)}"
                cells[key] = (cells[key] if key in cells else 0) + 1
                name = f"{month}"
                if name not in spellings:
                    spellings[name] = {}
                known = spellings[name]
                known[word] = (known[word] if word in known else 0) + 1
            day = month = year = 0
            word = ""
    months: "dict[str, str]" = {}
    for name in spellings:
        known = spellings[name]
        months[name] = sorted((-known[each], each) for each in known)[0][1]
    # ...and where no day below ten was seen, a day is padded as the months are: two figures where every month is
    # written in two (`2023-03-15` beside no early day; batch 4zz's fix round, the outside review's item 14: 416 of
    # 1,000 dates were written `2023-03-1`, which an ISO reader refuses).
    if padded == 0 and short == 0 and months:
        padded = 1 if all(len(months[name]) == 2 and parsing.is_digit_text(months[name]) for name in months) else 0
    return {"cells": cells, "months": months, "padded": padded > short}


def _template(rows: "list[list[tuple[str, str]]]", count: int) -> "dict[str, object]":
    """A template's slots learned from the slots of the rows that wear it."""
    width = len(rows[0])
    slots: "list[dict[str, object]]" = []
    for place in range(width):
        kind = rows[0][place][0]
        written = [row[place][1] for row in rows]
        if kind == "n":
            slots += [_number_slot(written)]
        elif kind == "w":
            slots += [_word_slot(written)]
        else:
            slots += [{"k": kind}]
    joint: "list[list[int]]" = []
    numbered = [place for place in range(width) if slots[place]["k"] == "n"]
    if numbered:
        stride = max(1, len(rows) // JOINT_CAP)
        for at in range(0, len(rows), stride):
            if len(joint) >= JOINT_CAP:
                break
            joint += [[_rank_of(slots[place], rows[at][place][1]) for place in numbered]]
    entry: "dict[str, object]" = {"rows": count, "slots": slots, "joint": joint}
    if any(kind in ("dd", "dm", "dy") for kind, _written in rows[0]):
        entry["calendar"] = _calendar(rows)
    return entry


# -- TWO WORDS SIDE BY SIDE (version 0.1.1, plan P4-D754, HIPAA) -------------------------------------------------------
#
# WHAT WAS WRONG. The floor was asked of each word and never of two together. `Maria` stands in the remarks of forty
# patients and `Nguyen` in those of fifty, so both are kept as written; `Maria Nguyen` stands in one patient's, and the
# chain, which draws each word after the one before it, wrote her whole name again. On an invented table whose remarks
# name a relative now and then, 423 of 7,492 made-up remarks held a given name and the family name one to ten patients
# write beside it, in version 0.1.0 as well.
#
# WHAT IS DONE. The people of every two kept words are counted over the whole column (`_pairs_counted`; capitals or none):
# side by side, one space or one mark between them, and near each other, at most `WORDS_NEAR` words on, in either order.
#  - Two words side by side that fewer than the floor's people write so are not learned as they stand: the second goes to
#    the words that stand apart (`WORDS_APART`), and one of those is drawn in its place, each as often as such pairs hold
#    it. A pair the floor's people write (`chest pain`) stays.
#  - A word is asked of the words written just before it (`_lately_with`: the one before, and past words of at most
#    `WORD_PASSED` letters the one before those), and does not stand after one that few people write near it
#    (`PAIRS_OF_FEW`): neither `Maria J Nguyen` nor `Nguyen, Maria` comes back by chance as `Maria Nguyen`. It waits and
#    takes a place where it may stand (`_word_to_stand`), so each word is written as often as it is drawn.
#  - A WORD REFUSED A PLACE IS NOT OFFERED AGAIN FOR `WAITING_REST` WORDS, or till the next remark. Those refused beside
#    `Maria` are the family names that go with her, and they were the first in turn at the next place: one word on,
#    `Maria quietly Nguyen` stood a sixth more often than chance puts any two names so.
#  - A made-up word of `SHORT_WORDS` letters is none the real column holds (`WORDS_MET`): one that chance made real would
#    stand beside its neighbour unasked.
# `words_near` is the one reading of both for the last check. The chain of a record written before this holds the pairs of
# one person: its column keeps the description's own cells (`_pairs_not_counted`). Every row is counted,
# however long the column (plan P4-D767): a name on the rows left out was nobody's, to the writer and to the check.
PAIRS_OF_FEW = "few"
WORDS_APART = "apart"
WORDS_MET = "met"
WORDS_NEAR = 3
WORD_PASSED = 3
SHORT_WORDS = (3, 5)
WAITING_ASKED = 48
WAITING_LONG = 200
WAITING_MOST = 1000
WAITING_REST = 8


def _lately_with(lately: "list[str]", word: str) -> "list[str]":
    """The words a word after ``word`` is asked of, the nearest first: ``word`` itself, and past a short one those it was
    asked of (``lately``), `WORDS_NEAR` in all, whatever marks stand between (`Maria ( J. ) Brisk`, plan P4-D770)."""
    return [word] + (lately[:WORDS_NEAR - 1] if len(word) <= WORD_PASSED else [])


def words_near(text: str, made: bool) -> "list[tuple[str, str]]":
    """Every two words of a text that stand near each other, capitals or none, the lesser first: in a real text every two
    at most `WORDS_NEAR` words apart, in one a twin ``made`` up each word with those it was asked of (`_lately_with`)."""
    words = [parsing.folded(written) for kind, written in word_tokens(text) if kind == "w"]
    found: "list[tuple[str, str]]" = []
    lately: "list[str]" = []
    for word in words:
        found += [(min(one, word), max(one, word)) for one in lately]
        lately = _lately_with(lately, word) if made else [word] + lately[:WORDS_NEAR - 1]
    return found


def _places_of_words(kept: "typing.Collection[str]") -> "dict[str, int]":
    """Each kept word's place among them, capitals or none."""
    return {word: place for place, word in enumerate(sorted({parsing.folded(word) for word in kept if word}))}


def _words_placed(tokens: "list[tuple[str, str]]", places: "dict[str, int]",
                  read: "dict[str, int]") -> "list[tuple[int, int]]":
    """Each word of a text: where it stands among its pieces, and its place among the kept words (-1 for another);
    ``read`` keeps the places of the spellings met, but not of a longer word that is none of them."""
    found: "list[tuple[int, int]]" = []
    for at, (kind, written) in enumerate(tokens):
        if kind != "w":
            continue
        if written not in read:
            folded = parsing.folded(written)
            place = places[folded] if folded in places else -1
            if place < 0 and len(written) > SHORT_WORDS[1]:
                found += [(at, -1)]
                continue
            read[written] = place
        found += [(at, read[written])]
    return found


def _side_by_side(tokens: "list[tuple[str, str]]", words: "list[tuple[int, int]]", size: int) -> "list[tuple[int, int]]":
    """Each kept word with one space or one mark between it and a kept word before it: where it stands, and the number of
    the two together. A letter beside an apostrophe (`Nguyen's`) is no word of its own."""
    found: "list[tuple[int, int]]" = []
    for (before, one), (at, other) in zip(words, words[1:]):
        if at - before != 2 or one < 0 or other < 0 or tokens[at - 1][0] not in ("s", "o"):
            continue
        if tokens[at - 1][1] in ("'", "\u2019") and (len(tokens[before][1]) == 1 or len(tokens[at][1]) == 1):
            continue
        found += [(at, one * size + other)]
    return found


def _pairs_counted(cells: "list[str]", persons: "list[int] | None", floor: int,
                   places: "dict[str, int]") -> "tuple[bytearray, bytearray, set[str]]":
    """How many people, up to ``floor``, write each two kept words side by side, and near each other in
    either order, and the column's other words of `SHORT_WORDS` letters: every row, a person's rows together. A byte a
    pair: of a floor past 255 a count of 255 says that the floor is reached, and any less that it is not (plan P4-D768)."""
    size, most = len(places), min(max(1, floor), 255)
    beside, near = bytearray(size * size), bytearray(size * size)
    past: "tuple[dict[int, int], dict[int, int]]" = ({}, {})
    rows = len(cells)
    # ...(a person numbered below nought is one, not the end of the list: plan P4-D769)
    least = min(persons) if persons else 0
    listed = sorted([(persons[row] - least if persons is not None and row < len(persons) else row) * rows + row
                     for row in range(rows) if cells[row]])
    read: "dict[str, int]" = {}
    owner = -1
    side: "set[int]" = set()
    around: "set[int]" = set()
    for each in listed + [-1]:
        if owner != each // rows or each < 0:
            for counts, pairs, more in ((beside, side, past[0]), (near, around, past[1])):
                for pair in pairs:
                    if counts[pair] < most:
                        counts[pair] = counts[pair] + 1
                    elif floor > most:
                        more[pair] = (more[pair] if pair in more else most) + 1
            owner, side, around = each // rows, set(), set()
        if each < 0:
            break
        tokens = word_tokens(cells[each % rows])
        words = _words_placed(tokens, places, read)
        side |= {pair for _at, pair in _side_by_side(tokens, words, size)}
        for at, (_place, one) in enumerate(words):
            if one >= 0:
                around |= {min(one, other) * size + max(one, other)
                           for _other, other in words[at + 1:at + 1 + WORDS_NEAR] if other >= 0}
    if floor > most:
        for counts, more in ((beside, past[0]), (near, past[1])):
            for pair in range(size * size):
                if counts[pair] == most and (pair not in more or more[pair] < floor):
                    counts[pair] = most - 1
    return beside, near, {parsing.folded(word) for word in read if read[word] < 0 and len(word) >= SHORT_WORDS[0]}


def _free_chain(free: "list[list[tuple[str, str]]]", kept: "set[str]", beside: "bytearray", floor: int,
                places: "dict[str, int]") -> "dict[str, object]":
    """The chain the free cells are drawn from: two tokens of context, kept words and marks as written, slots as kinds;
    a word that fewer than ``floor`` people write after the one before it (``beside``) as one that stands apart."""
    follow: "dict[str, dict[str, int]]" = {}
    numbers: "dict[str, list[str]]" = {}
    words: "list[str]" = []
    apart: "dict[str, int]" = {}
    read: "dict[str, int]" = {}
    for tokens in free[:FREE_CAP]:
        before = _START
        last = _START
        shown = tokens[:TOKENS_CAP]
        parted = {at for at, pair in _side_by_side(shown, _words_placed(shown, places, read), len(places))
                  if beside[pair] < min(floor, 255)}
        for at, (kind, written) in enumerate(shown):
            if kind == "n" or kind == "dd" or kind == "dy":
                symbol = _NUM + _number_key(written)
                if symbol not in numbers:
                    numbers[symbol] = []
                if len(numbers[symbol]) < SLOT_SAMPLE:
                    numbers[symbol] += [written]
            elif (kind == "w" or kind == "dm") and written not in kept:
                symbol = _WORD
                if len(words) < SLOT_SAMPLE:
                    words += [written]
            else:
                symbol = _LIT + written
            context = before + _SEP + last
            if context not in follow:
                follow[context] = {}
            known = follow[context]
            told = symbol
            if at in parted and symbol[:1] == _LIT:
                apart[written] = (apart[written] if written in apart else 0) + 1
                told = _APART
            known[told] = (known[told] if told in known else 0) + 1
            before = _APART if told == _APART else last
            last = symbol
        context = before + _SEP + last
        if context not in follow:
            follow[context] = {}
        known = follow[context]
        known[_END] = (known[_END] if _END in known else 0) + 1
    slots: "dict[str, object]" = {}
    for symbol in numbers:
        slots[symbol] = _number_slot(numbers[symbol])
    chain: "dict[str, object]" = {"follow": follow, "numbers": slots, WORDS_APART: apart}
    if words:
        chain["word"] = _word_slot(words)
    return chain


def entry_of(cells: "list[str]", mode: str, keep: "list[str]", persons: "list[int] | None", floor: int,
             held: "list[bool] | None" = None, layout: bool = True,
             held_words: bool = False, own_person: bool = False, rare: bool = False,
             zip_shaped: bool = False) -> "dict[str, object] | None":
    """One column's entry of the text zone, read from its real cells; None where no template is worth keeping.

    THE VALUES FEW PEOPLE HOLD ARE NEVER WRITTEN AS THEY STAND (lane FIXG1,
    plan P4-D602; round 3 of the public-data trials, class G4). An entry
    of a mode that builds values anew from templates, a chain or a list's
    items (`RARE_FILTERED_MODES`: a label's tail, free text, a held
    column's dates in disguise) also keeps a FILTER of the column's real
    values that fewer than ``floor`` different people hold and that hold
    a word or a number few people write or a detail (a date, a name, a
    telephone number, a long run of figures, an age of 90 or more), each
    as written and folded (`_rare_values_filter`), and the writer takes
    no value the filter may hold (`_fresh`): where no draw finds another,
    the row keeps the description's twin's own cell, a stand-in. A value
    made wholly of common parts stays writable, so a tail of durations,
    of lists of common codes or of paired readings keeps its form.
    Measured on
    invented long tables of 20,000 rows and 1,250 people through the
    command, the tail templates of a released label wrote real values one
    to ten people hold on 551 rows of a device column, 564 of a drug
    column, 89 of a code column and every one of the 336 rows of a number
    code's seven rare codes (each slot drawn from its real census); none
    since.

    ``mode`` is one of `MODES`; ``keep`` the spellings the description's
    twin writes and the zone leaves as they are (its published levels'
    spellings, its missing spellings; '' always); ``persons`` each row's
    person (or None: each row its own); ``floor`` the description's
    smallest group; ``held``, for `MODE_HELD`, which cells the
    description read as dates in disguise and held; ``layout`` False keeps
    a column of record numbers off its real layout (lane CAT-C: a Safe
    Harbor element the description holds as record numbers, a date, a
    place, a telephone number, whose layout carries more than a number:
    `cli._layout_allowed`); ``held_words``, for `MODE_DETAIL`, a column of
    words the description holds as record numbers, whose entry keeps the
    grid of its real cells' lengths (`held_words`). A column of record
    numbers also keeps its placeholder members (`_members_of`, lane
    CAT-D) that at least ``floor`` people hold, with their rows, as
    `entry["members"]`; ``own_person`` says the column itself names the
    person (each row is then its own: a member there names nobody).
    ``rare``, for a held key block's level of record numbers (lane CAT-D,
    `keyed_entry`), also keeps every template fewer than ``floor`` people
    wear that keeps no letter as written (`_no_letters_kept`: figures,
    letters drawn anew and marks alone, `<n>/<n>`), so no row of the
    level is left the description's filler. ``zip_shaped``: a column the
    description holds for its ZIP codes, whose nine-figure runs are read
    as ZIP+4 codes written without their hyphen (`run_readings`; Codex's
    review of release 40i, items 2 and 3).
    The real cells are read here, inside, and only the zone's model of
    them is returned. Raises TypeError for a cell that is not text;
    nothing else.
    """
    found = _entry_read(cells, mode, keep, persons, floor, held, layout, held_words, own_person, rare, zip_shaped)
    if found is not None and mode in RARE_FILTERED_MODES:
        found["rare"] = _rare_values_filter(cells, keep, persons, floor)
        numbered = _numbered_remarks(cells, keep, persons, floor)
        if numbered:
            found["numbered"] = numbered
    return found


# The modes whose values are built anew from templates, a chain of words or a list's items, which may meet a real value
# few people hold (lane FIXG1, plan P4-D602): their entries keep the filter of such values (`_rare_values_filter`).
RARE_FILTERED_MODES = (MODE_TAIL, MODE_FREE, MODE_HELD)


# A remark of this many numbers or more is asked whether it is one person's own (`_numbered_remarks`, plan P4-D773); the draws
# that keep the relation of the numbers (another real row's ranks), and those after them that take each number apart.
NUMBERED_LEAST = 3
NUMBERED_TOGETHER = 4
NUMBERED_APART = 8

# The different values whose parts the filter of rare values reads once and keeps (`_rare_values_filter`).
RARE_PARTS_MEMO = 100_000


def _value_parts(cell: str) -> "set[str]":
    """The parts of a value the floor is asked of: each word, folded, and each number as written (`word_tokens`); its
    spaces and marks are none."""
    found: "set[str]" = set()
    for kind, written in word_tokens(cell):
        if kind == "w":
            found |= {parsing.folded(written)}
        elif kind == "n":
            found |= {written}
    return found


def _a_detail(cell: str) -> bool:
    """Whether a value holds a detail that may name a person or a day: a form the identifier words reader finds inside
    its words (`taxonomy.identifier_words_form`: a month and a day, a telephone number, seven figures or more in a row,
    a network address, a coordinate pair, a title before a name, initials, a family name and an initial or a given
    name, a name after a relative's word, an age of 90 or more), a date written alone (`date_counts.a_date_alone`), a
    person's name or a given name (`taxonomy.a_persons_name`, `taxonomy.reads_as_a_given_name`), or a run of
    `OPENING_RUN` figures or more (a record number, a ZIP code, a lot). Read at describe time on the values few people
    hold. Raises TypeError for a cell that is not text; no I/O."""
    from synthtwin import taxonomy

    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    figures = 0
    for character in cell:
        figures = figures + 1 if _is_digit(character) else 0
        if figures >= OPENING_RUN:
            return True
    return bool(taxonomy.identifier_words_form(cell) or date_counts.a_date_alone(cell)
                or taxonomy.a_persons_name(cell) or taxonomy.reads_as_a_given_name(cell))


def _rare_values_filter(cells: "list[str]", keep: "list[str]", persons: "list[int] | None",
                        floor: int, numbers: bool = True) -> "dict[str, object]":
    """The filter of a column's real values fewer than ``floor`` different people hold (each row its own where
    ``persons`` is None) that hold something few people write: every row read, not the sample, so a value one person
    writes once is in it.

    A VALUE IS A LEVEL, its spellings merged (`parsing.folded`: case and the spaces around it), as the description
    counts one: a level the floor's people hold is set in none of its spellings, so a spelling of a common value
    written in another case never reads as rare (measured on a perioperative device table: eight common descriptions,
    2,544 twin cells, read as rare through a lower-case spelling three patients wrote).

    A LEVEL FEWER PEOPLE HOLD IS SET, folded and in each of its spellings, WHERE IT HOLDS SOMETHING FEW PEOPLE WRITE: a
    part -- a word or a number (`_value_parts`) -- fewer than ``floor`` people write anywhere in the column, or a detail
    (`_a_detail`: a month and a day, a date, a telephone number, a run of five figures or more, a network address, a
    coordinate pair, a person's name, initials or a title before a name, an age of 90 or more). A value built wholly of
    parts many people write
    -- a duration of common hours and minutes, a list of common codes, a pair of common readings -- is a combination
    of common values: where every value of a column's form is such a combination (a tail of durations at minute
    resolution, lists of fourteen codes), no value of the form is left to write but a real one, and the twin writes
    the combinations as it writes any combination of common values (the twin checks' rare-combination check, C5,
    judges them against a fresh half of the real table). The kept spellings (the published levels, the missing
    spellings) are none of them, nor, where ``numbers`` is False, a value that reads as a number (`_number_class`;
    the rare zone's entry of a column whose description counts numbers among its labels, `rare_values_entry`). A
    value longer than `FRESH_CAP` characters is not set: the writer draws no such value twice in practice and holds
    none (`_fresh`). Raises TypeError for a cell that is not text; no I/O."""
    kept_spellings = set(keep) | {""}
    kept_levels = {parsing.folded(spelling) for spelling in kept_spellings}
    people: "dict[str, list[int]]" = {}
    spellings: "dict[str, list[str]]" = {}
    part_people: "dict[str, list[int]]" = {}
    # ...each different value's parts read once while the memo has room (`RARE_PARTS_MEMO`: a column of labels holds
    # few different values; free text, as many as rows, is read again row by row past it).
    parts_of: "dict[str, set[str]]" = {}
    for row in range(len(cells)):
        cell = _text(cells[row])
        # ...a part is counted over every value of the column, the published ones too (a common code inside a list
        # is common); a level only over the values the description does not publish.
        if not parsing.trimmed(cell) or len(cell) > FRESH_CAP:
            continue
        person = persons[row] if persons is not None and row < len(persons) else row
        if cell in parts_of:
            parts = parts_of[cell]
        else:
            parts = _value_parts(cell)
            if len(parts_of) < RARE_PARTS_MEMO:
                parts_of[cell] = parts
        for part in parts:
            holding = part_people[part] if part in part_people else []
            if len(holding) < floor and person not in holding:
                part_people[part] = holding + [person]
        level = parsing.folded(cell)
        if cell in kept_spellings or level in kept_levels or (not numbers and _number_class(cell)):
            continue
        known = people[level] if level in people else []
        if len(known) < floor and person not in known:
            people[level] = known + [person]
        written = spellings[level] if level in spellings else []
        if len(known) < floor and cell not in written:
            spellings[level] = written + [cell]
    few: "list[str]" = []
    for level in people:
        if len(people[level]) >= max(1, floor):
            continue
        rare_part = False
        for cell in spellings[level] if level in spellings else []:
            for part in parts_of[cell] if cell in parts_of else _value_parts(cell):
                rare_part = rare_part or len(part_people[part]) < floor
            rare_part = rare_part or _a_detail(cell)
        if rare_part:
            few += [level]
    found = _filter_new(2 * len(few))
    for level in few:
        _filter_add(found, level)
        for cell in spellings[level] if level in spellings else []:
            _filter_add(found, cell)
    return _filter_written(found)


def _numbered_remark(cell: str) -> bool:
    """Whether a value is a remark with `NUMBERED_LEAST` numbers or more: `98 F, HR 82, RR 20`; a list of numbers without a word is none."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    # ...a cheap look first: fewer figures than numbers is no such remark.
    if sum(1 for character in cell if "0" <= character <= "9") < NUMBERED_LEAST:
        return False
    kinds = [kind for kind, _written in word_tokens(cell)]
    return sum(1 for kind in kinds if kind == "n") >= NUMBERED_LEAST and "w" in kinds


def _numbered_remarks(cells: "list[str]", keep: "list[str]", persons: "list[int] | None",
                      floor: int) -> "dict[str, object] | None":
    """The filter of a column's whole remarks with `NUMBERED_LEAST` numbers or more that fewer than ``floor`` different people hold (each row its own where ``persons`` is None), folded; None where it has none (plan P4-D773).

    WHY. A template's numbers take ONE real row's ranks, moved a little (`_ranks`), and a number with few values comes back
    as it was: `98 F, HR 82, RR 20, SpO2 92% RA` was one patient's whole remark again, in 795 of 24,000 cells where chance
    makes 14. `_rare_values_filter` leaves such a value out, for its parts are common and a form may have no other value
    left; so this filter stands apart, and `_cell_of` draws again a few times and never for ever.

    A REMARK OF ANY LENGTH IS ASKED: the prose that a form fixes behind its numbers makes a remark long and no more its
    own (the fifth outside reading: 13,074 of 20,000 notes of 216 characters were whole real ones). One longer than
    `FRESH_CAP` is held by its digest, eight bytes and not the note, and read once however often it stands.
    Raises TypeError for a cell that is not text; no I/O."""
    kept = {parsing.folded(spelling) for spelling in keep} | {""}
    people: "dict[str, list[int]]" = {}
    # ...the long ones by their digests; None for one that is no such remark.
    long_ones: "dict[int, list[int] | None]" = {}
    for row in range(len(cells)):
        cell = _text(cells[row])
        level = parsing.folded(cell)
        if level in kept:
            continue
        person = persons[row] if persons is not None and row < len(persons) else row
        if len(cell) > FRESH_CAP:
            digest = _digest(level)
            if digest not in long_ones:
                long_ones[digest] = [person] if _numbered_remark(level) else None
                continue
            holding = long_ones[digest]
            if holding is not None and len(holding) < floor and person not in holding:
                long_ones[digest] = holding + [person]
            continue
        known = people[level] if level in people else []
        if len(known) < floor and person not in known:
            people[level] = known + [person]
    few = [level for level in people if len(people[level]) < max(1, floor) and _numbered_remark(level)]
    few_long: "list[int]" = []
    for digest in long_ones:
        holding = long_ones[digest]
        if holding is not None and len(holding) < max(1, floor):
            few_long += [digest]
    if not few and not few_long:
        return None
    found = _filter_new(len(few) + len(few_long))
    for level in few:
        _filter_add(found, level)
    for digest in few_long:
        _digest_add(found, digest)
    return _filter_written(found)


def _entry_read(cells: "list[str]", mode: str, keep: "list[str]", persons: "list[int] | None", floor: int,
                held: "list[bool] | None", layout: bool, held_words: bool, own_person: bool, rare: bool,
                zip_shaped: bool) -> "dict[str, object] | None":
    """`entry_of`'s reading of one column, the filter of the values few people hold aside."""
    if mode not in MODES:
        return None
    if mode == MODE_CENSUS:
        return _census_entry(cells, keep)
    if mode == MODE_MAGNITUDE:
        return _magnitude_entry(cells, keep)
    if mode == MODE_DETAIL:
        found = _detail_entry(cells, keep, persons, floor)
        # ...A COLUMN OF WORDS THE DESCRIPTION HOLDS AS RECORD NUMBERS (lane CAT-C: a report whose signed half names its
        # reader) is written as a person's details at the real cells' own lengths, the description's twin holding
        # filler of the spill's length: the record keeps the grid of its real lengths (`held_words`).
        if found is not None and held_words and found["style"] == "words":
            found["real_lengths"] = [int(each) for each in _grid([float(len(cells[row])) for row in _rows_read(len(cells))
                                                                   if parsing.trimmed(cells[row])])]
        return found
    kept_spellings = set(keep) | {""}
    rows = len(cells)
    values: "list[int]" = []
    present = 0
    for row in range(rows):
        cell = _text(cells[row])
        if parsing.trimmed(cell):
            present = present + 1
        if mode == MODE_HELD:
            if held is not None and row < len(held) and held[row]:
                values += [row]
        elif cell not in kept_spellings and parsing.trimmed(cell):
            values += [row]
    if not values:
        return None
    read = [values[place] for place in _rows_read(len(values))]
    if mode == MODE_TAIL:
        listed = _list_facts(cells, values, persons, floor)
        if listed is not None:
            return {
                "mode": mode, "style": "words", "rows": rows, "values": len(values), "present": present,
                "read": len(read), "keep": _joined(sorted(kept_spellings), _SEP), "kept": "", "templates": {},
                "list": listed,
            }
    style = "words"
    if mode == MODE_IDENTIFIER:
        style = _run_style([cells[row] for row in read[:2000]])
    elif mode == MODE_FREE:
        spaced = 0
        different: "set[str]" = set()
        for row in read[:2000]:
            for character in cells[row]:
                if _is_space(character):
                    spaced = spaced + 1
                    break
            different |= {cells[row]}
        if spaced == 0 and len(different) * 2 >= min(2000, len(read)):
            found_style = _run_style([cells[row] for row in read[:2000]])
            # ...a token of base 64 or hexadecimal alone, or a key's letters and figures (`P2162179`, `S23-012345`),
            # is written as record numbers, off the real; marks and words between numbers (`sys=141;dia=74`) stay words.
            if found_style != "plain" or _key_shaped([cells[row] for row in read[:2000]]):
                style = found_style
    # THE WORDS KEPT: a run of letters `floor` different people write.
    people: "dict[str, list[int]]" = {}
    written_times: "dict[str, int]" = {}
    tokens_of: "list[list[tuple[str, str]]]" = []
    for row in read:
        cell = cells[row]
        if _holds_a_mark(cell) or (style == "words" and _names_or_calls(cell)):
            tokens_of += [[]]
            continue
        tokens = _tokens_read(cell) if style == "words" else run_tokens(cell, style)
        tokens_of += [tokens]
        person = persons[row] if persons is not None and row < len(persons) else row
        for kind, written in tokens:
            if kind == "w" or kind == "l":
                _people_add(people, written, person, floor)
                written_times[written] = (written_times[written] if written in written_times else 0) + 1
    # THE NUMBERS FEW PEOPLE HAVE ARE NOT LEARNED (version 0.1.1, plan P4-D745): from here on another stands in each one's place.
    few: "dict[str, object]" = {}
    openings: "dict[str, str] | None" = None
    if style == "words":
        few = _numbers_of_few(cells, tokens_of, persons, floor, mode == MODE_TAIL)
        if few:
            openings = _openings(cells, values) if _openings(cells, read) else {}
            tokens_of = _numbers_stood_in(tokens_of, few, openings, mode == MODE_TAIL)
    # ...at most `KEPT_WORDS` of them, the most written first (a word past them is made up where it stands).
    ranked = sorted((-written_times[word], word) for word in people if len(people[word]) >= floor)
    kept: "set[str]" = {word for _times, word in ranked[:KEPT_WORDS]}
    # THE TEMPLATES: a key `floor` different people wear.
    holders: "dict[str, list[int]]" = {}
    worn: "dict[str, int]" = {}
    slotted: "dict[str, list[list[tuple[str, str]]]]" = {}
    keys: "list[str]" = []
    for place in range(len(read)):
        tokens = tokens_of[place]
        if not tokens:
            keys += [""]
            continue
        key, slots = _word_key(tokens, kept) if style == "words" else _run_key(tokens, kept)
        keys += [key]
        row = read[place]
        person = persons[row] if persons is not None and row < len(persons) else row
        _people_add(holders, key, person, floor)
        worn[key] = (worn[key] if key in worn else 0) + 1
        if key not in slotted:
            slotted[key] = []
        if len(slotted[key]) < SLOT_SAMPLE:
            slotted[key] += [slots]
    templates: "dict[str, object]" = {}
    covered = 0
    for key in sorted(worn):
        if not key or (len(holders[key]) < floor and not (rare and _no_letters_kept(key))):
            continue
        if mode == MODE_TAIL and _WORD in key:
            continue
        built = _template(slotted[key], worn[key])
        # ...a template whose dates all lie at or before the year cut draws none: not kept (its cells are left).
        if "calendar" in built and not typing.cast("dict[str, object]", built["calendar"])["cells"]:
            continue
        templates[key] = built
        covered = covered + worn[key]
    if mode == MODE_TAIL and covered < TAIL_SHARE * len(read):
        return None
    entry: "dict[str, object]" = {
        "mode": mode, "style": style, "rows": rows, "values": len(values), "present": present, "read": len(read),
        "keep": _joined(sorted(kept_spellings), _SEP), "kept": _joined(sorted(kept), _SEP), "templates": templates,
    }
    if style == "words":
        entry[NUMBERS_OF_FEW] = few
    if mode == MODE_IDENTIFIER or style != "words":
        if not templates:
            # ...A COLUMN OF RECORD NUMBERS NO TEMPLATE IS KEPT FOR (no layout eleven people wear) still keeps the
            # filter of its real keys as a guard, and its cells stay the description's twin's (release 38's outside
            # review, item 2: with no entry, the zone's other columns written in their layout drew its real keys).
            return _members_kept(_guard_entry(cells, values, mode, style, rows, present, read, kept_spellings),
                                 cells, values, persons, floor, own_person) if mode == MODE_IDENTIFIER else None
        # ...a column of record numbers also keeps the filter of its real keys and its templates' places over every
        # row, so the twin writes its keys in their real layout (lane CAT-C).
        # ...BUT NOT A COLUMN OF WORDS THE DESCRIPTION HOLDS AS RECORD NUMBERS (a report signed by its reader, held by an
        # open question offering `identifier`): its kept runs of letters are words and names, so it keeps the rules
        # it had (`_wordy`).
        # ...and a column of record numbers kept off its layout (a Safe Harbor element, a column of words) keeps the
        # filter of its real keys all the same, so no key another column writes in its layout is one of them.
        laid = layout and mode == MODE_IDENTIFIER and not _wordy([cells[row] for row in read[:2000]])
        _identifier_facts(entry, cells, values, style, kept, floor, persons, laid,
                          mode == MODE_IDENTIFIER and not laid, zip_shaped)
        entry["longest"] = max(len(cells[row]) for row in values)
        return _members_kept(entry, cells, values, persons, floor, own_person) if mode == MODE_IDENTIFIER else entry
    free_at = [place for place in range(len(read)) if keys[place] and keys[place] not in templates]
    if free_at and mode != MODE_TAIL:
        places = _places_of_words(kept)
        size = len(places)
        beside, near, others = _pairs_counted(cells, persons, floor, places)
        chain = _free_chain([tokens_of[place] for place in free_at], kept, beside, floor, places)
        met = _filter_new(len(others))
        for other in sorted(others):
            _filter_add(met, other)
        chain[WORDS_MET] = _filter_written(met)
        chain[PAIRS_OF_FEW] = _bitmap_of({pair for pair in range(size * size) if 0 < near[pair] < min(floor, 255)}, size * size)
        entry["free"] = chain
        # ...and the free cells' own lengths, which a free value of the twin is drawn at (the description's twin packs
        # its lengths to four published facts, not to the real spread).
        entry["free_lengths"] = [int(each) for each in _grid([float(len(cells[read[place]])) for place in free_at])]
    if not templates and "free" not in entry:
        return None
    if openings is None:
        openings = _openings(cells, values) if _openings(cells, read) else {}
    entry["openings"] = openings
    return entry


def _no_letters_kept(key: str) -> bool:
    """Whether a template keeps no letter as written: each run of letters a slot drawn anew, only marks and spaces
    kept (`<n>/<n>`, `<n>-<a>`), so its layout names nothing a person wrote."""
    for part in _parts_of(key):
        if part[:1] != _LIT:
            continue
        for character in part[1:]:
            if _is_letter(character) and not _is_digit(character):
                return False
    return True


def _guard_entry(cells: "list[str]", values: "list[int]", mode: str, style: str, rows: int, present: int,
                 read: "list[int]", kept_spellings: "set[str]") -> "dict[str, object]":
    """The entry of a column of record numbers no template is kept for: no template, the filter of its real keys as a
    guard alone (`_zone_filters` reads it). With no template, `_entry_written` writes nothing for it (a column of keys
    is never of the words style), so the column stays as the description's twin wrote it."""
    found_filter = _filter_new(len(values))
    for row in values:
        for reading in key_readings(cells[row]):
            _filter_add(found_filter, reading)
    return {
        "mode": mode, "style": style, "rows": rows, "values": len(values), "present": present, "read": len(read),
        "keep": _joined(sorted(kept_spellings), _SEP), "kept": "", "templates": {},
        "guard": _filter_written(found_filter),
    }


# -- a person's details ------------------------------------------------------------------------------------


def _detail_entry(cells: "list[str]", keep: "list[str]", persons: "list[int] | None",
                  floor: int) -> "dict[str, object] | None":
    """A person's detail column's entry (`MODE_DETAIL`): its real layouts, every word that could name somebody a slot.

    THE LEAK IT REPLACES THE FILLER OF (lane LEDGER, HIPAA; release 36):
    street addresses, e-mail addresses and telephone numbers written in
    their real templates, every word the floor's people write kept and
    every number drawn inside the real ends, reproduced 1,548 real
    addresses and 72 real e-mail addresses in the twin; release 36 left
    such a column the description's filler, so code that parses it found
    nothing. Here a word is kept as written only where it is the
    column's layout (`_detail_kept`: a word of `DETAIL_VOCABULARY`, a
    label of a reserved domain, a word half the rows write outside any
    host or mail domain); every other word is a slot the twin fills from
    the column's own `NEUTRAL_WORDS` (`_neutral_left`: those no real
    cell writes), and every template keeps its cells off every real one
    by a piece no real cell holds (`_detail_options`): such a made-up
    word, a long run of figures opening with a figure no real run of its
    width opens with, or a short number no real cell of the template
    holds there -- a telephone number's area code and exchange always
    (`_telephone_templates`). Cells without spaces read as keys
    (`P0001234-03`) are written as record numbers off the real by their
    mark (`_identifier_facts`), their layout's letters kept as above.
    Raises TypeError for a cell that is not text; nothing else.
    """
    kept_spellings = set(keep) | {""}
    rows = len(cells)
    values: "list[int]" = []
    present = 0
    for row in range(rows):
        cell = _text(cells[row])
        if parsing.trimmed(cell):
            present = present + 1
            if cell not in kept_spellings:
                values += [row]
    if not values:
        return None
    read = [values[place] for place in _rows_read(len(values))]
    style = "words"
    spaced = 0
    different: "set[str]" = set()
    for row in read[:2000]:
        for character in cells[row]:
            if _is_space(character):
                spaced = spaced + 1
                break
        different |= {cells[row]}
    sample = [cells[row] for row in read[:2000]]
    if spaced == 0 and len(different) * 2 >= min(2000, len(read)) and not _telephones(sample[:400]):
        found_style = _run_style(sample)
        if found_style != "plain" or _key_shaped(sample):
            style = found_style
    people: "dict[str, list[int]]" = {}
    rows_with: "dict[str, int]" = {}
    rows_headed: "dict[str, int]" = {}
    hosted: "set[str]" = set()
    reserved: "set[str]" = set()
    # ...a host's or mail domain's naming labels (every label but its last and a leading `www`, under no reserved
    # name): never kept, a word of `DETAIL_VOCABULARY` among them (the outside review of release 37, item 1).
    named: "set[str]" = set()
    tokens_of: "list[list[tuple[str, str]]]" = []
    for row in read:
        cell = cells[row]
        if _holds_a_mark(cell):
            tokens_of += [[]]
            continue
        tokens = _tokens_read(cell) if style == "words" else run_tokens(cell, style)
        tokens_of += [tokens]
        person = persons[row] if persons is not None and row < len(persons) else row
        marks = _host_marks(tokens) if style == "words" else [0 for _token in tokens]
        seen_here: "set[str]" = set()
        headed_here: "set[str]" = set()
        for at in range(len(tokens)):
            kind, written = tokens[at]
            if kind != "w" and kind != "l":
                continue
            _people_add(people, written, person, floor)
            # ...a word counts toward the layout share only where it stands in a link's path or query (after `/`,
            # `?`, `&`, `=` or `#`, outside every host) or in a key: a word most rows of an address write (a street, a
            # city) is a place, not the layout (the outside review of release 37, item 1).
            # ...or as a heading (lane CAT-D: `IMPRESSION:` opening a line of a report, `_heading_at`): a heading most
            # rows write is the report's layout, as a link's path is, and is kept as written; every other word of the
            # cell -- a finding, an impression, the reader's name -- is made up as before.
            placed = style != "words" or (marks[at] == 0 and at > 0 and tokens[at - 1][0] == "o"
                                          and tokens[at - 1][1] in _LINK_MARKS)
            if written not in seen_here and placed:
                seen_here |= {written}
                rows_with[written] = (rows_with[written] if written in rows_with else 0) + 1
            elif written not in headed_here and not placed and _heading_at(tokens, at):
                headed_here |= {written}
                rows_headed[written] = (rows_headed[written] if written in rows_headed else 0) + 1
            if marks[at] == 1 or marks[at] == 3:
                hosted |= {written}
            elif marks[at] == 2:
                reserved |= {written}
            if marks[at] == 3:
                named |= {written}
    # ...and the numbers few people have are not learned here either, those that point to one person in a text in words
    # (version 0.1.1, plan P4-D745): the others are the layout's, kept off the real by this column's own rules.
    few: "dict[str, object]" = {}
    openings = _openings(cells, values) if style == "words" else {}
    if style == "words":
        few = _numbers_of_few(cells, tokens_of, persons, floor, True)
        if few:
            tokens_of = _numbers_stood_in(tokens_of, few, openings, True)
    # ...headings are a report's layout only where its rows open lines with HEADINGS_LEAST of them or more, each in
    # `LAYOUT_SHARE` of the rows and the floor of people (`EXAM:`, `OBSERVED:`, `IMPRESSION:`): one capital word with a
    # colon most rows open with may be the name of the clinician who signs them (release 39's outside review, item 2).
    headings = [word for word in sorted(rows_headed) if rows_headed[word] >= LAYOUT_SHARE * len(read)
                and word in people and len(people[word]) >= floor]
    if len(headings) >= HEADINGS_LEAST:
        for word in headings:
            rows_with[word] = max(rows_with[word] if word in rows_with else 0, rows_headed[word])
    kept = {word for word in _detail_kept(people, rows_with, hosted, reserved, floor, len(read)) if word not in named}
    holders: "dict[str, list[int]]" = {}
    worn: "dict[str, int]" = {}
    slotted: "dict[str, list[list[tuple[str, str]]]]" = {}
    for place in range(len(read)):
        tokens = tokens_of[place]
        if not tokens:
            continue
        key, slots = _word_key(tokens, kept) if style == "words" else _run_key(tokens, kept)
        row = read[place]
        _people_add(holders, key, persons[row] if persons is not None and row < len(persons) else row, floor)
        worn[key] = (worn[key] if key in worn else 0) + 1
        if key not in slotted:
            slotted[key] = []
        if len(slotted[key]) < SLOT_SAMPLE:
            slotted[key] += [slots]
    templates: "dict[str, object]" = {}
    for key in sorted(worn):
        if key and len(holders[key]) >= floor:
            templates[key] = _template(slotted[key], worn[key])
    if not templates:
        return None
    entry: "dict[str, object]" = {
        "mode": MODE_DETAIL, "style": style, "rows": rows, "values": len(values), "present": present,
        "read": len(read), "keep": _joined(sorted(kept_spellings), _SEP), "kept": _joined(sorted(kept), _SEP),
        "templates": templates,
    }
    if style == "words":
        entry[NUMBERS_OF_FEW] = few
    if style != "words":
        _identifier_facts(entry, cells, values, style, kept, floor, persons)
        entry["longest"] = max(len(cells[row]) for row in values)
        return entry
    for key in sorted(templates):
        template = typing.cast("dict[str, object]", templates[key])
        if any(f"{slot['k']}" not in ("n", "w") for slot in typing.cast("list[dict[str, object]]", template["slots"])):
            del templates[key]
    if not templates:
        return None
    _absent_facts(typing.cast("dict[str, dict[str, object]]", templates), cells, values, kept, slotted)
    entry["openings"] = openings
    entry["neutral"] = _neutral_left(cells)
    entry["real_runs"] = _joined(_runs_at_lengths(cells, {len(word) for word in typing.cast("list[str]", entry["neutral"])}),
                             _SEP)
    long_runs = _long_runs_of(cells, values, openings)
    if long_runs is not None:
        entry[LONG_RUNS] = long_runs
    fractions = _long_fractions_of(cells, values)
    if fractions is not None:
        entry[LONG_FRACTIONS] = fractions
    return entry


# A detail column's filter of its real long runs of figures, kept where no opening figure is free (`_long_runs_of`).
LONG_RUNS = "long_runs"


# ...and of its real numbers with `FRACTION_RUN` figures or more behind their point (a latitude, a longitude: HIPAA's
# Safe Harbor names geocodes), each as its figures are written (`_long_fractions_of`).
LONG_FRACTIONS = "long_fractions"
FRACTION_RUN = 3


def _long_fractions_of(cells: "list[str]", values: "list[int]") -> "dict[str, object] | None":
    """The filter of a detail column's real numbers with `FRACTION_RUN` figures or more behind their point, without their
    sign (version 0.1.1, plan P4-D758); None where it has none. Every row is read."""
    count = 0
    found: "_Filter | None" = None
    for adding in (False, True):
        if adding:
            if not count:
                return None
            found = _filter_new(count)
        for row in values:
            for number in _fractions_in(cells[row]):
                if found is None:
                    count = count + 1
                else:
                    _filter_add(found, number)
    return _filter_written(found) if found is not None else None


def _fractions_in(cell: str) -> "list[str]":
    """The numbers of a cell with `FRACTION_RUN` figures or more behind their point, as their figures are written."""
    found: "list[str]" = []
    at = 0
    while at < len(cell):
        if not _is_digit(cell[at]):
            at = at + 1
            continue
        start = at
        while at < len(cell) and _is_digit(cell[at]):
            at = at + 1
        point = at
        if at + 1 < len(cell) and cell[at] == "." and _is_digit(cell[at + 1]):
            at = at + 1
            while at < len(cell) and _is_digit(cell[at]):
                at = at + 1
            if at - point - 1 >= FRACTION_RUN:
                found += [cell[start:at]]
    return found


def _long_runs_of(cells: "list[str]", values: "list[int]", openings: "dict[str, str]") -> "dict[str, object] | None":
    """The filter of a detail column's real runs of `OPENING_RUN` figures or more, of the widths whose real runs open with
    every figure from 1 to 9 (version 0.1.1, plan P4-D758); None where no width does.

    A long run is kept off the real by its first figure (`_opened_off`). Where the real ones of its width leave none free
    -- the lot numbers behind the names of implants, the postal codes of a whole country in addresses -- a number that
    many people share was written as it stands, the cell being off the real by a made-up word alone. Every row is read."""
    full = {width for width in openings if all([figure in openings[width] for figure in "123456789"])}
    if not full:
        return None
    count = 0
    found: "_Filter | None" = None
    for adding in (False, True):
        if adding:
            found = _filter_new(count)
        for row in values:
            cell = cells[row]
            run = 0
            for at in range(len(cell) + 1):
                if at < len(cell) and _is_digit(cell[at]):
                    run = run + 1
                    continue
                if run >= OPENING_RUN and f"{run}" in full:
                    if found is None:
                        count = count + 1
                    else:
                        _filter_add(found, cell[at - run:at])
                run = 0
    return _filter_written(found) if found is not None else None


def _heading_at(tokens: "list[tuple[str, str]]", at: int) -> bool:
    """Whether a word stands as a heading: capital letters alone, two or more, opening the cell or a line, a colon
    straight after it (`IMPRESSION:`, `EXAM:`)."""
    written = tokens[at][1]
    if len(written) < 2 or [character for character in written if not "A" <= character <= "Z"]:
        return False
    if at + 1 >= len(tokens) or tokens[at + 1][1][:1] != ":":
        return False
    return at == 0 or (tokens[at - 1][0] == "s" and "\n" in tokens[at - 1][1])


def _detail_kept(people: "dict[str, list[int]]", rows_with: "dict[str, int]", hosted: "set[str]",
                 reserved: "set[str]", floor: int, read: int) -> "set[str]":
    """The words a person's detail column keeps as written: each at least `floor` different people write, and a word
    of `DETAIL_VOCABULARY`, a label of a reserved domain seen in no other host, or a word `LAYOUT_SHARE` of the rows
    read write in a link's path or query, in a key or as a heading (`rows_with`, `_heading_at`), outside every host
    and mail domain (a host or a
    domain names a person's employer or their own site). A host's naming labels are set aside by the caller."""
    kept: "set[str]" = set()
    for word in people:
        if len(people[word]) < floor:
            continue
        layout = word in rows_with and rows_with[word] >= LAYOUT_SHARE * read and word not in hosted
        if _lowered(word) in DETAIL_VOCABULARY or layout or (word in reserved and word not in hosted):
            kept |= {word}
    return kept


def _host_marks(tokens: "list[tuple[str, str]]") -> "list[int]":
    """Each token's place in a web host or a mail domain: 0 outside one, 1 inside one, 2 inside one under a reserved
    name (`RESERVED_DOMAINS`, `RESERVED_TOP`: documentation names that are nobody's, read on each label whole), 3 in a
    naming label of one under no reserved name (every label but the last and a leading `www`: the name of an
    employer or a person's own site, never kept). A host opens after `://`, a mail domain after `@`, and `www.` opens
    one where it starts a word; each runs over words, numbers, `.` and `-`."""
    marks = [0 for _token in tokens]
    for place in range(len(tokens)):
        kind, written = tokens[place]
        start = -1
        if kind == "o" and written == "@":
            start = place + 1
        elif (kind == "o" and written == ":" and place + 2 < len(tokens) and tokens[place + 1] == ("o", "/")
              and tokens[place + 2] == ("o", "/")):
            start = place + 3
        elif (kind == "w" and _lowered(written) == "www" and place + 1 < len(tokens) and tokens[place + 1] == ("o", ".")
              and (place == 0 or tokens[place - 1][0] == "s")):
            start = place
        if start < 0:
            continue
        end = start
        while end < len(tokens) and (tokens[end][0] in ("w", "n") or tokens[end] == ("o", ".")
                                     or tokens[end] == ("o", "-")):
            end = end + 1
        # ...each label whole, its words, numbers and dashes together (the outside review of release 37, item 1:
        # `example1.com` read as `example.com` by its words alone, so a real domain was kept as a reserved one).
        labels: "list[str]" = []
        label_of: "list[int]" = []
        label = ""
        for at in range(start, end):
            if tokens[at] == ("o", "."):
                labels += [label]
                label = ""
            else:
                label = label + _lowered(tokens[at][1])
            label_of += [len(labels)]
        labels += [label]
        under = bool(labels) and (labels[len(labels) - 1] in RESERVED_TOP or (
            len(labels) >= 2 and (labels[len(labels) - 2], labels[len(labels) - 1]) in RESERVED_DOMAINS))
        last = len(labels) - 1
        for at in range(start, end):
            place = label_of[at - start]
            naming = not under and place != last and not (place == 0 and labels[0] == "www")
            marks[at] = max(marks[at], 2 if under else (3 if naming else 1))
    return marks


def telephones(cells: "list[str]") -> bool:
    """Whether half or more of the cells read as telephone numbers (`_telephones`). Raises nothing but TypeError."""
    return _telephones(cells)


def _telephones(cells: "list[str]") -> bool:
    """Whether half or more of the cells read as telephone numbers to the twin checks (`taxonomy.identifier_words_form`)."""
    from synthtwin import taxonomy

    seen = 0
    calls = 0
    for cell in cells:
        if not parsing.trimmed(cell):
            continue
        seen = seen + 1
        if taxonomy.identifier_words_form(cell, False) == taxonomy.WORDS_TELEPHONE:
            calls = calls + 1
    return seen > 0 and calls * 2 >= seen


def _whole_widths(slot: "dict[str, object]") -> "set[int]":
    """The widths of a number slot's whole figures, over its census or its grid."""
    widths: "set[int]" = set()
    if "census" in slot:
        for each, _count in typing.cast("list[list[object]]", slot["census"]):
            widths |= {len(_number_parts(f"{each}")[1])}
        return widths
    key = f"{slot['key']}"
    for value in typing.cast("list[float]", slot["grid"]):
        widths |= {len(_number_parts(_written_number(value, key, False))[1])}
    return widths


def _absent_facts(templates: "dict[str, dict[str, object]]", cells: "list[str]", values: "list[int]", kept: "set[str]",
                  slotted: "dict[str, list[list[tuple[str, str]]]]") -> None:
    """THE SHORT NUMBERS NO REAL CELL HOLDS: for a telephone template, every whole number of three figures (its area
    code and its exchange: they name a place and a line, so the twin writes none a real number holds); for a template
    with no made-up word and no run of `OPENING_RUN` figures, its first whole number of at most `ABSENT_WIDTH` figures
    (`12 North St` beside kept words alone). The numbers each holds are read over every row, kept as a bitmap."""
    needs: "dict[str, list[int]]" = {}
    phones = _telephone_templates(templates, slotted)
    for key in sorted(templates):
        template = templates[key]
        slots = typing.cast("list[dict[str, object]]", template["slots"])
        template["phone"] = key in phones
        places: "list[int]" = []
        if key in phones:
            places = [at for at in range(len(slots)) if slots[at]["k"] == "n" and f"{slots[at]['key']}"[:2] == "0."
                      and _whole_widths(slots[at]) == {3}]
        elif not any(slot["k"] == "w" for slot in slots) and not any(
                slot["k"] == "n" and max(_whole_widths(slot)) >= OPENING_RUN for slot in slots):
            places = [at for at in range(len(slots)) if slots[at]["k"] == "n" and f"{slots[at]['key']}"[:2] == "0."
                      and max(_whole_widths(slots[at])) <= ABSENT_WIDTH][:1]
        if places:
            needs[key] = places
    if not needs:
        return
    # ...a telephone number's parts pooled over every telephone template of the column, by their order (the area
    # code no real number of the column holds, whether its line number opens with a nought or not).
    used: "dict[str, dict[int, set[int]]]" = {key: {at: set() for at in needs[key]} for key in needs}
    pooled: "dict[int, set[int]]" = {}
    for row in values:
        cell = cells[row]
        if _holds_a_mark(cell):
            continue
        key, slots_of = _word_key(dated(word_tokens(cell)), kept)
        if key not in needs:
            continue
        for order in range(len(needs[key])):
            at = needs[key][order]
            _sign, whole, _after = _number_parts(slots_of[at][1])
            if key in phones:
                pooled[order] = (pooled[order] if order in pooled else set()) | {int(whole or "0")}
            else:
                used[key][at] |= {int(whole or "0")}
    for key in needs:
        absent: "dict[str, str]" = {}
        for order in range(len(needs[key])):
            at = needs[key][order]
            held = (pooled[order] if order in pooled else set()) if key in phones else used[key][at]
            absent[f"{at}"] = _bitmap_of(held, 10 ** ABSENT_WIDTH)
        templates[key]["absent"] = absent


def _telephone_templates(templates: "dict[str, dict[str, object]]",
                         slotted: "dict[str, list[list[tuple[str, str]]]]") -> "set[str]":
    """The templates nine in ten of whose cells read as telephone numbers to the twin checks."""
    from synthtwin import taxonomy

    found: "set[str]" = set()
    for key in templates:
        parts = _parts_of(key)
        rows = slotted[key][:200]
        calls = 0
        for slots in rows:
            text = ""
            at = 0
            for part in parts:
                if part[:1] == _LIT:
                    text = text + part[1:]
                else:
                    text = text + slots[at][1]
                    at = at + 1
            if taxonomy.identifier_words_form(text, False) == taxonomy.WORDS_TELEPHONE:
                calls = calls + 1
        if rows and calls * 10 >= len(rows) * 9:
            found |= {key}
    return found


def _bitmap_of(numbers: "set[int]", size: int) -> str:
    """The numbers below `size` as a bitmap written in hexadecimal, four numbers a character."""
    figures = [0 for _place in range((size + 3) // 4)]
    for number in numbers:
        if 0 <= number < size:
            figures[number // 4] = figures[number // 4] | (1 << (number % 4))
    return _joined([_HEX_LOWER[figure] for figure in figures], "")


def _in_bitmap(bitmap: str, number: int) -> bool:
    """Whether a number is set in a bitmap of `_bitmap_of` (a number past it is not)."""
    if not isinstance(bitmap, str):
        raise TypeError("internal check: a bitmap is text")
    place = number // 4
    if number < 0 or place >= len(bitmap):
        return False
    return (int(bitmap[place:place + 1], 16) >> (number % 4)) & 1 == 1


# -- record numbers in their real layout (lane CAT-C) ------------------------------------------------------------
#
# WHY. The description publishes no record number and keeps its twin's off the real by a place no real key holds a
# character at, or, where the real keys fill a layout's room, by writing them wider than the longest real one
# (`M60000` to `M79999` came out `M0100046`, nine-figure record numbers with their noughts as thirteen figures, `A`
# and seven figures as `Z9` and six): code that checks a key's layout -- its letters, its width, its marks, the
# noughts it opens with -- failed on every row of the twin. The inside record never leaves the computer and Safe
# Harbor binds the twin alone (the owner, 2026-11-18), so the record keeps what the twin needs to write a key in its
# real layout with a number no real key holds: a FILTER of the column's real keys (no real key ever reads as absent
# from it; a key never written there reads as present only by the filter's rare false alarm, and is then not used),
# each read as one person is (`key_readings`), and each template's characters place by place over every row.
#
# A RUN OF A KEY THAT IS A REAL KEY, A REAL ZIP CODE OR A REAL LOT (lane HIPAAFIX-2, HIPAA). The filter keeps a key
# off the real as a WHOLE. A key of two runs or more -- a ZIP+4 code, a register list of record numbers, a device's
# identifier, figures beside letters drawn anew -- drawn place by place in its real layout was off the real as a whole
# while a run inside it was a real one: measured on release 40h's shipped route (K-S3-64, the inside record written at
# the table floor), a column of ZIP codes with a few ZIP+4 forms wrote a real ZIP code as the five figures of 564 of
# its 6,039 twin ZIP+4 cells (each run: unanswered, `keep` and `code`), one written ZIP+4 on every row 1,947 of its
# 20,000, two register lists a real record number as a member of 3 and 2 cells, and six columns of device identifiers
# a real device's lot (`LOT` and three figures) on 58 different twin values. Such a column (`_runs_exposed`) keeps
# beside the filter a filter of every run its real cells hold of `OPENING_RUN` figures or more, or of as many letters
# and figures holding a figure (`run_readings`, the filter's `runs`), and no key the twin writes holds one of them
# (`may_be_real`; `_fresh` for a column kept off its layout). A record written before this keeps no such filter: its
# column with such a template keeps the description's own cells, off the real by their construction
# (`_entry_written`).


def run_readings(text: str, zip_heads: bool = False) -> "list[str]":
    """Each run of `OPENING_RUN` figures or more a text holds, and each run of `OPENING_RUN` ASCII letters and figures
    or more holding a figure (a device's lot `LOT123`, a member `R123456`), each read as `parsing.merged_key` reads it
    (its case folded, the noughts a run of figures opens with dropped: `012345` reads `12345`, `LOT0123` `lot123`),
    each once, in the order they end; and, with ``zip_heads`` (a column the description holds for its ZIP codes),
    before a run of exactly `ZIP_PLUS_FOUR_FIGURES` figures, its first `ZIP_FIGURES` figures, the ZIP code a ZIP+4 code
    written without its hyphen opens with (`522401234` reads `52240` and `522401234`, Codex's review of release 40i,
    items 2 and 3; never for record numbers of nine figures, padded or counting up, whose first figures would fill
    their own room). Linear in the text. Raises TypeError for anything but text; no I/O."""
    written = _text(text)
    found: "list[str]" = []
    seen: "set[str]" = set()
    figures = ""
    mixed = ""
    for character in written + " ":
        if _is_digit(character):
            figures = figures + character
        elif len(figures) >= OPENING_RUN:
            if zip_heads and len(figures) == ZIP_PLUS_FOUR_FIGURES:
                head = parsing.merged_key(figures[:ZIP_FIGURES])
                if head not in seen:
                    seen |= {head}
                    found += [head]
            reading = parsing.merged_key(figures)
            if reading not in seen:
                seen |= {reading}
                found += [reading]
        if not _is_digit(character):
            figures = ""
        if _is_digit(character) or _is_ascii_letter(character):
            mixed = mixed + character
            continue
        held = False
        for each in mixed:
            held = held or _is_digit(each)
        if len(mixed) >= OPENING_RUN and held:
            reading = parsing.merged_key(mixed)
            if reading not in seen:
                seen |= {reading}
                found += [reading]
        mixed = ""
    return found


def _lettered_runs(text: str) -> "list[str]":
    """Each run of ASCII letters and figures a text holds that holds a letter and a figure (`LOT123`, `XLOT1234`), as
    written, in order. Linear in the text; no I/O."""
    found: "list[str]" = []
    run = ""
    for character in _text(text) + " ":
        if _is_digit(character) or _is_ascii_letter(character):
            run = run + character
            continue
        letter = False
        figure = False
        for each in run:
            letter = letter or _is_ascii_letter(each)
            figure = figure or _is_digit(each)
        if letter and figure:
            found += [run]
        run = ""
    return found


def _holds_a_real_run(runs: "dict[str, object]", text: str, kept: "tuple[int, int] | None" = None) -> bool:
    """Whether a key holds a run the filter of a column's real runs holds (`run_readings`): one of its own runs, the
    ZIP code a nine-figure run opens with, or a stretch inside a longer run of letters and figures as long as a real
    run of letters and figures is (`widths`: `XLOT123` and `LOT1234` hold a real `LOT123`; Codex's review of release
    40i, item 2). With ``kept`` (what the column's description fixes in the key, `_kept_places`; lane K of release
    40m2), a run or stretch lying wholly inside those places -- its first ``kept[0]`` characters, or those from
    ``kept[1]`` on -- is not asked: the description publishes them and every real key they govern holds them (`_fresh`);
    a run reaching past them is asked whole. Raises `TextError` for a damaged filter."""
    zip_heads = "zip" in runs and runs["zip"] is True
    readings = run_readings(text, zip_heads) if kept is None else _readings_past(text, zip_heads, kept)
    for reading in readings:
        if _filter_holds(runs, reading):
            return True
    widths = runs["widths"] if "widths" in runs else []
    if not isinstance(widths, list):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    if not widths:
        return False
    for run, at in _lettered_runs_placed(text):
        for width in widths:
            if not isinstance(width, int) or isinstance(width, bool) or width < OPENING_RUN:
                raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
            if width >= len(run):
                continue
            for start in range(len(run) - width + 1):
                if kept is not None and _within_kept(at + start, at + start + width, kept):
                    continue
                stretch = run[start:start + width]
                figure = False
                for each in stretch:
                    figure = figure or _is_digit(each)
                if figure and _filter_holds(runs, parsing.merged_key(stretch)):
                    return True
    return False


def _within_kept(start: int, end: int, kept: "tuple[int, int]") -> bool:
    """Whether the characters from ``start`` up to ``end`` lie wholly inside a value's kept places: its first
    ``kept[0]`` characters, or those from ``kept[1]`` on (lane K of release 40m2)."""
    return end <= kept[0] or start >= kept[1]


def _readings_past(text: str, zip_heads: bool, kept: "tuple[int, int]") -> "list[str]":
    """`run_readings`' readings of a text, each of a run reaching past its kept places (`_within_kept`; lane K of
    release 40m2): the same runs read the same way, a run lying wholly inside them left out, every other read even
    where the same reading stands inside them too. Linear in the text; no I/O."""
    written = _text(text)
    found: "list[str]" = []
    figures = 0
    mixed = 0
    held = False
    for at in range(len(written) + 1):
        character = written[at:at + 1] if at < len(written) else " "
        if _is_digit(character):
            figures = figures + 1
        elif figures >= OPENING_RUN:
            start = at - figures
            if not _within_kept(start, at, kept):
                run = written[start:at]
                if zip_heads and figures == ZIP_PLUS_FOUR_FIGURES:
                    found += [parsing.merged_key(run[:ZIP_FIGURES])]
                found += [parsing.merged_key(run)]
        if not _is_digit(character):
            figures = 0
        if _is_digit(character) or _is_ascii_letter(character):
            mixed = mixed + 1
            held = held or _is_digit(character)
            continue
        if mixed >= OPENING_RUN and held and not _within_kept(at - mixed, at, kept):
            found += [parsing.merged_key(written[at - mixed:at])]
        mixed = 0
        held = False
    return found


def _lettered_runs_placed(text: str) -> "list[tuple[str, int]]":
    """`_lettered_runs`, each run with the place it starts at (lane K of release 40m2). Linear in the text; no I/O."""
    found: "list[tuple[str, int]]" = []
    written = _text(text)
    start = 0
    for at in range(len(written) + 1):
        character = written[at:at + 1] if at < len(written) else " "
        if _is_digit(character) or _is_ascii_letter(character):
            continue
        run = written[start:at]
        letter = False
        figure = False
        for each in run:
            letter = letter or _is_ascii_letter(each)
            figure = figure or _is_digit(each)
        if letter and figure:
            found += [(run, start)]
        start = at + 1
    return found


def _runs_exposed(key: object, zip_shaped: bool = True) -> bool:
    """Whether a key template holds a run another person's key may be read in, which the filter of whole keys does not
    read -- so its column keeps a filter of its real runs (`_identifier_facts`), or, read in a record an earlier release
    wrote, which keeps none, keeps the description's own cells (`_kept_as_described`): two runs or more
    (`run_tokens`' runs, its slots), one of them a run of `OPENING_RUN` figures or wider -- a ZIP+4 code's five figures,
    figures beside letters drawn anew -- or two runs or more of ASCII letters and figures between its marks (its kept
    letters and its slots together), one of them `OPENING_RUN` long or longer and holding a figure -- a member of a list
    of record numbers, a device's lot `LOT123` beside its other numbers; or, ``zip_shaped`` (a column held for its ZIP
    codes, or a record an earlier release wrote, which does not say), one run of `ZIP_PLUS_FOUR_FIGURES` figures (a
    ZIP+4 code written without its hyphen); or a run of hexadecimal or base-64 characters `OPENING_RUN` long or longer,
    inside which figures and letters a real key writes apart stand together (`Ab52391/x1634292`; Codex's review of
    release 40i, item 3)."""
    if not isinstance(key, str):
        return False
    slots = 0
    wide = False
    stretches = 0
    length = 0
    figure = False
    for part in _parts_of(key) + [_LIT + " "]:
        if part[:1] == _RUN:
            slots = slots + 1
            width = f"{part[2:]}"
            figures = width != ""
            for character in width:
                figures = figures and _is_digit(character)
            if part[1:2] == "d" and figures and int(width) >= OPENING_RUN:
                wide = True
            if zip_shaped and part[1:2] == "d" and figures and int(width) == ZIP_PLUS_FOUR_FIGURES:
                return True
            if part[1:2] in ("h", "b") and figures and int(width) >= OPENING_RUN:
                return True
            length = length + (int(width) if figures else 0)
            figure = figure or part[1:2] in ("d", "h", "b")
            continue
        for character in part[1:] if part[:1] == _LIT else "":
            if _is_digit(character) or _is_ascii_letter(character):
                length = length + 1
                figure = figure or _is_digit(character)
                continue
            if length:
                stretches = stretches + 1
                wide = wide or (length >= OPENING_RUN and figure)
            length = 0
            figure = False
    return (slots >= 2 or stretches >= 2) and wide


def _runs_state(entry: object) -> str:
    """What a record-number column's entry keeps of its real runs (lane HIPAAFIX-2; Codex's review of release 40i):
    `held` (their filter, `runs`), `none` (read by this release: a template exposed, no real cell holding a run),
    `withheld` (more runs than the filter holds at its rate, or nine-figure runs opening with more than `HEADS_MOST`
    ZIP codes) or `unread` (no `runs` at all: a record an earlier release wrote, or a column no template of which is
    exposed, `_runs_exposed`, which `_kept_as_described` tells apart)."""
    if not isinstance(entry, dict):
        return "unread"
    for held in ("filter", "guard"):
        written = entry[held] if held in entry else None
        if isinstance(written, dict) and "runs" in written:
            runs = written["runs"]
            if isinstance(runs, dict):
                return "held"
            if runs is None:
                return "none"
            return "withheld"
    return "unread"


def _own_runs(entry: object) -> "dict[str, object] | None":
    """The filter of the real runs a record-number column's entry keeps beside its filter or its guard (`runs`), or
    None where it keeps none (`_runs_state`)."""
    if not isinstance(entry, dict):
        return None
    for held in ("filter", "guard"):
        written = entry[held] if held in entry else None
        if isinstance(written, dict) and "runs" in written and isinstance(written["runs"], dict):
            return typing.cast("dict[str, object]", written["runs"])
    return None


def key_readings(text: str) -> "list[str]":
    """The readings a record number is one key by: its merged key (`parsing.merged_key`: folded, its marks dropped,
    each run of figures without the noughts it opens with, so `000201`, `201` and `REC-0201` read `201`, `201` and
    `rec201`) and, where the whole cell reads as a whole number written with a point or an exponent
    (`1.71457E+09`), that number's figures. Raises TypeError for anything but text; no I/O."""
    merged = parsing.merged_key(_text(text))
    found = [merged] if merged else []
    whole = _whole_reading(parsing.trimmed(text))
    if whole and whole not in found:
        found += [whole]
    return found


def _whole_reading(text: str) -> str:
    """A cell's figures where the whole cell reads as a whole number written with a point or an exponent, else ''.

    The noughts a number's value does not need (`_noughts_dropped`: those it opens with, those closing its part after
    the point) are dropped before its length is read, so `201.` followed by any count of noughts reads `201` as `201.0`
    does (release 38's outside review, item 1: a cell past forty characters read as no number, and a key another
    column wrote as `201` was taken as fresh)."""
    if not text:
        return ""
    figures = False
    marked = False
    for character in text:
        if _is_digit(character):
            figures = True
        elif character in ".eE":
            marked = True
        elif character not in "+-":
            return ""
    if not figures or not marked:
        return ""
    text = _noughts_dropped(text)
    if len(text) > 40:
        return ""
    try:
        value = float(text)
    except (ValueError, OverflowError):
        return ""
    if value - value != 0.0 or abs(value) >= 9.2e18 or value != float(int(value)):
        return ""
    return f"{abs(int(value))}"


def _noughts_dropped(text: str) -> str:
    """A number's text (figures, one point, an exponent, signs) with the noughts its value does not need dropped: those
    its whole part opens with, those closing its part after the point, those its exponent opens with. The value read
    from it is the same; a text of another shape comes back as it is. No I/O."""
    cut = len(text)
    for at in range(len(text)):
        if text[at:at + 1] == "e" or text[at:at + 1] == "E":
            cut = at
            break
    mantissa = text[:cut]
    tail = text[cut:]
    sign = ""
    if mantissa[:1] == "+" or mantissa[:1] == "-":
        sign = mantissa[:1]
        mantissa = mantissa[1:]
    point = len(mantissa)
    for at in range(len(mantissa)):
        if mantissa[at:at + 1] == ".":
            point = at
            break
    whole = mantissa[:point]
    part = mantissa[point + 1:] if point < len(mantissa) else ""
    if "." in part:
        return text
    start = 0
    while start < len(whole) - 1 and whole[start:start + 1] == "0":
        start = start + 1
    whole = whole[start:]
    end = len(part)
    while end > 0 and part[end - 1:end] == "0":
        end = end - 1
    written = sign + whole + ("." + part[:end] if point < len(mantissa) else "")
    if tail:
        digits = tail[1:]
        marked = ""
        if digits[:1] == "+" or digits[:1] == "-":
            marked = digits[:1]
            digits = digits[1:]
        start = 0
        while start < len(digits) - 1 and digits[start:start + 1] == "0":
            start = start + 1
        written = written + tail[:1] + marked + digits[start:]
    return written


@dataclasses.dataclass
class _Filter:
    """A column's filter of its real keys while it is read: its bits, how many places a key sets, the bits as bytes."""

    bits: int
    hashes: int
    data: bytearray


def _filter_new(count: int) -> _Filter:
    """A filter for about `count` keys: `KEY_FILTER_BITS` bits a key, a power of two between the bounds."""
    bits = KEY_FILTER_LEAST
    while bits < count * KEY_FILTER_BITS and bits < KEY_FILTER_MOST:
        bits = bits * 2
    hashes = max(1, min(KEY_FILTER_HASHES, (bits * 69) // (max(1, count) * 100)))
    return _Filter(bits, hashes, bytearray(bits // 8))


def _filter_places(text: str, bits: int, hashes: int) -> "list[int]":
    """The places of the filter a reading sets: two digests of it, the second odd, stepped `hashes` times."""
    return _digest_places(_digest(text), bits, hashes)


def _digest_places(first: int, bits: int, hashes: int) -> "list[int]":
    """`_filter_places` of a reading whose digest is known."""
    second = _mixed(first ^ 0x2545F4914F6CDD1D) | 1
    return [(first + place * second) % bits for place in range(hashes)]


def _filter_add(found: _Filter, text: str) -> bool:
    """One reading set in the filter; whether a place of it was not set yet (a key not met before, near enough)."""
    return _digest_add(found, _digest(text))


def _digest_add(found: _Filter, digest: int) -> bool:
    """`_filter_add` of a reading whose digest is known."""
    fresh = False
    for place in _digest_places(digest, found.bits, found.hashes):
        byte = place // 8
        bit = 1 << (place % 8)
        if not found.data[byte] & bit:
            found.data[byte] = found.data[byte] | bit
            fresh = True
    return fresh


def _filter_written(found: _Filter) -> "dict[str, object]":
    """The filter as the record holds it: its bits, its places a key, its bytes in hexadecimal (written a block of
    bytes at a time, so a filter of millions of bytes is joined in linear time)."""
    blocks: "list[str]" = []
    for start in range(0, len(found.data), 4096):
        blocks += [_joined([_BYTE_HEX[value] for value in found.data[start:start + 4096]], "")]
    return {"bits": found.bits, "hashes": found.hashes, "map": _joined(blocks, "")}


def _filter_holds(written: object, text: str) -> bool:
    """Whether a reading may be a real key's: every place it sets is set in the filter the record holds. A real key's
    reading always is; any other is only by the filter's rare false alarm. Raises `TextError` for a damaged filter."""
    if not isinstance(written, dict) or "bits" not in written or "hashes" not in written or "map" not in written:
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    bits, hashes, mapped = written["bits"], written["hashes"], written["map"]
    if (not isinstance(bits, int) or not isinstance(hashes, int) or not isinstance(mapped, str) or bits <= 0
            or hashes <= 0 or len(mapped) * 4 != bits):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    for place in _filter_places(text, bits, hashes):
        byte = place // 8
        # ...a map of other characters than hexadecimal figures is damaged too, and said so (Codex's review of release
        # 40i, item 5: `int` raised ValueError, which the links zone's checks do not read as a damaged record).
        try:
            value = int(mapped[2 * byte:2 * byte + 2], 16)
        except ValueError:
            raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.") from None
        if not (value >> (place % 8)) & 1:
            return False
    return True


def key_filter_of(zone: object, name: str) -> "dict[str, object] | None":
    """The filter of a record-number column's real keys the zone holds (None where it holds none: an older record, or
    no such column). Raises `TextError` for a zone of another version."""
    entries = _entries(zone)
    if name not in entries:
        return None
    entry = entries[name]
    if not isinstance(entry, dict) or "filter" not in entry or not isinstance(entry["filter"], dict):
        return None
    return typing.cast("dict[str, object]", entry["filter"])


def may_be_real(written: "dict[str, object]", text: str, kept: "tuple[int, int] | None" = None) -> bool:
    """Whether a key, read every way it is one person (`key_readings`), may be a real key the filter holds, or holds a
    run a real cell of the filter's column holds, where the filter keeps its column's real runs (`runs`, lane
    HIPAAFIX-2: a ZIP+4 code's five figures, a list's member; `_holds_a_real_run`, a run wholly inside ``kept``'s places
    not asked: `_fresh`). A filter whose runs were withheld or need none reads whole keys alone. Raises `TextError` for
    a damaged filter."""
    for reading in key_readings(text):
        if _filter_holds(written, reading):
            return True
    runs = written["runs"] if "runs" in written else None
    if isinstance(runs, dict):
        return _holds_a_real_run(typing.cast("dict[str, object]", runs), text, kept)
    return False


# -- placeholder members of a column of record numbers (lane CAT-D) --------------------------------------------------
#
# WHY. A data warehouse writes `-1` (unknown) and `-2` (not applicable) in a key column on hundreds of rows. Such a
# member names no person, and code written on the real table picks it out by its spelling (`patient_key > 0`, `key
# == -1`). The twin wrote it as another made-up member (`-5`) or as a made-up key in the real layout, because no twin
# key may be a real key. The owner ruled (2026-11-28; release 38's landing took it as YES): the twin may keep such a
# member as written where at least the floor of people share it. The record keeps those members with the rows each
# holds (`entry["members"]`), and the finished twin writes each on the rows of one of its own values
# (`members_dealt`), after every zone that deals a person's rows.


def _member_shaped(text: str) -> bool:
    """Whether a cell is written as a placeholder member: a minus sign and one to `MEMBER_FIGURES` figures, nothing
    else (`-1`, `-2`, `-99`) -- a shape no issued record number takes."""
    if len(text) < 2 or len(text) > MEMBER_FIGURES + 1 or text[:1] != "-":
        return False
    for character in text[1:]:
        if not _is_digit(character):
            return False
    return True


def _members_of(cells: "list[str]", values: "list[int]", persons: "list[int] | None", floor: int,
                own_person: bool) -> "dict[str, int]":
    """The column's placeholder members (`_member_shaped`, read as written) that at least ``floor`` different people
    hold, each with how many rows hold it; none where the column writes more than `MEMBERS_MOST` different
    member-shaped values (its keys are then negative numbers, and one of them may be a person's).

    People are told apart by ``persons`` (each row's person) where another column names the person; in the person's
    own column (``own_person``), and where no column names one, each row is its own -- a member there names nobody,
    so its rows cannot be told apart by it, and a member-shaped key one person holds on fewer than ``floor`` rows is
    never kept. Every row of ``values`` is read, not a sample. No I/O."""
    rows_of: "dict[str, int]" = {}
    people_of: "dict[str, list[int]]" = {}
    for row in values:
        cell = _text(cells[row])
        if not _member_shaped(cell):
            continue
        if cell not in rows_of:
            if len(rows_of) >= MEMBERS_MOST:
                return {}
            rows_of[cell] = 0
        rows_of[cell] = rows_of[cell] + 1
        person = row if own_person or persons is None or row >= len(persons) else persons[row]
        _people_add(people_of, cell, person, floor)
    found: "dict[str, int]" = {}
    for cell in sorted(rows_of):
        if len(people_of[cell]) >= floor:
            found[cell] = rows_of[cell]
    return found


def _members_kept(entry: "dict[str, object]", cells: "list[str]", values: "list[int]", persons: "list[int] | None",
                  floor: int, own_person: bool) -> "dict[str, object]":
    """A record-number column's entry with its placeholder members (`_members_of`) where it holds any: `members`, each
    member's real rows, and `members_person`, whether the column names the person (the finished twin's person census
    then dealt each person's rows, `members_dealt`)."""
    found = _members_of(cells, values, persons, floor, own_person)
    if found:
        entry["members"] = found
        entry["members_person"] = own_person
    return entry


def _members_held(entry: object) -> "list[tuple[int, str]]":
    """An entry's placeholder members as (real rows, member), the most rows first, a tie by the member; [] for an
    entry holding none (an older record). Raises `TextError` for a damaged list."""
    if not isinstance(entry, dict) or "members" not in entry:
        return []
    members = entry["members"]
    if not isinstance(members, dict):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    held: "list[tuple[int, str]]" = []
    for member in members:
        rows = members[member]
        if (not isinstance(member, str) or not _member_shaped(member) or not isinstance(rows, int)
                or isinstance(rows, bool) or rows <= 0):
            raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
        held += [(rows, member)]
    return [(rows, member) for _negative, member, rows in sorted((-rows, member, rows) for rows, member in held)]


def members_of(zone: object, name: str) -> "list[str]":
    """The placeholder members the zone keeps for a column, the most rows first ([] where it keeps none). Raises
    `TextError` for a zone of another version or a damaged list."""
    entries = _entries(zone)
    return [member for _rows, member in _members_held(entries[name])] if name in entries else []


def _template_of(text: str, style: str, kept: "set[str]") -> str:
    """A key's template under a column's style and kept runs ('' for a cell holding a mark: no template)."""
    if _holds_a_mark(text):
        return ""
    return _run_key(run_tokens(text, style), kept)[0]


def members_dealt(zone: object, name: str, cells: "list[str]") -> "list[str] | None":
    """The finished twin's column with the zone's placeholder members written as the real column writes them (lane
    CAT-D); None where the zone keeps none for it or none is dealt.

    Each member, the most real rows first, takes one different value of the
    twin -- the one whose rows are nearest the member's real rows, a tie to
    the most rows, then by the value -- renamed one for one, so the rows
    sharing it still share one and how many rows hold each value stands. In
    the person's own column (`members_person`) every value may take it: the
    person census dealt each person's rows, the member's among them. In any
    other column only a value written in no real template of the column but a
    member's own may (one the description's twin wrote outside the real
    layouts, or one written in the members' own layout), so no real layout
    loses a row. A member the twin already writes, and a member another value
    of the twin would be one person with (`parsing.merged_key`: `1` beside
    `-1`), is not dealt; nor is a member dealt to a value the twin writes
    several ways (one merged key), which would split that person. Determinism: a fixed function of the zone, the name
    and the cells; no draw. Raises `TextError` for a zone of another version
    or a damaged entry.
    """
    entries = _entries(zone)
    entry = entries[name] if name in entries else None
    members = _members_held(entry)
    if not isinstance(entry, dict) or not members or "mode" not in entry or entry["mode"] != MODE_IDENTIFIER:
        return None
    keep = _spellings_of(entry["keep"]) if "keep" in entry else {""}
    style = f"{entry['style']}" if "style" in entry else "plain"
    kept = _spellings_of(entry["kept"]) if "kept" in entry else set()
    templates = entry["templates"] if "templates" in entry and isinstance(entry["templates"], dict) else {}
    own = "members_person" in entry and entry["members_person"] is True
    counts: "dict[str, int]" = {}
    for cell in cells:
        text = _text(cell)
        if not parsing.trimmed(text) or text in keep:
            continue
        counts[text] = (counts[text] if text in counts else 0) + 1
    merged_of: "dict[str, list[str]]" = {}
    for text in counts:
        merged = parsing.merged_key(text)
        # ...grown in place (release 39's outside review, item 14: a copy a spelling grew as the square of them).
        if merged not in merged_of:
            merged_of[merged] = []
        merged_of[merged] += [text]
    own_layouts = {_template_of(member, style, kept) for _rows, member in members}
    renamed: "dict[str, str]" = {}
    for rows, member in members:
        if member in counts:
            continue
        # ...and never a value the twin writes several ways, which renaming one spelling would split into two persons
        # (release 39's outside review, item 7: `900001` and `0900001`).
        pool = [text for text in counts if text not in renamed and len(merged_of[parsing.merged_key(text)]) == 1
                and (own or _template_of(text, style, kept) not in templates
                     or _template_of(text, style, kept) in own_layouts)]
        if not pool:
            continue
        chosen = sorted((abs(counts[text] - rows), -counts[text], text) for text in pool)[0][2]
        merged = parsing.merged_key(member)
        if [text for text in (merged_of[merged] if merged in merged_of else []) if text != chosen]:
            continue
        renamed[chosen] = member
    if not renamed:
        return None
    return [renamed[_text(cell)] if _text(cell) in renamed else cell for cell in cells]


def _neutral_left(cells: "list[str]") -> "list[str]":
    """The words of `NEUTRAL_WORDS` that no cell of the column writes as a run of letters, in any case: a twin cell
    holding one of them as a run of its own is no real cell (every row read, not a sample)."""
    pool = set(NEUTRAL_WORDS)
    found: "set[str]" = set()
    for cell in cells:
        text = _text(cell)
        start = -1
        for at in range(len(text) + 1):
            if at < len(text) and _is_letter(text[at]):
                if start < 0:
                    start = at
                continue
            if start >= 0:
                run = parsing.folded(text[start:at])
                if run in pool:
                    found |= {run}
                start = -1
    return [word for word in NEUTRAL_WORDS if word not in found]


def _runs_at_lengths(cells: "list[str]", lengths: "set[int]") -> "list[str]":
    """Every run of letters a cell of the column writes, folded, whose length is NONE of `lengths` (the lengths of the
    made-up words left to it), sorted: a word made up by running such words together and cutting it at another
    length is drawn again where it is one of these (`_neutral_drawn`; the outside review of release 37, item 2: on
    addresses whose street words were two letters long, 803 of 20,000 twin cells held a real street word). Kept in the
    inside record only."""
    found: "set[str]" = set()
    for cell in cells:
        text = _text(cell)
        start = -1
        for at in range(len(text) + 1):
            if at < len(text) and _is_letter(text[at]):
                if start < 0:
                    start = at
                continue
            if start >= 0 and at - start not in lengths:
                found |= {parsing.folded(text[start:at])}
            start = -1
    return sorted(found)


def _split_on(text: str, mark: str) -> "list[str]":
    """A text's pieces between each `mark` (read out here: the offline audit takes no mark it cannot trace)."""
    if not isinstance(text, str) or not isinstance(mark, str) or not mark:
        raise TypeError("internal check: a cell and its mark are text")
    pieces: "list[str]" = []
    start = 0
    at = 0
    width = len(mark)
    while at + width <= len(text):
        if text[at:at + width] == mark:
            pieces += [text[start:at]]
            at = at + width
            start = at
        else:
            at = at + 1
    return pieces + [text[start:]]


def _list_facts(cells: "list[str]", values: "list[int]", persons: "list[int] | None",
                floor: int) -> "dict[str, object] | None":
    """A label's tail of lists (`M54.5;I10;K21.9`, several codes a cell): the mark between items that `LIST_SHARE` of
    the tail's cells hold, each item `floor` different people write (in any cell of the column) with how many times it
    is written, whether a cell ever repeats an item or writes its items out of order, and how many items each different
    value of the tail holds, in the real order of the values (the commonest first); None where the items so kept are
    fewer than `LIST_SHARE` of the tail's."""
    tail: "list[str]" = []
    for row in values:
        tail += [_text(cells[row])]
    mark = ""
    for each in LIST_MARKS:
        holding = 0
        for cell in tail:
            if each in cell:
                holding = holding + 1
        if tail and holding >= LIST_SHARE * len(tail):
            mark = each
            break
    if not mark:
        return None
    people: "dict[str, list[int]]" = {}
    times: "dict[str, int]" = {}
    repeats = False
    in_order = True
    for row in range(len(cells)):
        cell = _text(cells[row])
        if not parsing.trimmed(cell):
            continue
        items = _split_on(cell, mark)
        person = persons[row] if persons is not None and row < len(persons) else row
        seen: "set[str]" = set()
        for place in range(len(items)):
            item = items[place]
            repeats = repeats or item in seen
            seen |= {item}
            in_order = in_order and not (place and items[place - 1] > item)
            _people_add(people, item, person, floor)
            times[item] = (times[item] if item in times else 0) + 1
    kept = {item for item in people if len(people[item]) >= floor and parsing.trimmed(item)}
    covered = 0
    total = 0
    counts: "dict[str, int]" = {}
    for cell in tail:
        counts[cell] = (counts[cell] if cell in counts else 0) + 1
        for item in _split_on(cell, mark):
            total = total + 1
            covered = covered + (1 if item in kept else 0)
    if not kept or covered < LIST_SHARE * total:
        return None
    runs: "list[list[int]]" = []
    for _count, cell in sorted((-counts[cell], cell) for cell in counts):
        size = len(_split_on(cell, mark))
        if runs and runs[len(runs) - 1][0] == size:
            runs[len(runs) - 1] = [size, runs[len(runs) - 1][1] + 1]
        else:
            runs += [[size, 1]]
    if len(runs) > LIST_RUNS:
        by_size: "dict[int, int]" = {}
        for size, run in runs:
            by_size[size] = (by_size[size] if size in by_size else 0) + run
        runs = [[size, by_size[size]] for size in sorted(by_size)]
    return {"mark": mark, "items": [[item, times[item]] for item in sorted(kept)], "sizes": runs,
            "repeats": repeats, "in_order": in_order}


def _census_entry(cells: "list[str]", keep: "list[str]") -> "dict[str, object] | None":
    """A measurement column's real spellings and how many cells write each (`MODE_CENSUS`); None past `CENSUS_SPELLINGS`.
    The cells are the column's as the record reads them, each text few people share set aside before (`texts_of_few`),
    and the entry says so (`TEXTS_ASIDE`; how many, its caller writes)."""
    kept_spellings = set(keep) | {""}
    counts: "dict[str, int]" = {}
    for cell in cells:
        text = _text(cell)
        if text in kept_spellings or not parsing.trimmed(text):
            continue
        counts[text] = (counts[text] if text in counts else 0) + 1
        if len(counts) > CENSUS_SPELLINGS:
            return None
    if not counts:
        return None
    ordered = sorted((_sort_value(each), each) for each in counts)
    return {"mode": MODE_CENSUS, "style": "census", "rows": len(cells), "keep": _joined(sorted(kept_spellings), _SEP),
            "kept": "",
            "templates": {}, "census": [[each, counts[each]] for _value, each in ordered], TEXTS_ASIDE: 0,
            "values": sum(counts[each] for each in counts)}


# The census entry's word that the texts few people share were set aside before it was read, and how many cells of its own
# they were (plans P4-D743 and P4-D747). The entry of a record version 0.1.0 wrote has none, and may hold such a text.
TEXTS_ASIDE = "texts_aside"


# The census entry's word that its cells are the column's as the description joined them (plan P4-D756): a number that few
# people hold stands there as the value its band is written as. Such a census is dealt only where the twin's own cells
# stand further from it than `CENSUS_APART`, in the share of the numbers up to one of them or on one of them.
CENSUS_JOINED = "joined"
CENSUS_APART = 0.05


def _census_apart(census: "list[list[object]]", numbers: "list[float]") -> bool:
    """Whether a twin's numbers, in order, stand further from a census than `CENSUS_APART`."""
    counts: "dict[float, int]" = {}
    total = 0
    for spelling, count in census:
        value = _sort_value(f"{spelling}")
        counts[value] = (counts[value] if value in counts else 0) + int(f"{count}")
        total = total + int(f"{count}")
    held: "dict[float, int]" = {}
    for value in numbers:
        held[value] = (held[value] if value in held else 0) + 1
    ahead = 0.0
    for value in sorted({**counts, **held}):
        here = ((held[value] if value in held else 0) / len(numbers)
                - (counts[value] if value in counts else 0) / total)
        ahead = ahead + here
        if abs(here) > CENSUS_APART or abs(ahead) > CENSUS_APART:
            return True
    return False


# How many persons' cells of one number are looked through for one that fits what a number still lacks, before one is parted.
_FITTING_LOOKED_AT = 200


def _joined_census_dealt(entry: "dict[str, object]", cells: "list[str]", owners: "list[int] | None",
                         once: bool) -> "list[str] | None":
    """The twin's value cells dealt a census of the column as its description joins it (`CENSUS_JOINED`), in the order of
    their numbers, each number on its share of the rows, or None where they stand near it already. The cells that one
    person (``owners``) holds of one number are written alike, so a dose stays the same from visit to visit: where they
    are more than a number still lacks, the next person's of the same number that fit go first, and they are parted
    between two numbers where none does. Where the column holds one value a person (``once``) all that person's cells
    are written alike and never parted, so a count may be a few rows off."""
    keep = _spellings_of(entry["keep"])
    census = typing.cast("list[list[object]]", entry["census"])
    places = [row for row in range(len(cells)) if _text(cells[row]) not in keep and parsing.trimmed(cells[row])]
    if not places or not census or (owners is not None and len(owners) != len(cells)):
        return None
    if TEXTS_ASIDE not in entry and _census_may_hold_a_remark(census):
        return None
    value_of = {row: _sort_value(cells[row]) for row in places}
    if not _census_apart(census, [value_of[row] for row in places]):
        return None
    groups: "dict[tuple[float, int], list[int]]" = {}
    first: "dict[int, float]" = {}
    for row in places:
        owner = owners[row] if owners is not None else row
        if once and owner not in first:
            first[owner] = value_of[row]
        key = (first[owner] if once else value_of[row], owner)
        if key in groups:
            groups[key] += [row]
        else:
            groups[key] = [row]
    waiting = sorted((key[0], groups[key][0], key[1]) for key in groups)
    shares = _census_shares(census, len(places))
    written = [cell for cell in cells]
    taken: "dict[int, bool]" = {}
    start = 0
    lacking = 0
    for at in range(len(census)):
        lacking = lacking + shares[at]
        while lacking > 0 and start < len(waiting):
            if start in taken:
                start = start + 1
                continue
            chosen = start
            for other in range(start, min(len(waiting), start + _FITTING_LOOKED_AT)):
                if waiting[other][0] != waiting[start][0]:
                    break
                if other not in taken and len(groups[(waiting[other][0], waiting[other][2])]) <= lacking:
                    chosen = other
                    break
            key = (waiting[chosen][0], waiting[chosen][2])
            rows = groups[key]
            if len(rows) > lacking and not once:
                groups[key] = rows[lacking:]
                rows = rows[:lacking]
            else:
                taken[chosen] = True
            for row in rows:
                written[row] = f"{census[at][0]}"
            lacking = lacking - len(rows)
    for left in range(start, len(waiting)):
        if left not in taken:
            for row in groups[(waiting[left][0], waiting[left][2])]:
                written[row] = f"{census[-1][0]}"
    return written


def _census_shares(census: "list[list[object]]", wanted: int) -> "list[int]":
    """How many of ``wanted`` cells each spelling of a census takes: its share, the largest remainders rounded up."""
    total = sum([int(f"{count}") for _spelling, count in census])
    shares = [(int(f"{count}") * wanted) // total for _spelling, count in census]
    order = sorted((-((int(f"{census[at][1]}") * wanted) % total), at) for at in range(len(census)))
    for _remainder, at in order[:wanted - sum(shares)]:
        shares[at] = shares[at] + 1
    return shares


def _census_may_hold_a_remark(census: "list[list[object]]") -> bool:
    """Whether the census of a record written before `TEXTS_ASIDE` holds a text in another form than half its cells
    wear: whoever holds it, nobody counted the people, so none of it is dealt."""
    worn: "dict[str, int]" = {}
    total = 0
    for spelling, count in census:
        form = typed_form(f"{spelling}")
        worn[form] = (worn[form] if form in worn else 0) + int(f"{count}")
        total = total + int(f"{count}")
    for spelling, _count in census:
        cell = f"{spelling}"
        if worn[typed_form(cell)] * _OWN_FORM_PART < total and _may_be_a_remark(cell):
            return True
    return False


def _sort_value(text: str) -> float:
    """A cell's number for the census's order: the whole cell read as a number, else its first number; past every
    number where it holds none."""
    whole = parsing.parse_number(text)
    if whole is not None:
        return whole
    for kind, written in word_tokens(text):
        if kind == "n":
            return _number_value(written)
    return 1e300


# -- numbers too large or too small for a double (lane CAT-D) ---------------------------------------------------
#
# WHY. A column most of whose numbers a double cannot hold (an instrument's `8.732E+300`) is published as no statistic
# and no value (`numeric_unrepresentable`), so the description's twin wrote made-up numbers in no real form
# (`0000004137`, `005745e400`): code that reads the column's mantissa and exponent, or counts how many pass a double's
# range, found nothing it could read. The record keeps the column's one scientific form and how its sizes spread --
# each size an exact whole number (`_magnitude_key`: its power of ten and its first figures), so no step rounds on one
# computer otherwise than on another -- and the twin writes each value in that form, drawn from that spread.

# The figures of a mantissa a size is read to (`_magnitude_key`), whatever the form writes.
MAGNITUDE_FIGURES = 6


def _magnitude_parts(text: str) -> "tuple[str, str, str, str, str, str] | None":
    """A cell read as a number in scientific form: (its sign, the mantissa's figures before the point, after it, the
    exponent's letter, the exponent's sign as written, its figures), or None for any other cell. `-8.732E+300` is
    ('-', '8', '732', 'E', '+', '300')."""
    sign = text[:1] if text[:1] in ("-", "+") else ""
    body = text[len(sign):]
    letter_at = -1
    for at in range(len(body)):
        if body[at:at + 1] in ("e", "E"):
            letter_at = at
            break
    if letter_at <= 0:
        return None
    mantissa = body[:letter_at]
    exponent = body[letter_at + 1:]
    exponent_sign = exponent[:1] if exponent[:1] in ("-", "+") else ""
    figures = exponent[len(exponent_sign):]
    if not figures or [character for character in figures if not _is_digit(character)]:
        return None
    point = -1
    for at in range(len(mantissa)):
        if mantissa[at:at + 1] == ".":
            point = at
            break
    whole = mantissa if point < 0 else mantissa[:point]
    part = "" if point < 0 else mantissa[point + 1:]
    if not whole or [character for character in whole + part if not _is_digit(character)]:
        return None
    return sign, whole, part, body[letter_at:letter_at + 1], exponent_sign, figures


# The least mantissa of `MAGNITUDE_FIGURES` figures, and how many there are.
_MAGNITUDE_LEAST = 100000
_MAGNITUDE_SPAN = 900000


def _magnitude_key(parts: "tuple[str, str, str, str, str, str]") -> "int | None":
    """A scientific number's size as one exact whole number, larger for a larger size: its power of ten times
    `_MAGNITUDE_SPAN` plus its first `MAGNITUDE_FIGURES` figures less `_MAGNITUDE_LEAST` (the sizes are then one
    unbroken run of whole numbers); None for a mantissa of nought."""
    _sign, whole, part, _letter, exponent_sign, figures = parts
    digits = whole + part
    lead = 0
    while lead < len(digits) and digits[lead:lead + 1] == "0":
        lead = lead + 1
    if lead == len(digits):
        return None
    exponent = int(figures) * (-1 if exponent_sign == "-" else 1)
    order = exponent - len(part) + len(digits) - lead - 1
    first = (digits[lead:] + "0" * MAGNITUDE_FIGURES)[:MAGNITUDE_FIGURES]
    return order * _MAGNITUDE_SPAN + int(first) - _MAGNITUDE_LEAST


def _number_read(text: str) -> "float | None":
    """A cell's number as a double reads it (correctly rounded on every computer; a number past its range reads as an
    infinity or as nought), or None for no number."""
    trimmed = parsing.trimmed(text)
    if not trimmed:
        return None
    try:
        return float(trimmed)
    except ValueError:
        return None


def _held_by_a_double(text: str) -> bool:
    """Whether a double holds a cell's number: it reads as a finite number, and as nought only where it is nought."""
    value = _number_read(text)
    if value is None or value - value != 0.0:
        return False
    parts = _magnitude_parts(parsing.trimmed(text))
    return value != 0.0 or parts is None or _magnitude_key(parts) is None


def _magnitude_entry(cells: "list[str]", keep: "list[str]") -> "dict[str, object] | None":
    """A column of numbers past a double's range: its commonest scientific form (held by half its present cells or
    more), and the spread of its sizes (`_magnitude_key`) -- of those a double holds and of those it does not, each on
    at most `GRID` of its own sizes from its least to its greatest -- or None for a column of no one form, of a form
    the writer cannot write (more than `MAGNITUDE_FIGURES` figures, a minus-signed exponent), or holding a number too
    small for a double."""
    kept_spellings = set(keep) | {""}
    forms: "dict[tuple[int, int, str, str, int], int]" = {}
    held: "list[int]" = []
    past: "list[int]" = []
    present = 0
    # ...and a filter of every real value read as one (`parsing.merged_key`), so no twin value is a real one written
    # alike (the five checks read such a column as identifiers: 2,070 of the zoo's twin cells had met a real value).
    real = _filter_new(len(cells))
    for cell in cells:
        text = _text(cell)
        if text in kept_spellings or not parsing.trimmed(text):
            continue
        present = present + 1
        _filter_add(real, parsing.merged_key(text))
        parts = _magnitude_parts(text)
        key = _magnitude_key(parts) if parts is not None else None
        if parts is None or key is None:
            continue
        # ...and its size read as one number, its sign beside it (`_size_reading`), so no twin value is a real one
        # written another way (`1001e307` and `1.001E+310`; release 39's outside review, item 8).
        _filter_add(real, _size_reading(parts[0], key))
        form = (len(parts[1]), len(parts[2]), parts[3], parts[4], len(parts[5]))
        forms[form] = (forms[form] if form in forms else 0) + 1
        if _held_by_a_double(text):
            held += [key]
        elif _number_read(text) == 0.0:
            # ...a number too SMALL for a double (it reads as nought) is no size past its range: such a column is left
            # as the description's twin wrote it (release 39's outside review, item 5: `1.000E-400` was written
            # `1.001E+400`).
            return None
        else:
            past += [key]
    if not forms or present == 0:
        return None
    ranked = sorted((-forms[form], form) for form in forms)
    count, form = -ranked[0][0], ranked[0][1]
    if count * 2 < present:
        return None
    # ...and a form the writer can write (`_magnitude_written`): at most `MAGNITUDE_FIGURES` figures, an exponent written
    # without a minus sign (release 39's outside review, item 3: `1.234E-400` and `1.234567E+400` made an entry the
    # writer refused as damaged).
    if form[0] < 1 or form[0] + form[1] > MAGNITUDE_FIGURES or form[3] not in ("", "+"):
        return None
    return {
        "mode": MODE_MAGNITUDE, "keep": _joined(sorted(kept_spellings), _SEP),
        "form": [form[0], form[1], form[2], form[3], form[4]],
        "held": _key_grid(held), "past": _key_grid(past), "real": _filter_written(real),
    }


def _size_reading(sign: str, key: int) -> str:
    """A scientific number's size (`_magnitude_key`) with its sign, as the magnitudes' filter holds it: a text no merged
    key writes (it opens with a nought character), the same for every spelling of one number to six figures."""
    return "\x00" + ("-" if sign == "-" else "") + f"{key}"


def _key_grid(keys: "list[int]") -> "list[int]":
    """At most `GRID` of a list's whole numbers, evenly by rank from its least to its greatest ([] for none)."""
    if not keys:
        return []
    ordered = sorted(keys)
    if len(ordered) <= GRID:
        return ordered
    return [ordered[(place * (len(ordered) - 1)) // (GRID - 1)] for place in range(GRID)]


def _magnitude_grid(entry: "dict[str, object]", name: str) -> "list[int]":
    found = entry[name] if name in entry else None
    if not isinstance(found, list):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    out: "list[int]" = []
    for point in found:
        if isinstance(point, bool) or not isinstance(point, int):
            raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
        out += [point]
    return out


def _magnitude_written(entry: "dict[str, object]", cells: "list[str]", name: str, seed: int) -> "list[str] | None":
    """Each different value of the description's twin written again as one new number in the column's real form.

    A value the description's twin wrote past a double's range is drawn
    from the real sizes past it, any other from the real sizes a double
    holds (so how many numbers the format cannot hold, a count the
    description publishes, stands): a step between two of the spread's
    points, each step alike, and a size inside it, never past the ends.
    Its sign is the old value's, the mantissa written with the form's
    figures and the exponent with its letter, its sign and at least its
    figures. A value whose old one was a whole number keeps an exponent of
    at least the mantissa's decimals (a whole number again). Each new value
    is none written before, so how many different values the column holds
    and how many rows hold each stand, and none the record's filter of the
    real values may hold, read as one (`parsing.merged_key`) or as its size
    with its sign (`_size_reading`), so no twin value is a real one written
    alike or another way. A value no draw can write in `TRIES` draws, and a
    value too small for a double, keeps its old spelling. Every step is
    whole-number arithmetic.
    Determinism: a function of the entry, the cells, the name and the seed."""
    form = entry["form"] if "form" in entry else None
    if not isinstance(form, list) or len(form) != 5:
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    before, after, letter, exponent_sign, width = (int(f"{form[0]}"), int(f"{form[1]}"), f"{form[2]}", f"{form[3]}",
                                                   int(f"{form[4]}"))
    if before < 1 or before + after > MAGNITUDE_FIGURES or letter not in ("e", "E") or exponent_sign not in ("", "+"):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    grids = {True: _magnitude_grid(entry, "held"), False: _magnitude_grid(entry, "past")}
    real = entry["real"] if "real" in entry else None
    keep = _spellings_of(entry["keep"])
    state = _stream(seed, name, "magnitude")
    counts: "dict[str, int]" = {}
    for cell in cells:
        text = _text(cell)
        if text in keep or not parsing.trimmed(text):
            continue
        counts[text] = (counts[text] if text in counts else 0) + 1
    if not counts:
        return None
    written: "set[str]" = set(keep)
    renamed: "dict[str, str]" = {}
    for _count, cell in sorted((-counts[cell], cell) for cell in counts):
        held_here = _held_by_a_double(cell)
        value = _number_read(cell)
        # ...a value too small for a double (it reads as nought) keeps its spelling: no size of the spread stands for
        # it (release 39's outside review, item 5).
        if not held_here and value is not None and value - value == 0.0:
            continue
        whole = value is not None and (value - value != 0.0 or value == float(int(value)))
        grid = grids[held_here]
        if not grid:
            continue
        sign = "-" if parsing.trimmed(cell)[:1] == "-" else ""
        for _attempt in range(TRIES):
            key = grid[0]
            if len(grid) > 1:
                step = _below(state, len(grid) - 1)
                key = grid[step] + _below(state, grid[step + 1] - grid[step] + 1)
            text, exponent = _key_written(key, before, after, letter, exponent_sign, width)
            # ...each new value none written before WITH its sign (release 39's outside review, item 6: two negative
            # values had both become `-1.001E+310`), and none the filter may hold as written or as its size.
            if sign + text in written or (whole and exponent < after) or _held_by_a_double(sign + text) != held_here:
                continue
            if real is not None and _filter_holds(real, parsing.merged_key(sign + text)):
                continue
            new_parts = _magnitude_parts(sign + text)
            new_key = _magnitude_key(new_parts) if new_parts is not None else None
            if real is not None and new_key is not None and _filter_holds(real, _size_reading(sign, new_key)):
                continue
            renamed[cell] = sign + text
            written |= {sign + text}
            break
    if not renamed:
        return None
    return [renamed[_text(cell)] if _text(cell) in renamed else cell for cell in cells]


def _key_written(key: int, before: int, after: int, letter: str, exponent_sign: str, width: int) -> "tuple[str, int]":
    """A size (`_magnitude_key`) written in a scientific form -- ``before`` figures before the point, ``after`` after it,
    the exponent's letter, a sign where the form writes one, at least ``width`` figures -- and its exponent."""
    order = key // _MAGNITUDE_SPAN
    first = f"{key % _MAGNITUDE_SPAN + _MAGNITUDE_LEAST}"[:before + after]
    exponent = order - (before - 1)
    mantissa = first[:before] + ("." + first[before:] if after else "")
    marked = "-" if exponent < 0 else exponent_sign
    return f"{mantissa}{letter}{marked}{abs(exponent):0{width}d}", exponent


# ONE SPELLING A PERSON (lane FIXH1). A column the relations zone draws one value a person (a stay's admission
# weight, read a stay of the patient at a time) was dealt its census row by row, each tie by its row: a person's
# rows, holding one drawn value, took the spellings of the places they fell on, and a block of the census ending
# among them split the person -- on an invented table of orders of stays, the stay's weight one value a stay on 0.29
# of the stays (real 1.0). Where the caller names each row's person, each person takes the one spelling at the middle
# of the block of the census its rows cover (as `inside_relations._persons_valued` deals a number), the persons in
# the order of their value; the counts of the census then stand as nearly as one spelling a person allows. With
# `CENSUS_ONE_A_PERSON` off, row by row as before.
CENSUS_ONE_A_PERSON = True


def _census_dealt(entry: "dict[str, object]", cells: "list[str]",
                  persons: "list[int] | None" = None) -> "list[str] | None":
    """The twin's value cells dealt the real census in order: the least value the least spelling, so their order stands.

    The description's twin's cells of a measurement column are sorted by
    their number (each tie by its row), the real census is spread over as
    many cells as they are (each spelling its share, the largest
    remainders rounded up, in the census's order), and each cell takes the
    spelling of its place: the column then writes the real column's own
    spellings at the real column's own counts, and a row that held a
    larger number than another never holds a smaller one (the relations the inside record
    drew between columns stand). Blank cells and the kept spellings (the
    missing ones) stay where they are. ``persons`` (each row's person,
    `CENSUS_ONE_A_PERSON`): one spelling a person, at the middle of the
    block its rows cover.
    """
    keep = _spellings_of(entry["keep"])
    census = typing.cast("list[list[object]]", entry["census"])
    places = [row for row in range(len(cells)) if _text(cells[row]) not in keep and parsing.trimmed(cells[row])]
    if not places or not census:
        return None
    if TEXTS_ASIDE not in entry and _census_may_hold_a_remark(census):
        return None
    shares = _census_shares(census, len(places))
    dealt: "list[str]" = []
    for at in range(len(census)):
        dealt += [f"{census[at][0]}"] * shares[at]
    written = [cell for cell in cells]
    if persons is not None and CENSUS_ONE_A_PERSON and len(persons) == len(cells):
        rows_of: "dict[int, list[int]]" = {}
        for row in places:
            if persons[row] in rows_of:
                rows_of[persons[row]] += [row]
            else:
                rows_of[persons[row]] = [row]
        taken = 0
        for _value, _first, owner in sorted((_sort_value(cells[rows_of[each][0]]), rows_of[each][0], each)
                                            for each in rows_of):
            size = len(rows_of[owner])
            spelling = dealt[min(len(dealt) - 1, taken + (size - 1) // 2)]
            for row in rows_of[owner]:
                written[row] = spelling
            taken += size
        return written
    ranked = sorted((_sort_value(cells[row]), row) for row in places)
    for place in range(len(ranked)):
        written[ranked[place][1]] = dealt[place]
    return written


def _openings(cells: "list[str]", values: "list[int]") -> "dict[str, str]":
    """For each width of a run of `OPENING_RUN` figures or more, the figures that open some real run of it (every row)."""
    found: "dict[str, set[str]]" = {}
    for row in values:
        cell = cells[row]
        run = 0
        for at in range(len(cell) + 1):
            if at < len(cell) and _is_digit(cell[at]):
                run = run + 1
                continue
            if run >= OPENING_RUN:
                width = f"{run}"
                if width not in found:
                    found[width] = set()
                found[width] |= {cell[at - run]}
            run = 0
    return {width: _joined(sorted(found[width]), "") for width in found}


def _identifier_facts(entry: "dict[str, object]", cells: "list[str]", values: "list[int]", style: str,
                      kept: "set[str]", floor: int, persons: "list[int] | None", layout: bool = False,
                      guard: bool = False, zip_shaped: bool = False) -> None:
    """Each key template's places, census of short runs, check rules and the mark that keeps it off the real.

    With ``layout`` (a column of record numbers, lane CAT-C), also the
    filter of every real key (`entry["filter"]`, each present cell read
    every way it is one key, `key_readings`), and each template's
    characters place by place over every row (`template["spread"]`) with
    how many different keys wear it (`template["distinct"]`, counted off
    the filter as it is filled), so the twin writes a key in its real
    layout with a number no real key holds (`_layout_drawn`). With
    ``guard`` alone (a column of record numbers kept off its real layout),
    the filter only, as `entry["guard"]`: the column is written as before,
    and the zone's other columns written in their layout keep off its real
    keys too (`_zone_filters`). Either way, where a template holds a run
    another key may be read in (`_runs_exposed`: a ZIP+4 code's five
    figures, with its hyphen or without, a list's member, a device's lot,
    figures inside an encoded run), the filter also keeps, as its `runs`,
    a filter of every run (`run_readings`) of every present cell, sized
    for the runs it holds, with the widths of its runs of letters and
    figures (`widths`), so no key the twin writes holds a real one inside
    it (lane HIPAAFIX-2; Codex's review of release 40i, items 1 to 3);
    where no template does, `runs` is null; where the runs pass
    `RUNS_MOST`, or the nine-figure runs open with more than `HEADS_MOST`
    ZIP codes, it is `RUNS_WITHHELD` and the column keeps the
    description's own cells.
    """
    templates = typing.cast("dict[str, dict[str, object]]", entry["templates"])
    # The real values of every row, read once, for each template's mark.
    openings: "dict[str, dict[int, set[str]]]" = {}
    firsts: "dict[str, set[int]]" = {}
    # ...and every key of figures alone, read as a number, for a template no opening figure keeps off the real.
    numbers: "set[int]" = set()
    # ...and, for a column of record numbers, the filter of its real keys and each template's places over every row.
    found_filter = _filter_new(len(values)) if layout or guard else None
    # ...AND THE FILTER OF ITS REAL RUNS (lane HIPAAFIX-2): where a template holds a run another key may be read in
    # (`_runs_exposed`), every present cell's runs, whatever template it wears, so a ZIP+4 code's five figures keep off
    # a ZIP code the column writes alone too (`_runs_kept`: read off every cell, the filter sized for them).
    exposed = False
    # ...and whether an earlier record's reading (`_kept_as_described`, every nine-figure run a ZIP+4 code) would call
    # it exposed: such a column says it was read (`runs` null), so its keys are written in their layout.
    read_as_earlier = False
    for key in templates:
        exposed = exposed or _runs_exposed(key, zip_shaped)
        read_as_earlier = read_as_earlier or _runs_exposed(key)
    runs_kept = _runs_kept(cells, values, exposed, zip_shaped) if found_filter is not None else None
    found_runs = _filter_new(runs_kept[0]) if runs_kept is not None and runs_kept[0] > 0 else None
    spread: "dict[str, list[list[set[str]]]]" = {}
    distinct: "dict[str, int]" = {}
    for row in values:
        cell = cells[row]
        fresh = False
        if found_filter is not None:
            readings = key_readings(cell)
            for reading in readings:
                fresh = _filter_add(found_filter, reading) or fresh
        if found_runs is not None:
            for reading in run_readings(cell, zip_shaped):
                _filter_add(found_runs, reading)
        if _holds_a_mark(cell):
            continue
        if cell and parsing.is_digit_text(cell):
            # ...read as a number at any width: a real `000201` is the number 201 (the outside review of release 37,
            # item 4: a key held only at six figures or more was left out, so a made-up `201` equalled it as read).
            lead = 0
            while lead < len(cell) - 1 and cell[lead:lead + 1] == "0":
                lead = lead + 1
            if len(cell) - lead <= ABSENT_KEY_WIDTH:
                numbers |= {int(cell[lead:])}
        key, slots = _run_key(run_tokens(cell, style), kept)
        if key not in templates:
            continue
        if key not in openings:
            openings[key] = {}
            firsts[key] = set()
        seen = openings[key]
        for place in range(len(slots)):
            kind, written = slots[place]
            if place not in seen:
                seen[place] = set()
            seen[place] |= {written[:1]}
            # ...and, for a template that may be an IPv4 address (four short runs of figures), its first numbers.
            if place == 0 and kind == "d" and len(slots) == 4 and len(written) <= 3:
                firsts[key] |= {int(written)}
        if layout:
            if key not in spread:
                spread[key] = [[set() for _spot in range(len(slot[1]))] for slot in slots]
                distinct[key] = 0
            places = spread[key]
            for place in range(len(slots)):
                written = slots[place][1]
                for spot in range(min(len(written), len(places[place]))):
                    places[place][spot] |= {written[spot]}
            distinct[key] = distinct[key] + (1 if fresh else 0)
    for key in templates:
        template = templates[key]
        learned = typing.cast("list[dict[str, object]]", template["slots"])
        template["slots"] = [{"k": "r", "class": f"{each['k']}"} for each in learned]
    for key in templates:
        _key_template(templates[key], key, cells, values, style, kept, floor, persons,
                      openings[key] if key in openings else {}, firsts[key] if key in firsts else set(), numbers)
    if found_filter is not None and not layout:
        entry["guard"] = _filter_written(found_filter)
    elif found_filter is not None:
        entry["filter"] = _filter_written(found_filter)
        for key in templates:
            if key in spread:
                templates[key]["spread"] = [[_joined(sorted(spot), "") for spot in place] for place in spread[key]]
                templates[key]["distinct"] = distinct[key]
    if runs_kept is not None and (exposed or read_as_earlier):
        # ...kept only where a template is exposed: a column whose templates hold no such run keeps the record's bytes
        # it had (an earlier record reads alike, `_kept_as_described`); null where no cell held a run after all, or
        # where only an earlier record's reading would have read one (nine-figure record numbers no ZIP question holds).
        held = typing.cast("dict[str, object]", entry["filter"] if layout else entry["guard"])
        if found_runs is not None:
            written_runs = _filter_written(found_runs)
            written_runs["widths"] = runs_kept[1]
            if zip_shaped:
                written_runs["zip"] = True
            held["runs"] = written_runs
        else:
            held["runs"] = None if runs_kept[0] == 0 else RUNS_WITHHELD


def _runs_kept(cells: "list[str]", values: "list[int]", exposed: bool,
               zip_shaped: bool = False) -> "tuple[int, list[int]]":
    """What a record-number column's filter of real runs is to hold, read off every present cell (Codex's review of
    release 40i, items 1 and 3): how many different runs (`run_readings`) its cells hold -- 0 where no template is
    ``exposed`` or no cell holds one, the filter then needing none -- and the widths of its runs of letters and figures
    (`_lettered_runs`) of `OPENING_RUN` characters or more. -1 where the runs pass `RUNS_MOST` or the nine-figure runs
    open with more than `HEADS_MOST` different ZIP codes: no filter could keep the twin off them at its rate. Linear in
    the cells; the different runs are counted in a set no larger than `RUNS_MOST` and one more."""
    if not exposed:
        return 0, []
    different: "set[str]" = set()
    heads: "set[str]" = set()
    widths: "set[int]" = set()
    for row in values:
        cell = cells[row]
        readings = run_readings(cell, zip_shaped)
        if not readings:
            continue
        for reading in readings:
            if len(different) <= RUNS_MOST:
                different |= {reading}
        for run in _lettered_runs(cell):
            if len(run) >= OPENING_RUN:
                widths |= {len(run)}
        at = 0
        while at < len(cell):
            if not _is_digit(cell[at:at + 1]):
                at = at + 1
                continue
            end = at
            while end < len(cell) and _is_digit(cell[end:end + 1]):
                end = end + 1
            if zip_shaped and end - at == ZIP_PLUS_FOUR_FIGURES and len(heads) <= HEADS_MOST:
                heads |= {cell[at:at + ZIP_FIGURES]}
            at = end
    if not different:
        return 0, []
    if len(different) > RUNS_MOST or len(heads) > HEADS_MOST:
        return -1, []
    return len(different), sorted(widths)


def _class_alphabet(kind: str) -> str:
    if kind == "d":
        return _DIGITS
    if kind == "b":
        return _BASE64
    return ""


def _key_template(template: "dict[str, object]", key: str, cells: "list[str]", values: "list[int]", style: str,
                  kept: "set[str]", floor: int, persons: "list[int] | None", openings: "dict[int, set[str]]",
                  firsts: "set[int]", numbers: "set[int] | None" = None) -> None:
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    # Each place's characters and each short run's census, from the rows read.
    sample: "list[list[tuple[str, str]]]" = []
    who: "list[int]" = []
    for row in _rows_read(len(values)):
        cell = cells[values[row]]
        if _holds_a_mark(cell):
            continue
        found, runs = _run_key(run_tokens(cell, style), kept)
        if found == key:
            sample += [runs]
            who += [persons[values[row]] if persons is not None and values[row] < len(persons) else values[row]]
            if len(sample) >= SLOT_SAMPLE:
                break
    if not sample:
        return
    for place in range(len(slots)):
        kind = sample[0][place][0]
        width = len(sample[0][place][1])
        places: "list[set[str]]" = [set() for _at in range(width)]
        census: "dict[str, int]" = {}
        people: "dict[str, list[int]]" = {}
        for at in range(len(sample)):
            written = sample[at][place][1]
            for spot in range(min(width, len(written))):
                places[spot] = places[spot] | {written[spot]}
            census[written] = (census[written] if written in census else 0) + 1
            _people_add(people, written, who[at], floor)
        slot: "dict[str, object]" = {"k": "r", "class": kind, "width": width,
                                     "places": [_joined(sorted(each), "") for each in places]}
        if (kind == "d" and width <= RUN_CENSUS_WIDTH and len(census) <= RUN_CENSUS_CAP
                and all(len(people[each]) >= floor for each in census)):
            slot["census"] = [[each, census[each]] for each in sorted(census)]
        slots[place] = slot
    template["slots"] = slots
    digits_all = [_joined_digits(runs) for runs in sample]
    template["luhn"] = len(sample) >= 200 and all(len(each) >= 6 and _luhn_ok(each) for each in digits_all)
    figures = [place for place in range(len(slots)) if sample[0][place][0] == "d"]
    ipv4 = (len(slots) == 4 and len(figures) == 4 and sum(1 for part in _parts_of(key) if part == _LIT + ".") == 3
            and all(int(runs[place][1]) <= 255 for runs in sample for place in range(4)))
    template["ipv4"] = ipv4
    if ipv4:
        template["ranges"] = [[min(int(runs[place][1]) for runs in sample), max(int(runs[place][1]) for runs in sample)]
                              for place in range(4)]
    # THE MARK: the first run of figures no census draws whose first figure leaves a value no real cell opens it with.
    mark: "list[object]" = []
    if ipv4:
        width = len(sample[0][0][1])
        low = 10 ** (width - 1) if width > 1 else 1
        high = min(10 ** width - 1, 223)
        free = [value for value in range(low, high + 1) if value not in firsts]
        if free:
            mark = [0, -1, [f"{value}" for value in free]]
    else:
        last_figure = -1
        if template["luhn"]:
            for place in range(len(slots)):
                if sample[0][place][0] == "d":
                    last_figure = place
        for place in range(len(slots)):
            slot = slots[place]
            kind = f"{slot['class']}"
            if kind != "d" or "census" in slot:
                continue
            if place == last_figure and int(f"{slot['width']}") <= 1:
                continue
            opened = openings[place] if place in openings else set()
            free_figures = _joined([figure for figure in _DIGITS if figure not in opened], "")
            if free_figures:
                # ...a figure other than nought where one is free: a key opening with a nought only where every other
                # opening figure is a real key's.
                others = [figure for figure in free_figures if figure != "0"]
                # ...AND NEVER A NOUGHT WHERE THE KEY IS ITS FIGURES ALONE (lane LEDGER, HIPAA): `0456` is the real key
                # `456` written another way -- read as a number it IS that key -- so a key of figures alone whose every
                # other opening figure is a real key's has no mark here. Measured on the health data zoo's
                # `i2b2_facts` at 20,000 rows on the shipped route: the encounter numbers of two to four figures
                # opened with a nought, and 233 real encounter numbers (491 cells) stood in the twin as numbers.
                # FIGURES ALONE IS READ OFF THE WHOLE KEY (batch 4zy's landing, the outside review's item 2): a letter
                # the floor's people write is a literal part of the key, outside its slots, so `L` and six figures has
                # one slot too -- and `L012345` is no real key either way. Read by its slots alone, such a class lost
                # its mark, fell to the room rule and was written in another class's template (400 `K` keys of four
                # figures beside 19,600 `L` keys of six: no `L` key left in the twin).
                if not others and len(_parts_of(key)) == 1:
                    continue
                # ...NOR WHERE THE RUN STANDS AS A WORD OF ITS OWN (lane TEXTZONE): `0567 River Ave` is the real
                # address `567 River Ave` read as a number and a street, as `0456` is the key `456`.
                if not others and _standing_alone(key, place):
                    continue
                mark = [place, 0, others if others else ["0"]]
                break
    template["mark"] = mark
    template["room"] = _room_bits(slots, mark)
    # A KEY OF FIGURES ALONE WHOSE EVERY OPENING FIGURE IS A REAL KEY'S (lane TEXTZONE): no mark keeps it off the real,
    # and the room rule wrote every such key one template wider -- the encounter numbers of two to four figures of the
    # health data zoo's `i2b2_facts` all came out five figures wide (the published count of five-figure keys missed). Of
    # at most `ABSENT_KEY_WIDTH` figures, it is written at its own width as a number no real key of the column is,
    # read as a number at any width (`_absent_key`): the real keys' numbers are kept as a bitmap.
    if (not mark and numbers is not None and len(_parts_of(key)) == 1 and len(slots) == 1
            and f"{slots[0]['class']}" == "d" and "census" not in slots[0]
            and int(f"{slots[0]['width']}") <= ABSENT_KEY_WIDTH):
        width = int(f"{slots[0]['width']}")
        below = 10 ** width
        held = {number for number in numbers if number < below}
        if any(number not in held for number in range(10 ** (width - 1) if width > 1 else 0, below)):
            template["absent"] = {"0": _bitmap_of(held, below)}


def _standing_alone(key: str, place: int) -> bool:
    """Whether a key template's slot `place` stands as a word of its own: the cell's start or a space before it, and
    its end or a space after it (`12 Oak St`'s house number), so a nought before it reads as nothing."""
    parts = _parts_of(key)
    slot = -1
    for at in range(len(parts)):
        if parts[at][:1] == _LIT:
            continue
        slot = slot + 1
        if slot != place:
            continue
        before = parts[at - 1][1:] if at > 0 and parts[at - 1][:1] == _LIT else ""
        after = parts[at + 1][1:] if at + 1 < len(parts) and parts[at + 1][:1] == _LIT else ""
        opens = at == 0 or (before != "" and _is_space(before[len(before) - 1:]))
        closes = at == len(parts) - 1 or (after != "" and _is_space(after[:1]))
        return opens and closes
    return False


def _absent_key(writer: "_Writer", template: "dict[str, object]", width: int) -> str:
    """A key of figures alone `width` figures wide, opening with no nought (but a key of one figure), that no real key
    of the column is as a number (`_key_template`'s bitmap); '' where none is left."""
    bitmap = _absent_bitmap(template, 0)
    low = 10 ** (width - 1) if width > 1 else 0
    span = 10 ** width - low
    for _attempt in range(64):
        value = low + _below(writer.state, span)
        if not _in_bitmap(bitmap, value):
            return f"{value}"
    start = _below(writer.state, span)
    for step in range(span):
        value = low + (start + step) % span
        if not _in_bitmap(bitmap, value):
            return f"{value}"
    return ""


def _joined_digits(runs: "list[tuple[str, str]]") -> str:
    joined = ""
    for kind, written in runs:
        if kind == "d":
            joined = joined + written
    return joined


def _luhn_ok(figures: str) -> bool:
    total = 0
    for place in range(len(figures)):
        value = int(figures[len(figures) - 1 - place])
        if place % 2 == 1:
            value = value * 2
            if value > 9:
                value = value - 9
        total = total + value
    return total % 10 == 0


def _luhn_figure(figures: str) -> str:
    """The figure that makes `figures` + it pass the Luhn check."""
    for figure in _DIGITS:
        if _luhn_ok(figures + figure):
            return figure
    return "0"


def _room_bits(slots: "list[dict[str, object]]", mark: "list[object]") -> float:
    """The bits of room a key template's free places hold (the mark's place counted by its own choices)."""
    bits = 0.0
    for place in range(len(slots)):
        slot = slots[place]
        if "census" in slot:
            continue
        alphabets = typing.cast("list[str]", slot["places"]) if "places" in slot else []
        for spot in range(len(alphabets)):
            size = len(alphabets[spot])
            if mark and mark[0] == place and mark[1] == spot:
                size = len(typing.cast("list[str]", mark[2]))
            if size > 1:
                bits = bits + _log2(size)
    return bits


def _log2(value: int) -> float:
    """The base-two logarithm of a whole number, near enough, by halving (no library float)."""
    bits = 0.0
    left = float(value)
    while left >= 2:
        left = left / 2
        bits = bits + 1.0
    return bits + (left - 1.0)


def zone_of(entries: "dict[str, dict[str, object]]") -> "dict[str, object]":
    """The text zone of a record: its version and each column's entry."""
    return {"version": VERSION, "columns": entries}


# -- reading the zone ------------------------------------------------------------------------------------


def _entries(zone: object) -> "dict[str, dict[str, object]]":
    if not isinstance(zone, dict) or "version" not in zone or zone["version"] != VERSION or "columns" not in zone:
        raise TextError("The inside record's text zone is of another version; the twin keeps the description's cells.")
    columns = zone["columns"]
    if not isinstance(columns, dict):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    return typing.cast("dict[str, dict[str, object]]", columns)


def columns_of(zone: object) -> "tuple[str, ...]":
    """The columns the zone writes, in name order. Raises `TextError` for a zone of another version."""
    return tuple(sorted(_entries(zone)))


def mode_of(zone: object, name: str) -> str:
    """The mode the zone writes a column in ('' where it names none). Raises `TextError` for a zone of another version."""
    entries = _entries(zone)
    if name not in entries:
        return ""
    entry = entries[name]
    return f"{entry['mode']}" if isinstance(entry, dict) and "mode" in entry else ""


def dealt_as_joined(zone: object, name: str) -> bool:
    """Whether the census the zone deals a column is the column's as its description joins it (`CENSUS_JOINED`)."""
    entries = _entries(zone)
    entry = entries[name] if name in entries else None
    return dealt_in_order(zone, name) and isinstance(entry, dict) and CENSUS_JOINED in entry


def dealt_in_order(zone: object, name: str) -> bool:
    """Whether the zone deals a column's real census in the order its cells stand (`MODE_CENSUS`), so a column the
    relations zone drew may be written by it. Raises `TextError` for a zone of another version."""
    entries = _entries(zone)
    if name not in entries:
        return False
    entry = entries[name]
    return isinstance(entry, dict) and "mode" in entry and entry["mode"] == MODE_CENSUS


def held_of(zone: object) -> "set[str]":
    """The columns whose dates in disguise the description held and the zone fills (`MODE_HELD`)."""
    found: "set[str]" = set()
    try:
        entries = _entries(zone)
    except TextError:
        return found
    for name in entries:
        entry = entries[name]
        if isinstance(entry, dict) and "mode" in entry and entry["mode"] == MODE_HELD:
            found |= {name}
    return found


# -- writing a column ------------------------------------------------------------------------------------


@dataclasses.dataclass
class _Writer:
    """One column's draws: its entry, its stream, the values written so far and what each must keep."""

    entry: "dict[str, object]"
    state: "list[int]"
    style: str
    mode: str
    kept: "set[str]"
    keep: "set[str]"
    templates: "dict[str, dict[str, object]]"
    keys: "list[str]"
    parts: "dict[str, list[str]]"
    openings: "dict[str, str]"
    loose: "dict[str, set[int]]"
    written: "set[str]"
    folded: "set[str]"
    chain: "dict[str, tuple[list[str], list[int], list[str], list[int]]]"
    # A person's detail column (`MODE_DETAIL`): its made-up words by length, and each template's plan of lengths.
    neutral: "dict[int, list[str]]" = dataclasses.field(default_factory=dict)
    plans: "dict[str, object]" = dataclasses.field(default_factory=dict)
    # ...and the real column's runs of letters at the lengths no made-up word is left at (`_runs_at_lengths`).
    taken: "set[str]" = dataclasses.field(default_factory=set)
    # A column of record numbers written in its real layout (lane CAT-C): the filters of every record-number column of
    # the zone, which no key it writes may read as present in; the merged keys held so far (no two twin keys one
    # person); and how many keys each template is to write.
    filters: "list[dict[str, object]]" = dataclasses.field(default_factory=list)
    merged: "set[str]" = dataclasses.field(default_factory=set)
    needed: "dict[str, int]" = dataclasses.field(default_factory=dict)
    # ...and what its description fixes in every value (`write_column`'s ``fixed``, `_fixed_into`), which a value drawn
    # again in its own form keeps (`_drawn_in_its_form`, lane K of release 40m2): each scope's published opening, the
    # column's layout convention, whether every value is a whole number, and, read once, the openings and their lengths
    # as sets.
    prefixes: "dict[str, str]" = dataclasses.field(default_factory=dict)
    convention: str = parsing.LAYOUT_PLAIN
    whole_numbers: bool = False
    openings_published: "set[str]" = dataclasses.field(default_factory=set)
    opening_lengths: "set[int]" = dataclasses.field(default_factory=set)
    # ...and what a made-up text's numbers said when they were asked for the numbers few people have (`_tells_of_few`).
    told: "dict[str, int]" = dataclasses.field(default_factory=dict)
    asked: "dict[str, bool]" = dataclasses.field(default_factory=dict)
    # ...and, once they are read, the words of its chain that stand apart, with how often each and those before it do
    # (`WORDS_APART`), each kept word's place among them (`_places_of_words`), and the words that wait for a place
    # (`_word_to_stand`), the one refused longest ago first, each with how many words were `asked_for` when it was.
    apart: "list[tuple[str, int]]" = dataclasses.field(default_factory=list)
    places: "dict[str, int]" = dataclasses.field(default_factory=dict)
    waiting: "list[tuple[str, int]]" = dataclasses.field(default_factory=list)
    asked_for: int = 0


def _writer_of(entry: "dict[str, object]", state: "list[int]",
               filters: "list[dict[str, object]] | None" = None) -> _Writer:
    """A column's writer, read off its entry (and, for a column of record numbers, the zone's filters)."""
    templates = typing.cast("dict[str, dict[str, object]]", entry["templates"])
    laid = bool(filters) and f"{entry['mode']}" == MODE_IDENTIFIER
    # ...a template a column of record numbers is written in by its layout keeps no run of letters a name could be.
    keys = sorted(key for key in templates if (_off_the_real(f"{entry['style']}", templates[key])
                                               or (laid and "spread" in templates[key]))
                  and (not laid or _laid_literals(key)))
    parts = {key: _parts_of(key) for key in keys}
    writer = _Writer(
        entry=entry, state=state, style=f"{entry['style']}", mode=f"{entry['mode']}",
        kept=_spellings_of(entry["kept"]), keep=_spellings_of(entry["keep"]),
        templates=templates, keys=keys, parts=parts,
        openings=typing.cast("dict[str, str]", entry["openings"]) if "openings" in entry else {},
        loose={key: _loose_numbers(parts[key]) for key in keys}, written=set(), folded=set(), chain={},
    )
    if laid and filters is not None:
        writer.filters = filters
    if writer.mode == MODE_DETAIL and writer.style == "words":
        # ...A PERSON'S DETAIL IS WRITTEN ONLY IN A TEMPLATE THAT CAN KEEP IT OFF EVERY REAL CELL (`_detail_plan`).
        words = entry["neutral"] if "neutral" in entry else []
        for word in typing.cast("list[str]", words if isinstance(words, list) else []):
            text = f"{word}"
            writer.neutral[len(text)] = (writer.neutral[len(text)] if len(text) in writer.neutral else []) + [text]
        writer.taken = _spellings_of(entry["real_runs"]) - {""} if "real_runs" in entry else set()
        writer.keys = [key for key in keys if _detail_plan(writer, key) is not None]
    return writer


def _spellings_of(joined: object) -> "set[str]":
    """The spellings an entry keeps, written as one text (its size is the description's, not the table's)."""
    if not isinstance(joined, str):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    return set(joined.split(_SEP))


def _off_the_real(style: str, template: "dict[str, object]") -> bool:
    """Whether a key template's values are kept off every real one: by its mark, or by `ENTROPY_BITS` bits of room."""
    if style == "words":
        return True
    mark = template["mark"] if "mark" in template else []
    room = template["room"] if "room" in template else 0
    return bool(mark) or "absent" in template or (isinstance(room, (int, float)) and room >= ENTROPY_BITS)


def _parts_of(key: str) -> "list[str]":
    if not isinstance(key, str):
        raise TypeError("internal check: a template's key is text")
    return key.split(_SEP)


def _loose_numbers(parts: "list[str]") -> "set[int]":
    """The numbers of a template drawn each alone: whole numbers in a chain joined by single marks that may write an
    identifier or a date's figures (`555-0123`, `123-45-6789`, `10.0.0.1`, three or more by any of `-./:`); a pair
    joined by `/` or `:` (a pressure, a time) keeps the ranks of one real cell together."""
    loose: "set[int]" = set()
    ordinal = -1
    chain: "list[int]" = []
    joiner = ""
    gap = ""
    state = "none"
    for part in parts:
        head = part[:1]
        if head == _NUM:
            ordinal = ordinal + 1
            whole = part[1:3] == "0."
            if state == "mark" and whole and chain:
                if len(chain) == 1:
                    joiner = gap
                chain += [ordinal]
            else:
                loose |= _chain_loose(chain, joiner)
                chain = [ordinal] if whole else []
                joiner = ""
            state = "number"
        elif state == "number" and head == _LIT and len(part) == 2 and part[1:] in ("-", ".", "/", ":"):
            gap = part[1:]
            state = "mark"
        else:
            loose |= _chain_loose(chain, joiner)
            chain = []
            joiner = ""
            state = "none"
    return loose | _chain_loose(chain, joiner)


def _chain_loose(chain: "list[int]", joiner: str) -> "set[int]":
    """A chain's numbers where it may write an identifier's figures: three or more, or two joined by `-` or `.`."""
    if len(chain) >= 3 or (len(chain) == 2 and joiner in ("-", ".")):
        return set(chain)
    return set()


def _number_drawn(writer: _Writer, slot: "dict[str, object]", rank: float, wider: bool = True) -> str:
    """A number of the slot at a rank in (0, 1): a spelling of its census, or a value of its grid at its key."""
    key = f"{slot['key']}"
    if "census" in slot:
        census = typing.cast("list[list[object]]", slot["census"])
        total = 0
        for _each, count in census:
            total = total + int(f"{count}")
        point = rank * total
        running = 0
        for each, count in census:
            running = running + int(f"{count}")
            if point < running:
                return _off_the_few(writer, _opened_off(writer, f"{each}", wider))
        return _off_the_few(writer, _opened_off(writer, f"{census[len(census) - 1][0]}", wider))
    grid = typing.cast("list[float]", slot["grid"])
    position = rank * (len(grid) - 1)
    low = min(len(grid) - 2, int(position)) if len(grid) > 1 else 0
    if len(grid) == 1:
        value = grid[0]
    else:
        share = position - low
        value = grid[low] + (grid[low + 1] - grid[low]) * share
    written = _written_number(value, key, slot["plus"] is True)
    return _off_the_few(writer, _opened_off(writer, written, wider))


def _run_off(writer: _Writer, written: str) -> "bool | None":
    """Whether a number's run of `OPENING_RUN` figures or more opens with a figure no real run of its width opens with
    (None for a shorter run, or a width no real run has)."""
    if not isinstance(written, str):
        raise TypeError("internal check: a number is text")
    _sign, whole, _after = _number_parts(written)
    width = f"{len(whole)}"
    if len(whole) < OPENING_RUN or width not in writer.openings:
        return None
    return whole[:1] not in writer.openings[width]


def _opened_off(writer: _Writer, written: str, wider: bool = True) -> str:
    """A number whose run of `OPENING_RUN` figures or more opens with a figure no real run of its width opens with."""
    if not isinstance(written, str):
        raise TypeError("internal check: a number is text")
    sign, whole, after = _number_parts(written)
    width = f"{len(whole)}"
    if len(whole) < OPENING_RUN or width not in writer.openings:
        return written
    taken = writer.openings[width]
    if whole[:1] not in taken:
        return written
    free = [figure for figure in "987654321" if figure not in taken]
    if free:
        whole = free[_below(writer.state, len(free))] + whole[1:]
        return sign + whole + ("." + after if after else "")
    if not wider:
        return written
    # EVERY OPENING OF ITS WIDTH IS A REAL RUN'S: the run is written one figure wider, at an opening no real run of
    # that width takes (a record number inside a note is never a real one).
    width_wider = f"{len(whole) + 1}"
    taken_wider = writer.openings[width_wider] if width_wider in writer.openings else ""
    free_wider = [figure for figure in "987654321" if figure not in taken_wider]
    if not free_wider:
        return sign + "0" + whole + ("." + after if after else "")
    return sign + free_wider[_below(writer.state, len(free_wider))] + whole + ("." + after if after else "")


def _word_drawn(writer: _Writer, slot: "dict[str, object]") -> str:
    """A made-up word of the slot's lengths and case, never a kept word."""
    lengths = typing.cast("dict[str, int]", slot["lengths"])
    cases = typing.cast("dict[str, int]", slot["cases"])
    sizes = sorted(lengths)
    size = int(sizes[_weighted(writer.state, [int(f"{lengths[each]}") for each in sizes])])
    kinds = sorted(cases)
    case = kinds[_weighted(writer.state, [int(f"{cases[each]}") for each in kinds])]
    letters = f"{slot['letters']}" if "letters" in slot else ""
    pool = letters if letters and _uniform(writer.state) < 0.5 else ""
    for _attempt in range(TRIES):
        word = ""
        for place in range(size):
            if pool:
                word = word + pool[_below(writer.state, len(pool))]
                continue
            source = _UPPER if case == "upper" or (case == "title" and place == 0) else _LOWER
            word = word + source[_below(writer.state, len(source))]
        if word not in writer.kept and not _word_met(writer, word):
            return word
    return word


def _word_met(writer: _Writer, word: str) -> bool:
    """Whether a made-up word is a kept one in other capitals, or of `SHORT_WORDS` letters and one the real column holds
    (`WORDS_MET`), so that it is made up again: in a column whose pairs of words were counted (`PAIRS_OF_FEW`)."""
    chain = writer.entry["free"] if "free" in writer.entry else None
    if not isinstance(chain, dict) or WORDS_MET not in chain:
        return False
    if not writer.places:
        writer.places = _places_of_words(writer.kept)
    folded = parsing.folded(word)
    return folded in writer.places or (SHORT_WORDS[0] <= len(word) <= SHORT_WORDS[1]
                                       and _filter_holds(chain[WORDS_MET], folded))


def _date_drawn(writer: _Writer, calendar: "dict[str, object]") -> "tuple[str, str, str]":
    """A made-up date: a year, month and weekday by the template's counts, the day of the month made up."""
    cells = typing.cast("dict[str, int]", calendar["cells"])
    keys = sorted(cells)
    chosen = keys[_weighted(writer.state, [int(f"{cells[each]}") for each in keys])]
    pieces = _parts_dotted(chosen)
    year, month, weekday = int(pieces[0]), int(pieces[1]), int(pieces[2])
    days = [day for day in range(1, _days_in(year, month) + 1) if _weekday(year, month, day) == weekday]
    day = days[_below(writer.state, len(days))]
    months = typing.cast("dict[str, str]", calendar["months"])
    word = months[f"{month}"] if f"{month}" in months else months[sorted(months)[0]]
    written_day = f"{day}"
    if calendar["padded"] is True and day < 10:
        written_day = "0" + written_day
    return written_day, f"{word}", f"{year}"


def _parts_dotted(text: str) -> "list[str]":
    if not isinstance(text, str):
        raise TypeError("internal check: a key is text")
    return text.split(".")


def _ranks(writer: _Writer, template: "dict[str, object]", count: int) -> "list[float]":
    """A cell's numbers' ranks together: one real row's ranks, each moved by up to `BANDWIDTH` of its own ranks.

    The ranks of one cell's numbers keep their relation (a pressure's two
    readings, a waveform's shape) as a copula of the real cells, widened:
    each rank is moved evenly within the bandwidth and turned back at the
    ends, so no twin cell is a real cell's numbers copied, and the cells
    drawn are as varied as the real column's.
    """
    joint = typing.cast("list[list[int]]", template["joint"]) if "joint" in template else []
    if not joint or len(joint[0]) != count:
        return [_uniform(writer.state) for _place in range(count)]
    row = joint[_below(writer.state, len(joint))]
    ranks: "list[float]" = []
    for value in row:
        moved = value / RANK + (2.0 * _uniform(writer.state) - 1.0) * BANDWIDTH
        if moved < 0:
            moved = -moved
        if moved > 1:
            moved = 2.0 - moved
        ranks += [min(0.999999, max(0.000001, moved))]
    return ranks


def _cell_of(writer: _Writer, key: str) -> str:
    """One cell drawn in a template; drawn again while it is a whole remark with several numbers that few people hold
    (`_numbered_remarks`, plan P4-D773): `NUMBERED_TOGETHER` times with another real row's ranks, so its numbers keep
    their relation, then `NUMBERED_APART` times with each number apart. The last draw stands where a form has no other value."""
    text = _cell_once(writer, key, False)
    numbered = writer.entry["numbered"] if "numbered" in writer.entry else None
    if writer.style != "words" or not isinstance(numbered, dict):
        return text
    for attempt in range(NUMBERED_TOGETHER + NUMBERED_APART):
        if not _filter_holds(numbered, parsing.folded(text)):
            return text
        text = _cell_once(writer, key, attempt >= NUMBERED_TOGETHER)
    return text


def _cell_once(writer: _Writer, key: str, apart: bool) -> str:
    """One draw of a cell in a template (`_cell_of`); ``apart``, each number by itself and not by one real row's ranks."""
    template = writer.templates[key]
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    if writer.style != "words":
        return _key_drawn(writer, key, template, slots)
    numbered = [slot for slot in slots if slot["k"] == "n"]
    ranks = [_uniform(writer.state) for _slot in numbered] if apart else _ranks(writer, template, len(numbered))
    for place in writer.loose[key]:
        if place < len(ranks):
            ranks[place] = _uniform(writer.state)
    date: "tuple[str, str, str]" = ("", "", "")
    if "calendar" in template:
        date = _date_drawn(writer, typing.cast("dict[str, object]", template["calendar"]))
    # ...each date of the cell its own (a date's three slots each once; a slot met again opens the next date).
    used: "set[str]" = set()
    pieces: "list[str]" = []
    at = 0
    number = 0
    owed: "list[int]" = []
    off = False
    for part in writer.parts[key]:
        head = part[:1]
        if head == _LIT:
            pieces += [part[1:]]
            continue
        slot = slots[at]
        at = at + 1
        if head == _NUM:
            piece = _number_drawn(writer, slot, ranks[number], False)
            number = number + 1
            standing = _run_off(writer, piece)
            if standing is True:
                off = True
            elif standing is False:
                owed += [len(pieces)]
            pieces += [piece]
        elif head == _WORD:
            pieces += [_word_drawn(writer, slot)]
        elif part[:1] == _DATE:
            if part in used:
                date = _date_drawn(writer, typing.cast("dict[str, object]", template["calendar"]))
                used = set()
            used = used | {part}
            if part == _DATE + "dd":
                pieces += [date[0]]
            elif part == _DATE + "dm":
                pieces += [date[1]]
            elif part == _DATE + "dy":
                pieces += [date[2]]
    # ONE LONG RUN OFF THE REAL KEEPS THE CELL OFF IT: a run whose every opening of its width is real is written one
    # figure wider only when no other run of the cell opens off the real (`/chart/A1234567/123456` keeps its form).
    if owed and not off:
        place = owed[len(owed) - 1]
        pieces[place] = _opened_off(writer, pieces[place])
    return _joined(pieces, "")


def _key_drawn(writer: _Writer, key: str, template: "dict[str, object]", slots: "list[dict[str, object]]") -> str:
    """One key drawn in a key template: each place from its characters, the mark off the real, the check figure computed."""
    mark = typing.cast("list[object]", template["mark"]) if "mark" in template else []
    ranges = typing.cast("list[list[int]]", template["ranges"]) if "ranges" in template else []
    # ...A RECORD NUMBER IN ITS REAL LAYOUT FIRST (lane CAT-C): drawn place by place in the template, checked against
    # every real key the zone's filters hold; the mark's way only where no such key is found.
    if writer.filters and "spread" in template and template["ipv4"] is not True:
        laid = _layout_drawn(writer, key)
        if laid:
            return laid
    if not mark and "absent" in template:
        return _absent_key(writer, template, int(f"{slots[0]['width']}"))
    runs: "list[str]" = []
    for place in range(len(slots)):
        slot = slots[place]
        if template["ipv4"] is True:
            width = int(f"{slot['width']}")
            if mark and mark[0] == place:
                free = typing.cast("list[str]", mark[2])
                runs += [free[_below(writer.state, len(free))]]
                continue
            low, high = ranges[place][0], ranges[place][1]
            low = max(low, 10 ** (width - 1) if width > 1 else 0)
            high = min(high, 10 ** width - 1, 255)
            runs += [f"{low + _below(writer.state, high - low + 1)}"]
            continue
        if "census" in slot:
            census = typing.cast("list[list[object]]", slot["census"])
            runs += [f"{census[_weighted(writer.state, [int(f'{count}') for _each, count in census])][0]}"]
            continue
        alphabets = typing.cast("list[str]", slot["places"])
        written = ""
        for spot in range(len(alphabets)):
            alphabet = alphabets[spot]
            if mark and mark[0] == place and mark[1] == spot:
                alphabet = _joined(typing.cast("list[str]", mark[2]), "")
            if not alphabet:
                alphabet = _class_alphabet(f"{slot['class']}") or _LOWER
            written = written + alphabet[_below(writer.state, len(alphabet))]
        runs += [written]
    if template["luhn"] is True:
        figures = ""
        for place in range(len(slots)):
            if f"{slots[place]['class']}" == "d":
                figures = figures + runs[place]
        last = -1
        for place in range(len(slots)):
            if f"{slots[place]['class']}" == "d":
                last = place
        if last >= 0 and figures:
            checked = _luhn_figure(figures[:len(figures) - 1])
            run = runs[last]
            runs[last] = run[:len(run) - 1] + checked
    text = ""
    at = 0
    for part in writer.parts[key]:
        if part[:1] == _LIT:
            text = text + part[1:]
        else:
            text = text + runs[at]
            at = at + 1
    return text


def _widened_alphabet(alphabet: str, kind: str, opens: bool) -> str:
    """A place's characters widened to their own class: figures (with no nought where it opens a run of figures no
    real key opens with one), capitals, small letters or both, hexadecimal of their case in a run of hexadecimal,
    base 64 in a run of it; any other place's characters as they are."""
    if not alphabet:
        return alphabet
    if all(_is_digit(character) for character in alphabet):
        return _DIGITS[1:] if opens and "0" not in alphabet else _DIGITS
    if kind == "h":
        for wider in ("ABCDEF", "abcdef", _HEX_UPPER, _HEX_LOWER):
            if all(character in wider for character in alphabet):
                return wider
        return alphabet
    if all("A" <= character <= "Z" for character in alphabet):
        return _UPPER
    if all("a" <= character <= "z" for character in alphabet):
        return _LOWER
    if all(_is_ascii_letter(character) for character in alphabet):
        return _UPPER + _LOWER
    if kind == "b":
        return _BASE64
    return alphabet


def _luhn_place(template: "dict[str, object]", slots: "list[dict[str, object]]") -> "tuple[int, int]":
    """The place of a Luhn template's check figure (its last run of figures' last place), or (-1, -1)."""
    if template["luhn"] is not True:
        return -1, -1
    last = -1
    for place in range(len(slots)):
        if f"{slots[place]['class']}" == "d":
            last = place
    if last < 0:
        return -1, -1
    return last, int(f"{slots[last]['width']}") - 1


def _dealt_census(slots: "list[dict[str, object]]", place: int) -> bool:
    """Whether a template's slot is drawn from its census (a line number `01` to `12` beside a key's figures): a census
    slot, unless every slot of the template is one -- a key that is its census alone (a warehouse's `-1` and `-2`
    members) is drawn place by place, so it can be widened off its real spellings (`-5`)."""
    if "census" not in slots[place]:
        return False
    for slot in slots:
        if "census" not in slot:
            return True
    return False


def _layout_room(plan: "list[list[str]]", slots: "list[dict[str, object]]", check: "tuple[int, int]") -> int:
    """How many different keys a template's alphabets write (a census slot counted by its spellings)."""
    room = 1
    for place in range(len(plan)):
        if _dealt_census(slots, place):
            room = room * max(1, len(typing.cast("list[object]", slots[place]["census"])))
            continue
        for spot in range(len(plan[place])):
            if (place, spot) != check:
                room = room * max(1, len(plan[place][spot]))
    return room


def _layout_plan(writer: _Writer, key: str) -> "list[list[str]]":
    """Each place's alphabet a template's keys are drawn from (lane CAT-C).

    The real keys' own characters at each place, read over every row, so
    a twin key wears the real layout: its letters, its width, its marks,
    the noughts it opens with and the figures every real key opens with.
    Where those characters leave too little room -- fewer than
    `LAYOUT_ROOM` times the keys the template is to write beside the
    different real keys it holds (sequential keys `M60000` to `M79999`
    fill theirs) -- places are widened to their class
    (`_widened_alphabet`), the last first, and the places every real key
    writes alike only after every other. A Luhn template's check figure
    is computed, not drawn. Where draws still meet real keys
    (`_layout_drawn`), the next place in that order is widened
    (`_layout_widened`). Determinism: a function of the template and the
    keys owed. Raises `TextError` for a damaged template.
    """
    known = _SEP + "layout" + _SEP + key
    if known in writer.plans:
        return typing.cast("list[list[str]]", writer.plans[known])
    template = writer.templates[key]
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    spread = template["spread"] if "spread" in template else None
    real = template["distinct"] if "distinct" in template else None
    if not isinstance(spread, list) or len(spread) != len(slots) or not isinstance(real, int):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    plan: "list[list[str]]" = []
    for place in range(len(spread)):
        spots = spread[place]
        if not isinstance(spots, list):
            raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
        plan += [[f"{spot}" for spot in spots]]
    check = _luhn_place(template, slots)
    owed = LAYOUT_ROOM * (writer.needed[key] if key in writer.needed else 1)
    room = _layout_room(plan, slots, check)
    backwards: "list[tuple[int, int]]" = []
    for place in range(len(plan) - 1, -1, -1):
        if _dealt_census(slots, place):
            continue
        for spot in range(len(plan[place]) - 1, -1, -1):
            if (place, spot) != check:
                backwards += [(place, spot)]
    # ...the places that vary first, the last first; then the places every real key writes alike.
    order = [each for each in backwards if len(plan[each[0]][each[1]]) != 1]
    order += [each for each in backwards if len(plan[each[0]][each[1]]) == 1]
    writer.plans[known] = plan
    writer.plans[known + _SEP + "order"] = order
    writer.plans[known + _SEP + "at"] = [0]
    while room - real < owed:
        grown = _layout_widened(writer, key, room)
        if grown <= room:
            break
        room = grown
    return plan


def _layout_widened(writer: _Writer, key: str, room: int = 0) -> int:
    """The next place of a template's plan that can be widened, widened (`_layout_plan`'s order); the room it then
    holds, or ``room`` where no place is left."""
    known = _SEP + "layout" + _SEP + key
    plan = typing.cast("list[list[str]]", writer.plans[known])
    order = typing.cast("list[tuple[int, int]]", writer.plans[known + _SEP + "order"])
    at = typing.cast("list[int]", writer.plans[known + _SEP + "at"])
    slots = typing.cast("list[dict[str, object]]", writer.templates[key]["slots"])
    while at[0] < len(order):
        place, spot = order[at[0]]
        at[0] = at[0] + 1
        alphabet = plan[place][spot]
        wide = _widened_alphabet(alphabet, f"{slots[place]['class']}", spot == 0)
        if alphabet and len(wide) > len(alphabet):
            plan[place][spot] = wide
            return _layout_room(plan, slots, _luhn_place(writer.templates[key], slots))
    return room


def _layout_drawn(writer: _Writer, key: str) -> str:
    """A key drawn in its real layout (`_layout_plan`), fresh and off every real key the zone's filters hold, in at most
    `LAYOUT_TRIES` draws, a place of the plan widened after each `LAYOUT_TRIES` that found none while one is left
    (`_layout_widened`); where the draws find none and the plan's room is at most `SEARCH_CAP` keys, taken evenly
    from every key of the plan no filter may hold (`_layout_listed`): a crowded layout (four figures holding
    nearly five thousand real devices) is then filled to its last free key. '' where none is left."""
    template = writer.templates[key]
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    plan = _layout_plan(writer, key)
    listed_at = _SEP + "layout" + _SEP + key + _SEP + "free"
    if listed_at not in writer.plans:
        for attempt in range(LAYOUT_TRIES * 4):
            if attempt and attempt % LAYOUT_TRIES == 0 and not _layout_widened(writer, key):
                break
            runs: "list[str]" = []
            for place in range(len(slots)):
                slot = slots[place]
                if _dealt_census(slots, place):
                    census = typing.cast("list[list[object]]", slot["census"])
                    runs += [f"{census[_weighted(writer.state, [int(f'{count}') for _each, count in census])][0]}"]
                    continue
                written = ""
                for alphabet in plan[place]:
                    written = written + (alphabet[_below(writer.state, len(alphabet))] if alphabet else "0")
                runs += [written]
            text = _layout_spelled(writer, key, runs)
            if _fresh(writer, text):
                return text
        writer.plans[listed_at] = _layout_listed(writer, key)
    listed = writer.plans[listed_at]
    if not isinstance(listed, list):
        return ""
    while listed:
        at = _below(writer.state, len(listed))
        text = f"{listed[at]}"
        listed[at] = listed[len(listed) - 1]
        del listed[len(listed) - 1]
        if _fresh(writer, text):
            return text
    return ""


def _layout_spelled(writer: _Writer, key: str, runs: "list[str]") -> str:
    """A key of a template from its runs: a Luhn template's check figure computed, the kept words and marks between."""
    template = writer.templates[key]
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    check = _luhn_place(template, slots)
    if check[0] >= 0:
        figures = ""
        for place in range(len(slots)):
            if f"{slots[place]['class']}" == "d":
                figures = figures + runs[place]
        run = runs[check[0]]
        runs[check[0]] = run[:len(run) - 1] + _luhn_figure(figures[:len(figures) - 1])
    text = ""
    at = 0
    for part in writer.parts[key]:
        if part[:1] == _LIT:
            text = text + part[1:]
        else:
            text = text + runs[at]
            at = at + 1
    return text


def _layout_listed(writer: _Writer, key: str) -> "list[str] | None":
    """Every key of a template's plan no filter may hold, in a fixed order, its places widened until they are as many
    as the keys owed or no place is left; None where the plan's room passes `SEARCH_CAP` or a slot is a census (a
    short run's spellings are drawn by their counts, never listed)."""
    template = writer.templates[key]
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    for place in range(len(slots)):
        if _dealt_census(slots, place):
            return None
    plan = _layout_plan(writer, key)
    check = _luhn_place(template, slots)
    owed = writer.needed[key] if key in writer.needed else 1
    while True:
        room = _layout_room(plan, slots, check)
        if room > SEARCH_CAP:
            return None
        free: "list[str]" = []
        for index in range(room):
            left = index
            runs: "list[str]" = []
            for place in range(len(slots)):
                written = ""
                for spot in range(len(plan[place])):
                    alphabet = plan[place][spot] if (place, spot) != check and plan[place][spot] else "0"
                    written = written + alphabet[left % len(alphabet)]
                    left = left // len(alphabet)
                runs += [written]
            text = _layout_spelled(writer, key, runs)
            real = False
            for found in writer.filters:
                if _may_be_real_here(writer, found, text):
                    real = True
                    break
            if not real:
                free += [text]
        if len(free) >= owed or not _layout_widened(writer, key):
            return free


def _already_in_layout(writer: _Writer, cells: "list[str]") -> bool:
    """Whether every key of the description's twin already wears a template, keeps its rules and the characters every
    real key writes alike at a place, and is none any filter may hold (the zone then leaves the column as it is)."""
    if not _already_written(writer, cells):
        return False
    seen = 0
    # ...EVERY different value read against the filters, not the first 2,000 alone: one past them may be a real key
    # of another record-number column of the table.
    different: "set[str]" = set()
    for cell in cells:
        text = _text(cell)
        if parsing.trimmed(text) and text not in writer.keep:
            different |= {text}
    if _any_may_be_real(writer, sorted(different)):
        return False
    for cell in cells:
        text = _text(cell)
        if not parsing.trimmed(text) or text in writer.keep or _holds_a_mark(text):
            continue
        seen = seen + 1
        if seen > 2000:
            break
        key, runs = _run_key(run_tokens(text, writer.style), writer.kept)
        template = writer.templates[key]
        spread = template["spread"] if "spread" in template else None
        if isinstance(spread, list) and len(spread) == len(runs):
            for place in range(len(runs)):
                written = runs[place][1]
                alphabets = spread[place] if isinstance(spread[place], list) else []
                for spot in range(min(len(written), len(alphabets))):
                    alphabet = f"{alphabets[spot]}"
                    if len(alphabet) == 1 and written[spot] != alphabet:
                        return False
    return True


def _any_may_be_real(writer: _Writer, cells: "list[str]") -> bool:
    """Whether any of the cells may be a real key any filter of the writer holds, read every way it is one person
    (`_may_be_real_here`)."""
    for cell in cells:
        for found in writer.filters:
            if _may_be_real_here(writer, found, cell):
                return True
    return False


def _may_be_real_here(writer: _Writer, found: "dict[str, object]", text: str) -> bool:
    """`may_be_real` of a key the writer writes, a run lying wholly inside what its description fixes in the key not
    asked of the filter's real runs (`_kept_places`, lane K of release 40m2); asked exactly as before where nothing is
    kept."""
    kept = _kept_places(writer, text)
    if kept is None:
        return may_be_real(found, text)
    return may_be_real(found, text, kept)


def _kept_places(writer: _Writer, text: str) -> "tuple[int, int] | None":
    """What the column's description fixes in a key the writer writes (lane K of release 40m2): its first characters,
    the opening published for it that it opens with (`_opening_for`), and the characters from its last point on, where
    every value is a whole number and only noughts follow that point; None where neither is (and wherever the writer
    was told nothing, as before lane K). A fixed function of the writer's facts and the key, bounded by its length."""
    if not writer.prefixes and not writer.whole_numbers:
        return None
    opening = len(_opening_for(writer, text))
    tail = len(text)
    if writer.whole_numbers and parsing.noughts_after_the_point(text):
        point = len(text) - 1
        while point > 0 and text[point:point + 1] != ".":
            point = point - 1
        tail = max(point, opening)
    if opening == 0 and tail == len(text):
        return None
    return opening, tail


def _zone_filters(entries: "dict[str, dict[str, object]]") -> "list[dict[str, object]]":
    """The filters of every record-number column the zone holds (lane CAT-C), in name order: a column written in its
    layout's (`filter`) and a column kept off it's (`guard`), so no key written in a layout is a real key of either."""
    found: "list[dict[str, object]]" = []
    for name in sorted(entries):
        entry = entries[name]
        if not isinstance(entry, dict) or "mode" not in entry:
            continue
        # ...and each key block of a keyed value column held as record numbers, in its level's order (release 38's
        # outside review, item 2: a block written in its layout drew the real keys of another block of the column).
        held_entries: "list[object]" = [entry] if entry["mode"] == MODE_IDENTIFIER else []
        if entry["mode"] == MODE_KEYED and "levels" in entry and isinstance(entry["levels"], dict):
            levels = typing.cast("dict[str, object]", entry["levels"])
            held_entries = [levels[level] for level in sorted(levels)]
        for each in held_entries:
            if not isinstance(each, dict) or "mode" not in each or each["mode"] != MODE_IDENTIFIER:
                continue
            for held in ("filter", "guard"):
                if held in each and isinstance(each[held], dict):
                    found += [typing.cast("dict[str, object]", each[held])]
    return found


def zone_filters(zone: object) -> "list[dict[str, object]]":
    """The filters of every record-number column the zone holds (`_zone_filters`), for a link that clears a key of
    every real key of a table (release 38's outside review, item 3). Raises `TextError` for a zone of another
    version."""
    return _zone_filters(_entries(zone))


def keyed_key(zone: object, name: str) -> str:
    """The key column of a keyed value column the zone writes by its held key blocks (`MODE_KEYED`), or ''. Raises
    `TextError` for a zone of another version."""
    entries = _entries(zone)
    entry = entries[name] if name in entries else None
    if not isinstance(entry, dict) or "mode" not in entry or entry["mode"] != MODE_KEYED or "key" not in entry:
        return ""
    return f"{entry['key']}"


def held_words(zone: object, name: str) -> bool:
    """Whether the zone writes a column of words the description holds as record numbers as a person's details at the
    real cells' lengths (lane CAT-C). Raises `TextError` for a zone of another version."""
    entries = _entries(zone)
    entry = entries[name] if name in entries else None
    return isinstance(entry, dict) and "mode" in entry and entry["mode"] == MODE_DETAIL and "real_lengths" in entry


def laid_out(zone: object, name: str) -> bool:
    """Whether the zone writes a column of record numbers in its real layout off every real key (lane CAT-C): its
    entry keeps the filter of its real keys. Raises `TextError` for a zone of another version."""
    entries = _entries(zone)
    return name in entries and _laid_entry(entries[name])


def _free_drawn(writer: _Writer, length: int) -> str:
    """A free cell drawn from the chain, cut at `length` characters (a made-up word or a mark filling the last ones)."""
    return _cut(writer, _chain_text(writer, length, 0), length)


def _free_words(writer: _Writer, words: int) -> str:
    """A free cell drawn from the chain, cut after its `words`-th word."""
    text = _chain_text(writer, 0, words)
    counted = 0
    inside = False
    for at in range(len(text)):
        if _is_space(text[at]):
            if inside and counted == words:
                return text[:at]
            inside = False
        elif not inside:
            inside = True
            counted = counted + 1
    return text


def _pairs_not_counted(entry: "dict[str, object]") -> bool:
    """Whether the entry holds a chain of words whose pairs nobody counted (`PAIRS_OF_FEW`)."""
    chain = entry["free"] if "free" in entry else None
    return entry["style"] == "words" and isinstance(chain, dict) and PAIRS_OF_FEW not in chain


def _may_stand(writer: _Writer, chain: "dict[str, object]", lately: "list[str]", word: str) -> bool:
    """Whether chance may put a word after those just written (``lately``): never where one person or a few write it near
    one of them (`PAIRS_OF_FEW`)."""
    if not writer.places:
        writer.places = _places_of_words(writer.kept)
    folded = parsing.folded(word)
    if folded not in writer.places:
        return True
    there = writer.places[folded]
    for one in lately:
        named = parsing.folded(one)
        if named in writer.places:
            here = writer.places[named]
            if _in_bitmap(f"{chain[PAIRS_OF_FEW]}", min(here, there) * len(writer.places) + max(here, there)):
                return False
    return True


def _drawn_apart(writer: _Writer, chain: "dict[str, object]") -> str:
    """One of the words that stand apart, each as often as the real text holds it so; '' where there is none."""
    if not writer.apart:
        found = typing.cast("dict[str, int]", chain[WORDS_APART])
        writer.apart, running = [("", 0)], 0
        for name in sorted(found):
            running = running + int(f"{found[name]}")
            writer.apart += [(name, running)]
    low, high = 0, len(writer.apart) - 1
    if not high:
        return ""
    point = _uniform(writer.state) * writer.apart[high][1]
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (low, middle) if point < writer.apart[middle][1] else (middle, high)
    return writer.apart[high][0]


def _text_begins(writer: _Writer) -> None:
    """A new text begins: whatever was refused a place in the last one may be offered one in it."""
    writer.asked_for = writer.asked_for + WAITING_REST


def _rested(writer: _Writer, at: int) -> bool:
    """Whether the ``at``-th word in line was refused more than `WAITING_REST` words ago; those before it were too."""
    return writer.asked_for - writer.waiting[at][1] > WAITING_REST


def _refused(writer: _Writer, word: str) -> None:
    """A word that may not stand here waits, the last in line; none does where `WAITING_MOST` wait already."""
    if len(writer.waiting) < WAITING_MOST:
        writer.waiting += [(word, writer.asked_for)]


def _word_to_stand(writer: _Writer, chain: "dict[str, object]", lately: "list[str]", drawn: str, learned: bool) -> str:
    """The word written after ``lately``: ``drawn`` ('' for one that stands apart) where it may stand there, else the first
    word that waits for a place and may, else one of those that stand apart; '' where `TRIES` draws find none. ``learned``:
    the floor's people write ``drawn`` after the nearest of ``lately``. A word refused here waits and is not offered again
    for `WAITING_REST` words, or till the next text (`_text_begins`); at the start of a text, where any may stand, the one
    refused longest ago goes first where more than `WAITING_LONG` wait."""
    writer.asked_for = writer.asked_for + 1
    many = not lately and len(writer.waiting) > WAITING_LONG and _rested(writer, 0)
    if drawn and not many and _may_stand(writer, chain, lately[1:] if learned else lately, drawn):
        return drawn
    asked, found = 0, ""
    while not found and asked < min(len(writer.waiting), WAITING_ASKED) and _rested(writer, asked):
        word = writer.waiting[asked][0]
        asked = asked + 1
        found = word if _may_stand(writer, chain, lately, word) else ""
    if asked:
        again = [(word, writer.asked_for) for word, _since in writer.waiting[:asked - 1 if found else asked]]
        writer.waiting = writer.waiting[asked:] + again
    if drawn:
        _refused(writer, drawn)
    if found:
        return found
    for _attempt in range(TRIES):
        word = _drawn_apart(writer, chain)
        if not word or _may_stand(writer, chain, lately, word):
            return word
        _refused(writer, word)
    return ""


def _chain_text(writer: _Writer, length: int, words: int) -> str:
    """Text drawn from the free cells' chain until it holds `length` characters, or `words` words; no word after one that
    few people write near it (`PAIRS_OF_FEW`)."""
    chain = typing.cast("dict[str, object]", writer.entry["free"])
    follow = typing.cast("dict[str, dict[str, int]]", chain["follow"])
    numbers = typing.cast("dict[str, dict[str, object]]", chain["numbers"])
    word = typing.cast("dict[str, object]", chain["word"]) if "word" in chain else None
    text = ""
    before = _START
    last = _START
    steps = 0
    counted = 0
    spaced = True
    _text_begins(writer)
    # ...the words a next word is asked of, the nearest first, and how many pieces stand after the nearest.
    lately: "list[str]" = []
    since = 0
    while ((length and len(text) < length) or (words and counted <= words)) and steps < TOKENS_CAP:
        steps = steps + 1
        context = before + _SEP + last
        if context not in follow:
            # ...what stands here the chain never saw together: it goes on as a text begins.
            before, last = _START, _START
            context = _START + _SEP + _START
            if lately and since == 0:
                text, since, spaced = text + " ", 1, True
        if context not in writer.chain:
            options = follow[context]
            names = sorted(options)
            going = [name for name in names if name != _END] or names
            writer.chain[context] = (names, [int(f"{options[name]}") for name in names], going,
                                     [int(f"{options[name]}") for name in going])
        _names, _weights, going, weights = writer.chain[context]
        symbol = going[_weighted(writer.state, weights)]
        if symbol == _END:
            before = _START
            last = _START
            text = text + " "
            spaced = True
            since = since + 1
            continue
        # ...a word that stands apart, or one that the chain or chance would put after a word it may not stand after; one
        # that stands a piece away from the word before it is written there by the floor's people.
        near = lately
        apart = symbol == _APART
        if apart or (symbol[:1] == _LIT and _is_letter(symbol[1:2])):
            drawn = "" if apart else symbol[1:]
            learned = not apart and bool(near) and since == 1 and before == _LIT + near[0]
            standing = _word_to_stand(writer, chain, near, drawn, learned)
            apart = standing != drawn
            if apart:
                symbol = _LIT + standing if standing else _WORD
        head = symbol[:1]
        if head == _LIT:
            piece = symbol[1:]
        elif head == _NUM and symbol in numbers:
            piece = _number_drawn(writer, numbers[symbol], _uniform(writer.state))
        elif head == _WORD:
            piece = _word_drawn(writer, word if word is not None else {"lengths": {"5": 1}, "cases": {"lower": 1}})
        else:
            piece = "x"
        text = text + piece
        lately, since = (_lately_with(lately, piece), 0) if _is_letter(piece[:1]) else (lately, since + 1)
        if piece and _is_space(piece[:1]):
            spaced = True
        elif piece:
            if spaced:
                counted = counted + 1
            spaced = False
        before = _APART if apart else last
        last = symbol
    return text


def _cut(writer: _Writer, text: str, length: int) -> str:
    """A text cut to exactly `length` characters, ending on a letter or a mark rather than a space."""
    if not isinstance(text, str):
        raise TypeError("internal check: a cell is text")
    if len(text) < length:
        text = text + "x" * (length - len(text))
    parted = 0 < length < len(text) and _is_letter(text[length - 1:length]) and _is_letter(text[length:length + 1])
    text = text[:length]
    if parted:
        # ...a word cut short that is a word of the column again (`Lee` of `Leeds`) was asked of no neighbour: made up.
        start = length
        while start > 0 and _is_letter(text[start - 1:start]):
            start = start - 1
        rest = text[start:]
        if rest in writer.kept or _word_met(writer, rest):
            case = "title" if rest[:1] != parsing.folded(rest[:1]) else "lower"
            text = text[:start] + _word_drawn(writer, {"lengths": {f"{len(rest)}": 1}, "cases": {case: 1}})
    if length and _is_space(text[length - 1:]):
        text = text[: length - 1] + "."
    if length and _is_space(text[:1]):
        text = "." + text[1:]
    return text


def _class_of(text: str) -> "tuple[bool, bool, int]":
    """What the description counts of a value: whether it is all figures, whether it is of a code's alphabet, its words."""
    trimmed = parsing.trimmed(text)
    return parsing.is_digit_text(trimmed), parsing.is_code_text(trimmed), parsing.token_count(text)


def _fresh(writer: _Writer, text: str) -> bool:
    """Whether a value is none the column already writes (nor one of its kept spellings), in its case or folded, and
    none of the real values few people hold that the entry's filter keeps (lane FIXG1, plan P4-D602).

    A value longer than `FRESH_CAP` characters is drawn from the chain and
    repeats no other in practice; it is not held (a column of two million
    notes would hold a folded copy of each).

    A RUN LYING WHOLLY INSIDE WHAT THE DESCRIPTION FIXES IN THE VALUE (lane K
    of release 40m2, `_kept_places`: the opening published for it, a whole
    number's noughts after its point) is not asked of a filter of real runs
    (`_holds_a_real_run`): the description publishes that text and every real
    key it governs holds it. Asked, a UID root holding an arc of five figures
    or more made every key the zone drew under it a real run's, so the zone
    wrote every value of such a column off its published root (20,000 of
    20,000 at 20,000 rows; validate missed `identifier.layout_prefixes`) and
    a value drawn again in its own form empty (the outside review of lane K,
    item 1). The whole value is asked of every filter of whole keys, every
    way it is one person, as before.
    """
    if text in writer.keep:
        return False
    # ...NOR A REAL VALUE FEWER THAN THE FLOOR'S PEOPLE HOLD, as written or folded (lane FIXG1, plan P4-D602; the
    # entry's `rare` filter, `_rare_values_filter`): a template's slots drawn from their real census, a chain of kept
    # words or a list of common items can spell such a value again, and the twin never writes one as it stands.
    if _rare_hit(writer, text) or _tells_of_few(writer, text):
        return False
    if writer.filters:
        # ...A RECORD NUMBER IN ITS REAL LAYOUT (lane CAT-C): no key another twin key is as one person, and none that
        # any record-number column's filter may hold, read every way a key is one person (`key_readings`).
        merged = parsing.merged_key(text)
        if merged in writer.merged:
            return False
        for written in writer.filters:
            if _may_be_real_here(writer, written, text):
                return False
    elif writer.mode == MODE_IDENTIFIER:
        # ...AND A KEY KEPT OFF ITS LAYOUT (its mark's way) HOLDS NO REAL RUN either (lane HIPAAFIX-2): the mark keeps
        # its first run off the real, and a second run is drawn from the real places.
        runs = _own_runs(writer.entry)
        kept = _kept_places(writer, text) if runs is not None else None
        if runs is not None and (_holds_a_real_run(runs, text) if kept is None else _holds_a_real_run(runs, text, kept)):
            return False
    if len(text) > FRESH_CAP:
        return True
    return text not in writer.written and parsing.folded(text) not in writer.folded


def _take(writer: _Writer, text: str) -> str:
    if len(text) <= FRESH_CAP:
        writer.written |= {text}
        writer.folded |= {parsing.folded(text)}
    if writer.filters:
        writer.merged |= {parsing.merged_key(text)}
    return text


def _value_for(writer: _Writer, original: str, key: str, bounds: "tuple[int, int, int, int]",
               anchor: "tuple[int, ...]" = (), target: int = 0) -> str:
    """The new value of one different value of the description's twin, in a template (or the chain where key is '').

    It keeps the old value's counts of figures and of a code's alphabet
    where a draw allows; an ``anchor`` -- the value written to carry the
    column's least length (0), greatest length (1), fewest words (2) or
    most words (3), of ``bounds`` (the twin's least and greatest length,
    least and greatest words), one value perhaps carrying two -- keeps
    that length and that count exactly where a draw allows (a value of
    the chain short of its length is lengthened inside its last word),
    and no value goes past them. The other
    values' lengths are their templates' own, as the real cells' are, or,
    drawn from the chain, ``target`` (a length the real free cells hold).
    """
    if not isinstance(original, str):
        raise TypeError("internal check: a cell is text")
    wanted = _class_of(original)
    by_length = 0 in anchor or 1 in anchor
    by_words = 2 in anchor or 3 in anchor
    length = len(original) if by_length or not target else target
    shortest, longest, fewest, most = bounds
    best = ""
    best_distance = -1
    for attempt in range(TRIES * (4 if by_length and by_words else 1)):
        # A free value takes `FREE_TRIES` draws, and more only while none of them stays inside the column's ends.
        if not key and not anchor and attempt >= FREE_TRIES and 0 <= best_distance < 50:
            break
        if key:
            drawn = _cell_of(writer, key)
        elif by_words:
            drawn = _free_words(writer, wanted[2])
            if by_length and len(drawn) < length:
                drawn = _lengthened(drawn, length)
        else:
            drawn = _free_drawn(writer, length)
        found = _class_of(drawn)
        distance = (0 if found[0] == wanted[0] else 1000) + (0 if found[1] == wanted[1] else 100)
        # Lengths and words are free text's own facts: a label's stand-ins say nothing of its tail's lengths.
        if writer.style == "words" and writer.mode == MODE_FREE:
            if by_length:
                distance = distance + abs(len(drawn) - length) * 4
            if by_words:
                distance = distance + abs(found[2] - wanted[2]) * 4
            if len(drawn) < shortest or len(drawn) > longest or found[2] < fewest or found[2] > most:
                distance = distance + 50
        # ...a draw no nearer than the best one is not asked whether it may stand (plan P4-D745): it would not be taken.
        if 0 <= best_distance <= distance or not _fresh(writer, drawn):
            continue
        best = drawn
        best_distance = distance
        if distance == 0:
            break
    if best:
        return _take(writer, best)
    searched = _searched(writer, key, length) if key else ""
    if searched:
        return _take(writer, searched)
    return original


def _drawn_in_its_form(writer: _Writer, original: str) -> str:
    """A value of the description's twin drawn again in its own form (lane CAT-C): each figure a figure, each letter a
    letter of its case, every other character kept, one more of its last character's kind after each `TRIES` draws
    that found none fresh (`_fresh`: off every filter and every key written), at most `WIDEN_MOST` more. Where none is
    found the value is written EMPTY, never as it is: it reaches here only because a filter may hold it (Codex's review
    of release 40i, item 1: a filter whose every bit was set rejected every draw, and the value a real key of another
    column was written on 20,000 rows). Filters sized for what they hold leave a fresh value within a few characters,
    so the empty cell is a last guard, not a path a table takes.

    ...AND WHAT ITS DESCRIPTION FIXES STANDS (lane K of release 40m2; `_fixed_by_the_description`): the opening
    published for the value -- its layout's, or the column's; letters, or a UID's root -- and, where the description
    says every value is a whole number, the noughts after its point; a value widened is widened before those noughts.
    Drawn anew, the opening broke the description's own fact on every value drawn again: past `RUNS_MOST` different runs
    (a column of about 1,050,000 different record numbers or more, each a letter and figures) the column keeps the
    description's own cells and draws again each one a filter may hold (`_described_kept`), and on the owner's
    2,000,000-row table those opened with any capital letter, so `identifier.layout_prefixes` (every cell opens with
    `C`) was missed. A run lying wholly inside those kept places is the description's own published text, which every
    real key of the column (or of its layout) holds, so it is not asked of a filter of real runs (`_fresh`,
    `_kept_places`): asked, a UID root holding an arc of five figures or more, or a whole number's five noughts after
    its point, made every draw a real run's and every such value empty (the outside review of lane K, item 1). Every
    whole value is still asked of every filter of whole keys, every way it is one person."""
    if not isinstance(original, str):
        raise TypeError("internal check: a cell is text")
    opening, tail = _fixed_by_the_description(writer, original)
    alphabets: "list[str]" = []
    for place in range(len(original)):
        character = original[place:place + 1]
        if place < opening or place >= tail:
            alphabets += [character]
        elif "0" <= character <= "9":
            alphabets += [_DIGITS]
        elif "A" <= character <= "Z":
            alphabets += [_UPPER]
        elif "a" <= character <= "z":
            alphabets += [_LOWER]
        else:
            alphabets += [character]
    last = ""
    for alphabet in alphabets:
        if len(alphabet) > 1:
            last = alphabet
    for wider in range(WIDEN_MOST + 1):
        for _attempt in range(TRIES):
            drawn = ""
            for alphabet in alphabets[:tail] + [last] * wider + alphabets[tail:]:
                drawn = drawn + (alphabet[_below(writer.state, len(alphabet))] if len(alphabet) > 1 else alphabet)
            if _fresh(writer, drawn):
                return _take(writer, drawn)
        if not last:
            break
    return ""


def _fixed_by_the_description(writer: _Writer, original: str) -> "tuple[int, int]":
    """The places of a value of the description's twin that its description fixes, which `_drawn_in_its_form` keeps as
    they stand (lane K of release 40m2): how many characters the value opens with that stand, and the place from which
    its last characters stand.

    THE OPENING IS THE ONE PUBLISHED FOR THE VALUE (`_opening_for`): the column's, or its own layout's, as the
    validator reads which cells an entry governs -- never another layout's longer one, which could fix every place of a
    short value (`R-ZZ`, a value of the layout `@-@@` whose opening is `R-`, beside `R-ZZ` published for `@-@@%%%%%%`:
    every place fixed and the value written empty; the outside review of lane K, item 2). THE LAST PLACES are a whole
    number's: from its last point, where the description says every value is a whole number (``writer.whole_numbers``)
    and only noughts follow that point (`parsing.noughts_after_the_point`; plan P4-D428), its length otherwise.

    NEVER EVERY PLACE: where the kept places would leave no letter or figure to draw, nothing is kept, as before lane K
    (a value no published fact reaches keeps nothing either). A fixed function of the writer's facts and the value,
    the work bounded by the value's length (`_opening_for`). Raises nothing. No I/O."""
    kept = _kept_places(writer, original)
    opening, tail = kept if kept is not None else (0, len(original))
    drawable = False
    for place in range(opening, tail):
        character = original[place:place + 1]
        drawable = drawable or _is_digit(character) or _is_ascii_letter(character)
    if not drawable:
        return 0, len(original)
    return opening, tail


def _opening_for(writer: _Writer, original: str) -> str:
    """The published opening a value of the description's twin keeps, or "" (lane K of release 40m2).

    The column's opening (`(column)`), where one is published, governs every value. Otherwise the value's own layout's
    (`parsing.layout_form` under the column's convention, ``writer.convention``), where its layout publishes one. A
    value of a layout that publishes none -- written wider than every real value, or in a layout the census pools --
    keeps the longest published opening it opens with that is shorter than itself (the validator asks a value written
    wider for one of them). In each case only an opening the value opens with as written. Looked up, never walked: the
    work is bounded by the value's length, whatever the number of published openings (the outside review of lane K,
    item 3: a walk over them for each value drawn again was quadratic where they grow with the rows). Raises nothing.
    No I/O."""
    prefixes = writer.prefixes
    if not prefixes:
        return ""
    own = ""
    if parsing.PREFIX_OF_THE_COLUMN in prefixes:
        own = prefixes[parsing.PREFIX_OF_THE_COLUMN]
    else:
        layout = parsing.layout_form(original, writer.convention)
        if layout in prefixes:
            own = prefixes[layout]
        else:
            for length in range(len(original) - 1, 0, -1):
                if not own and length in writer.opening_lengths and original[:length] in writer.openings_published:
                    own = original[:length]
    return own if own and original[:len(own)] == own else ""


# What a record-number column's description fixes in every value, handed to `write_column` (lane K of release 40m2):
# its published openings (`layout_prefixes`: `(column)` or each layout mapped to its opening), the layout convention its
# census was written under (`parsing.LAYOUT_PLAIN` or a hexadecimal one), and whether it says every value is a whole
# number (`all_whole_numbers`).
FixedFacts = tuple[dict[str, str], str, bool]


def _fixed_into(writer: _Writer, fixed: "FixedFacts | None") -> None:
    """The writer told what the column's description fixes (`FixedFacts`), its openings and their lengths read once
    into sets (`_opening_for`). Nothing where ``fixed`` is None."""
    if fixed is None:
        return
    prefixes, convention, whole_numbers = fixed
    writer.prefixes = dict(prefixes)
    writer.convention = convention
    writer.whole_numbers = whole_numbers
    for scope in sorted(prefixes):
        opening = prefixes[scope]
        if opening:
            writer.openings_published |= {opening}
            writer.opening_lengths |= {len(opening)}


def _lengthened(text: str, length: int) -> str:
    """A text lengthened to `length` characters inside its last word (its count of words kept)."""
    if not isinstance(text, str):
        raise TypeError("internal check: a cell is text")
    end = len(text)
    while end > 0 and not _is_letter(text[end - 1]):
        end = end - 1
    if end == 0:
        return text
    return text[:end] + "e" * (length - len(text)) + text[end:]


def _searched(writer: _Writer, key: str, length: int) -> str:
    """A fresh value of a template whose slots are all census numbers, found by counting through them."""
    template = writer.templates[key]
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    if writer.style != "words" or "calendar" in template:
        return ""
    choices: "list[list[str]]" = []
    room = 1
    for slot in slots:
        if slot["k"] != "n" or "census" not in slot:
            return ""
        census = typing.cast("list[list[object]]", slot["census"])
        choices += [[f"{each}" for each, _count in census]]
        room = room * len(census)
    if room > SEARCH_CAP:
        return ""
    start = _below(writer.state, room)
    nearest = ""
    for step in range(room):
        index = (start + step) % room
        picked: "list[str]" = []
        for options in choices:
            picked += [options[index % len(options)]]
            index = index // len(options)
        text = ""
        at = 0
        for part in writer.parts[key]:
            if part[:1] == _LIT:
                text = text + part[1:]
            else:
                text = text + picked[at]
                at = at + 1
        if not _fresh(writer, text):
            continue
        if len(text) == length:
            return text
        if not nearest:
            nearest = text
    return nearest


def _budgets(writer: _Writer, total: int) -> "tuple[list[str], list[int]]":
    """Each template's share of the rows to write (the chain's under ''), by the real rows that wear each."""
    keys = [key for key in writer.keys]
    weights = [int(f"{writer.templates[key]['rows']}") for key in keys]
    read = int(f"{writer.entry['read']}")
    if "free" in writer.entry:
        keys += [""]
        weights += [max(0, read - sum(weights))]
    whole = max(1, sum(weights))
    shares = [(weight * total) // whole for weight in weights]
    left = total - sum(shares)
    order = sorted((-((weights[place] * total) % whole), place) for place in range(len(weights)))
    for _remainder, place in order[:left]:
        shares[place] = shares[place] + 1
    return keys, shares


def _listed(writer: _Writer, counts: "dict[str, int]") -> "dict[str, str]":
    """Each different value of a tail of lists written anew: as many items as the real value of its rank holds (the
    commonest first), drawn by how often each is written, apart and in order where the real's are, and a list no other
    value and no kept spelling is; a value no draw finds one for keeps its old spelling."""
    facts = typing.cast("dict[str, object]", writer.entry["list"])
    mark = f"{facts['mark']}"
    pairs = typing.cast("list[list[object]]", facts["items"])
    items = [f"{item}" for item, _times in pairs]
    weights = [int(f"{times}") for _item, times in pairs]
    runs = typing.cast("list[list[int]]", facts["sizes"])
    repeats = facts["repeats"] is True
    in_order = facts["in_order"] is True
    sizes = sorted({int(f"{size}") for size, _run in runs})
    renamed: "dict[str, str]" = {}
    run_at = 0
    taken = 0
    for _count, cell in sorted((-counts[cell], cell) for cell in counts):
        size = int(f"{runs[min(run_at, len(runs) - 1)][0]}")
        taken = taken + 1
        if run_at < len(runs) and taken >= int(f"{runs[run_at][1]}"):
            run_at = run_at + 1
            taken = 0
        value = cell
        for wanted in [size] + [other for _gap, other in sorted((abs(other - size), other) for other in sizes)]:
            for _attempt in range(TRIES):
                picked = _items_drawn(writer, items, weights, wanted, repeats)
                text = _joined(sorted(picked) if in_order else picked, mark)
                if _fresh(writer, text):
                    value = _take(writer, text)
                    break
            # ...and where no draw finds a fresh list of that size, every list of it is counted through.
            searched = "" if value != cell else _list_searched(writer, items, wanted, mark, repeats, in_order)
            if searched:
                value = _take(writer, searched)
            if value != cell:
                break
        renamed[cell] = value
    return renamed


def _list_searched(writer: _Writer, items: "list[str]", size: int, mark: str, repeats: bool, in_order: bool) -> str:
    """A fresh list of `size` items found by counting through every list of them, from a drawn start ('' for none, or
    past `SEARCH_CAP` lists)."""
    room = len(items) ** size
    if not items or size < 1 or room > SEARCH_CAP:
        return ""
    start = _below(writer.state, room)
    for step in range(room):
        index = (start + step) % room
        picked: "list[str]" = []
        for _place in range(size):
            picked += [items[index % len(items)]]
            index = index // len(items)
        if not repeats and len(set(picked)) < size:
            continue
        if in_order and picked != sorted(picked):
            continue
        text = _joined(picked, mark)
        if _fresh(writer, text):
            return text
    return ""


def _items_drawn(writer: _Writer, items: "list[str]", weights: "list[int]", size: int, repeats: bool) -> "list[str]":
    """`size` items drawn by their weights, each at most once where the real never repeats one in a cell."""
    picked: "list[str]" = []
    left = [weight for weight in weights]
    for _place in range(min(size, len(items)) if not repeats else size):
        at = _weighted(writer.state, left)
        picked += [items[at]]
        if not repeats:
            left[at] = 0
    return picked


def _detail_plan(writer: _Writer, key: str) -> "tuple[list[list[tuple[int, int, bool]]], list[list[list[int]]], int, int] | None":
    """THE LENGTHS A DETAIL TEMPLATE'S CELLS MAY TAKE, EACH KEPT OFF EVERY REAL CELL: each slot's lengths
    (`_detail_options`), and for each slot and each number of characters still to write, the weight of every way the
    slots left may fill them -- once with a piece no real cell holds already written, once without -- so a draw at a
    length is exact and keeps the cell off the real, or is not made. None for a template whose cells cannot be kept off
    the real (every slot kept, no made-up word, no long run and no short number no real cell holds there), for one
    holding a date, and past `DETAIL_SLOTS` slots."""
    if key in writer.plans:
        known = writer.plans[key]
        return None if known is None else typing.cast(
            "tuple[list[list[tuple[int, int, bool]]], list[list[list[int]]], int, int]", known)
    slots = typing.cast("list[dict[str, object]]", writer.templates[key]["slots"])
    plan: "tuple[list[list[tuple[int, int, bool]]], list[list[list[int]]], int, int] | None" = None
    if len(slots) <= DETAIL_SLOTS and all(f"{slot['k']}" in ("n", "w") for slot in slots):
        options = [_detail_options(writer, key, at) for at in range(len(slots))]
        if all(options):
            reach = 0
            for each in options:
                reach = reach + max(size for size, _weight, _off in each)
            reach = min(DETAIL_REACH, reach)
            count = len(options)
            table = [[[0, 0] for _left in range(reach + 1)] for _at in range(count + 1)]
            table[count][0][1] = 1
            for at in range(count - 1, -1, -1):
                for left in range(reach + 1):
                    for done in (0, 1):
                        total = 0
                        for size, weight, off in options[at]:
                            if size <= left:
                                total = total + weight * table[at + 1][left - size][1 if (done or off) else 0]
                        table[at][left][done] = total
            if any(table[0][left][0] > 0 for left in range(reach + 1)):
                literal = 0
                for part in writer.parts[key]:
                    if part[:1] == _LIT:
                        literal = literal + len(part) - 1
                plan = (options, table, literal, reach)
    writer.plans[key] = plan
    return plan


def _detail_options(writer: _Writer, key: str, at: int) -> "list[tuple[int, int, bool]]":
    """The lengths slot `at` of a detail template may be written at: (length, weight, whether a piece of that length
    keeps the cell off every real one). A word: each length the real words of the slot take or a made-up word of the
    column has (`NEUTRAL_WORDS` left by `_neutral_left`), off where it has one. A number: each length its real numbers
    are written at, off where its whole figures are a run of `OPENING_RUN` or more that can open with a figure no real
    run of its width opens with, or, for a short number held off the real (`_absent_facts`), where some number of that
    width no real cell of the template holds there is left."""
    template = writer.templates[key]
    slot = typing.cast("list[dict[str, object]]", template["slots"])[at]
    options: "list[tuple[int, int, bool]]" = []
    if f"{slot['k']}" == "w":
        lengths = typing.cast("dict[str, int]", slot["lengths"])
        for size in range(1, DETAIL_WORD_LONGEST + 1):
            real = int(f"{lengths[f'{size}']}") if f"{size}" in lengths else 0
            off = size in writer.neutral
            if real or off:
                options += [(size, 1000 * min(real, 100000) + 1, off)]
        return options
    bitmap = _absent_bitmap(template, at)
    spellings = _number_spellings(slot)
    counted: "dict[int, int]" = {}
    for written, count in spellings:
        counted[len(written)] = (counted[len(written)] if len(written) in counted else 0) + count
    for size in sorted(counted):
        if bitmap:
            off = _absent_number(writer, key, at, size, False) != ""
        else:
            off = all(_run_can_be_off(writer, written) for written, _count in spellings if len(written) == size)
        options += [(size, min(counted[size], 100000), off)]
    return options


def _number_spellings(slot: "dict[str, object]") -> "list[tuple[str, int]]":
    """A number slot's real spellings with their counts (its census), or its grid's points as written, one each."""
    if "census" in slot:
        return [(f"{each}", int(f"{count}")) for each, count in typing.cast("list[list[object]]", slot["census"])]
    key = f"{slot['key']}"
    plus = slot["plus"] is True
    return [(_written_number(value, key, plus), 1) for value in typing.cast("list[float]", slot["grid"])]


def _run_can_be_off(writer: _Writer, written: str) -> bool:
    """Whether a number's whole figures are a run `_opened_off` keeps off every real run: `OPENING_RUN` figures or
    more, of a width no real run has or with an opening figure no real run of its width takes."""
    _sign, whole, _after = _number_parts(written)
    if len(whole) < OPENING_RUN:
        return False
    width = f"{len(whole)}"
    if width not in writer.openings:
        return True
    taken = writer.openings[width]
    return any(figure not in taken for figure in "987654321")


def _absent_bitmap(template: "dict[str, object]", at: int) -> str:
    """The bitmap of the numbers the real cells of a template hold at slot `at` ('' where it keeps none)."""
    absent = template["absent"] if "absent" in template else None
    if not isinstance(absent, dict) or f"{at}" not in absent:
        return ""
    return f"{absent[f'{at}']}"


def _absent_number(writer: _Writer, key: str, at: int, size: int, drawn: bool) -> str:
    """A short whole number `size` characters wide that no real cell of template `key` holds at its slot `at`, in the
    slot's padding; a telephone number's part opens with 2 to 9 and is no `N11` service number. Taken evenly from every
    such number (counted once a template, a slot and a width) where ``drawn``, else the first (whether one is left);
    '' where none is."""
    template = writer.templates[key]
    slot = typing.cast("list[dict[str, object]]", template["slots"])[at]
    bitmap = _absent_bitmap(template, at)
    pieces = _parts_dotted(f"{slot['key']}")
    written_key = f"{slot['key']}"
    padded = int(pieces[1]) if len(pieces) > 1 and pieces[1] else 0
    phone = "phone" in template and template["phone"] is True
    if not bitmap or (padded and padded != size):
        return ""
    low = 0 if padded or size == 1 else 10 ** (size - 1)
    high = min(10 ** size, 10 ** ABSENT_WIDTH) - 1
    if high < low:
        return ""
    known = _SEP + "absent" + _SEP + key + _SEP + f"{at}" + _SEP + f"{size}"
    if known not in writer.plans:
        writer.plans[known] = [value for value in range(low, high + 1) if _absent_allowed(bitmap, value, phone)]
    left = typing.cast("list[int]", writer.plans[known])
    if not left:
        return ""
    key = written_key
    return _written_number(float(left[_below(writer.state, len(left)) if drawn else 0]), key, False)


def _absent_allowed(bitmap: str, value: int, phone: bool) -> bool:
    """Whether a short number is free of the real (not in the bitmap) and, in a telephone number, a valid part."""
    if _in_bitmap(bitmap, value):
        return False
    return not phone or (value >= 200 and value % 100 != 11)


def _detail_drawn(writer: _Writer, key: str, length: int) -> str:
    """One cell of a detail template exactly `length` characters long, holding a piece no real cell holds (a made-up
    word of the column, a long run opening off the real, or a short number off the real); '' where the template has
    no such cell of that length (`_detail_plan`)."""
    plan = _detail_plan(writer, key)
    if plan is None:
        return ""
    options, table, literal, reach = plan
    left = length - literal
    if left < 0 or left > reach or table[0][left][0] <= 0:
        return ""
    sizes: "list[int]" = []
    done = 0
    for at in range(len(options)):
        weights: "list[int]" = []
        for size, weight, off in options[at]:
            weights += [weight * table[at + 1][left - size][1 if (done or off) else 0] if size <= left else 0]
        size, _weight, off = options[at][_weighted(writer.state, weights)]
        sizes += [size]
        done = 1 if (done or off) else 0
        left = left - size
    template = writer.templates[key]
    slots = typing.cast("list[dict[str, object]]", template["slots"])
    pieces: "list[str]" = []
    at = 0
    for part in writer.parts[key]:
        if part[:1] == _LIT:
            pieces += [part[1:]]
            continue
        slot = slots[at]
        if f"{slot['k']}" == "w":
            pieces += [_neutral_drawn(writer, slot, sizes[at])]
        else:
            # ...a short number off the real where one of that width is left; where every one is a real cell's (a
            # column using every exchange), a number of the slot's own, the cell kept off the real by another piece.
            absent = _absent_number(writer, key, at, sizes[at], True) if _absent_bitmap(template, at) else ""
            pieces += [absent if absent else _number_sized(writer, key, at, sizes[at])]
        at = at + 1
    return _joined(pieces, "")


def _neutral_drawn(writer: _Writer, slot: "dict[str, object]", size: int) -> str:
    """A made-up word of `size` letters in a case the slot's real words take: one of the column's words left
    (`_neutral_left`) where one is that long, else such words run together and cut at the length."""
    cases = typing.cast("dict[str, int]", slot["cases"])
    kinds = sorted(cases)
    case = kinds[_weighted(writer.state, [int(f"{cases[each]}") for each in kinds])] if kinds else "lower"
    if size in writer.neutral:
        words = writer.neutral[size]
        word = words[_below(writer.state, len(words))]
    else:
        pool: "list[str]" = []
        for length in sorted(writer.neutral):
            pool += writer.neutral[length]
        word = ""
        for _attempt in range(_WORD_TRIES):
            word = ""
            while len(word) < size:
                word = word + (pool[_below(writer.state, len(pool))] if pool else _LOWER[_below(writer.state, 26)])
            word = word[:size]
            # ...never a run of letters a real cell of the column writes (`_runs_at_lengths`; one letter names nobody)
            if size < 2 or parsing.folded(word) not in writer.taken:
                break
        if size >= 2 and parsing.folded(word) in writer.taken:
            word = _word_off(writer, size)
    written = ""
    for place in range(len(word)):
        character = word[place:place + 1]
        written = written + (_capital(character) if case == "upper" or (case == "title" and place == 0) else character)
    return written


# How many made-up words of a length no made-up word has are drawn before the letters are walked (`_word_off`).
_WORD_TRIES = 64


def _word_off(writer: _Writer, size: int) -> str:
    """A word of `size` small letters no real cell writes as a run (`writer.taken`), walked in order of the letters
    from a drawn start: for a size of more than three letters, a drawn word whose last three letters are walked."""
    head = ""
    for _place in range(max(0, size - 3)):
        head = head + _LOWER[_below(writer.state, 26)]
    tail = min(size, 3)
    span = 26 ** tail
    start = _below(writer.state, span)
    for step in range(span):
        value = (start + step) % span
        letters = ""
        for _place in range(tail):
            letters = _LOWER[value % 26] + letters
            value = value // 26
        word = head + letters
        if parsing.folded(word) not in writer.taken:
            return word
    return head + _LOWER[0] * tail


def _capital(character: str) -> str:
    """A small ASCII letter as its capital; any other character as it is."""
    if not isinstance(character, str):
        raise TypeError("internal check: a letter is text")
    found = _LOWER.find(character)
    return _UPPER[found] if found >= 0 and len(character) == 1 else character


def _number_sized(writer: _Writer, key: str, at: int, size: int) -> str:
    """A number of template `key`'s slot `at` written in `size` characters: a census spelling of that length by its
    count, or a value between two grid points of that length (the grid's places of each length counted once); its long
    run opened off the real (`_opened_off`, never wider)."""
    slot = typing.cast("list[dict[str, object]]", writer.templates[key]["slots"])[at]
    written = ""
    if "census" in slot:
        found = [(each, count) for each, count in _number_spellings(slot) if len(each) == size]
        if found:
            written = found[_weighted(writer.state, [count for _each, count in found])][0]
    else:
        slot_key = f"{slot['key']}"
        plus = slot["plus"] is True
        grid = typing.cast("list[float]", slot["grid"])
        known = _SEP + "grid" + _SEP + key + _SEP + f"{at}" + _SEP + f"{size}"
        if known not in writer.plans:
            writer.plans[known] = [place for place in range(len(grid))
                                   if len(_written_number(grid[place], slot_key, plus)) == size]
        places = typing.cast("list[int]", writer.plans[known])
        if places:
            place = places[_below(writer.state, len(places))]
            written = _written_number(grid[place], slot_key, plus)
            if place + 1 < len(grid):
                between = _written_number(grid[place] + (grid[place + 1] - grid[place]) * _uniform(writer.state),
                                          slot_key, plus)
                if len(between) == size:
                    written = between
    return _off_the_long(writer, _off_the_few(writer, _opened_off(writer, written, False))) if written else written


def _off_the_long(writer: _Writer, written: str) -> str:
    """A detail column's number, its whole figures drawn again at their width where they are a real long run of the column
    (`LONG_RUNS`): the first figure kept while a free number is found so, then any; noughts alone where none is free."""
    written = _off_the_fractions(writer, written)
    if LONG_RUNS not in writer.entry:
        return written
    sign, whole, after = _number_parts(written)
    if len(whole) < OPENING_RUN or not _filter_holds(writer.entry[LONG_RUNS], whole):
        return written
    for attempt in range(2 * TRIES):
        drawn = whole[:1] if attempt < TRIES else f"{1 + _below(writer.state, 9)}"
        while len(drawn) < len(whole):
            drawn = drawn + f"{_below(writer.state, 10)}"
        if not _filter_holds(writer.entry[LONG_RUNS], drawn) and not _a_small_postal_area(drawn):
            return sign + drawn + ("." + after if after else "")
    return sign + "0" * len(whole) + ("." + after if after else "")


def _off_the_fractions(writer: _Writer, written: str) -> str:
    """A detail column's number, the figures behind its point drawn again where the whole of it is a real one of the column
    (`LONG_FRACTIONS`); noughts behind the point where none is found free."""
    if LONG_FRACTIONS not in writer.entry:
        return written
    sign, whole, after = _number_parts(written)
    if len(after) < FRACTION_RUN or not _filter_holds(writer.entry[LONG_FRACTIONS], whole + "." + after):
        return written
    for _attempt in range(2 * TRIES):
        drawn = ""
        while len(drawn) < len(after):
            drawn = drawn + f"{_below(writer.state, 10)}"
        if not _filter_holds(writer.entry[LONG_FRACTIONS], whole + "." + drawn):
            return sign + whole + "." + drawn
    return sign + whole + "." + "0" * len(after)


def _detail_shape(writer: _Writer, key: str) -> "tuple[int, bool, bool]":
    """A detail template's words (cut by spaces), whether its cells are all figures and whether of a code's alphabet."""
    text = ""
    for part in writer.parts[key]:
        head = part[:1]
        if head == _LIT:
            text = text + part[1:]
        elif head == _NUM:
            text = text + ("9" if part[1:3] == "0." else "9.9")
        else:
            text = text + "a"
    figures, code, words = _class_of(text)
    return words, figures, code


def _detail_fresh(writer: _Writer, key: str, length: int) -> str:
    """A fresh cell of a detail template at `length` characters (`_detail_drawn`, `_fresh`), '' where none is found."""
    for _attempt in range(TRIES):
        drawn = _detail_drawn(writer, key, length)
        if not drawn:
            return ""
        if _fresh(writer, drawn):
            return drawn
    return ""


def _detail_written(writer: _Writer, counts: "dict[str, int]") -> "dict[str, str]":
    """EACH DIFFERENT VALUE OF THE DESCRIPTION'S TWIN WRITTEN ANEW AS A PERSON'S DETAIL OF ITS OWN LENGTH.

    The commonest values first, each in the template with the most rows
    still owed (templates in proportion to the real rows each covers)
    whose cells can be that long, hold as many words and are as often all
    figures or of a code's alphabet; failing that, as many words; failing
    that, any template; and only where no template can be that long, the
    nearest length one can (at most `DETAIL_NEAREST` away). So the column
    keeps the description's own facts of free text -- how many different
    values, how many rows hold each, each value's length and words --
    while every value wears a real layout with every word that could name
    somebody made up, and is no real cell (`_detail_drawn`). A value no
    template can write keeps the description's own made-up spelling.
    """
    keys = writer.keys
    weights = [int(f"{writer.templates[key]['rows']}") for key in keys]
    total = sum(counts[cell] for cell in counts)
    whole = max(1, sum(weights))
    left = [(weight * total) // whole for weight in weights]
    shapes = [_detail_shape(writer, key) for key in keys]
    # ...a column of words the description holds as record numbers takes its lengths from the real cells' grid, and any
    # template: its twin's filler says nothing of its lengths or words (lane CAT-C, `held_words`).
    real_lengths = writer.entry["real_lengths"] if "real_lengths" in writer.entry else None
    grid = typing.cast("list[int]", real_lengths) if isinstance(real_lengths, list) and real_lengths else []
    renamed: "dict[str, str]" = {}
    for _count, cell in sorted((-counts[cell], cell) for cell in counts):
        wanted = _class_of(cell)
        length = int(f"{grid[_below(writer.state, len(grid))]}") if grid else len(cell)
        ranked = [at for _left, at in sorted((-left[at], at) for at in range(len(keys)))]
        value = ""
        chosen = -1
        for tier in range(2 if grid else 0, 3):
            for at in ranked:
                words, figures, code = shapes[at]
                if (tier < 2 and words != wanted[2]) or (tier < 1 and (figures != wanted[0] or code != wanted[1])):
                    continue
                value = _detail_fresh(writer, keys[at], length)
                if value:
                    chosen = at
                    break
            if value:
                break
        gap = 0
        while not value and gap < DETAIL_NEAREST:
            gap = gap + 1
            for near in (length - gap, length + gap):
                for at in ranked:
                    value = _detail_fresh(writer, keys[at], near) if near > 0 else ""
                    if value:
                        chosen = at
                        break
                if value:
                    break
        if value:
            left[chosen] = left[chosen] - counts[cell]
            renamed[cell] = _take(writer, value)
        else:
            renamed[cell] = cell
    return renamed


def write_column(zone: object, name: str, cells: "list[str]", seed: int,
                 persons: "list[int] | None" = None, fixed: "FixedFacts | None" = None,
                 owners: "list[int] | None" = None) -> "list[str] | None":
    """A column of the description's twin written again in the real column's templates; None where the zone leaves it.

    ``cells`` are the description's twin's cells of the column. Each
    different value outside the spellings the entry keeps is written once
    anew, by templates in proportion to the real rows each covers, the
    commonest values first (`_budgets`): so how many different values
    the column holds, how many rows hold each and which rows share one
    stand; each new value keeps the old one's length where its template
    can, and its counts of figures and of a code's alphabet. A column of
    record numbers is left as it is where every cell already wears a
    template and its rules (`_already_written`). A held column
    (`MODE_HELD`) has as many blank cells filled as the real column
    held. A column of a person's details (`MODE_DETAIL`) has each value
    written at its own length (`_detail_written`). ``persons`` (lane
    FIXH1), where given, is each row's person for a column the relations
    zone holds one value a person: its census is dealt one spelling a
    person (`_census_dealt`). ``fixed`` (lane K of release 40m2) is
    what the column's description fixes in every value (`FixedFacts`:
    the openings it publishes, the convention of its layouts and whether
    every value is a whole number), which a record number drawn again in
    its own form keeps
    (`_drawn_in_its_form`); None keeps nothing, as before. ``owners``
    (plan P4-D756) is each row's person whatever the column's level, read
    for a census of the column as its description joins it alone.
    Determinism: a function of the zone, the name, the cells, the persons,
    those facts and the seed. Raises `TextError` for a zone of another
    version; nothing else.
    """
    entries = _entries(zone)
    if name not in entries:
        return None
    entry = entries[name]
    if not isinstance(entry, dict) or "mode" not in entry or entry["mode"] not in MODES or entry["mode"] == MODE_KEYED:
        return None
    if entry["mode"] == MODE_CENSUS and CENSUS_JOINED in entry:
        return _joined_census_dealt(entry, cells, persons if persons is not None else owners, persons is not None)
    if entry["mode"] == MODE_CENSUS:
        return _census_dealt(entry, cells) if persons is None else _census_dealt(entry, cells, persons)
    if entry["mode"] == MODE_MAGNITUDE:
        return _magnitude_written(entry, cells, name, seed)
    # A COLUMN OF RECORD NUMBERS WHOSE ENTRY KEEPS THE FILTER OF ITS REAL KEYS (lane CAT-C) is written in its real
    # layout, off every real key of every record-number column of the zone: a key the description's twin wrote wider
    # than the real ones is written again too (an older record's entry, holding no filter, leaves such a column).
    filters = _zone_filters(entries) if _laid_entry(entry) else []
    return _entry_written(entry, filters, name, cells, seed, fixed)


def _laid_entry(entry: object) -> bool:
    """Whether an entry writes its column in the real layout (lane CAT-C): a column of record numbers whose entry keeps
    the filter of its real keys and none of whose templates keeps as written a run of letters a name or a word could
    be (`_laid_literals`: a chart link's `records` and `example`, a family name); any other keeps the rules it had."""
    if not isinstance(entry, dict) or "mode" not in entry or entry["mode"] != MODE_IDENTIFIER or "filter" not in entry:
        return False
    templates = entry["templates"] if "templates" in entry else None
    if not isinstance(templates, dict):
        return False
    for key in templates:
        if not _laid_literals(f"{key}"):
            return False
    return True


def write_keyed(zone: object, name: str, cells: "list[str]", key_cells: "list[str]", seed: int) -> "list[str] | None":
    """A keyed value column's rows whose key block the description holds as record numbers, written again in the real
    block's layout (`MODE_KEYED`, lane CAT-C); None where the zone holds no such entry or changes no cell.

    ``cells`` are the description's twin's cells of the column, ``key_cells`` its key column's, row for row. The rows
    of each held level (its key read as the description's key blocks read it: trimmed, lower-cased) are written as a
    column of record numbers is (`write_column`): each different value once anew, in the level's real templates, off
    every real cell of the level and every record-number column of the zone. Every other row stands. Determinism: a
    function of the zone, the name, the cells and the seed. Raises `TextError` for a zone of another version."""
    entries = _entries(zone)
    entry = entries[name] if name in entries else None
    if not isinstance(entry, dict) or "mode" not in entry or entry["mode"] != MODE_KEYED or "levels" not in entry:
        return None
    levels = entry["levels"]
    if not isinstance(levels, dict) or len(key_cells) != len(cells):
        raise TextError("The inside record's text zone is damaged; the twin keeps the description's cells.")
    rows_of = _level_rows(key_cells, levels)
    written = [cell for cell in cells]
    changed = False
    shared = _zone_filters(entries)
    for level in sorted(rows_of):
        held = levels[level]
        # ...a level of words (lane CAT-D, `keyed_entry`) is written as a person's details at its real cells' lengths.
        worded = isinstance(held, dict) and "mode" in held and held["mode"] == MODE_DETAIL and "real_lengths" in held
        if not worded and (not isinstance(held, dict) or "mode" not in held or held["mode"] != MODE_IDENTIFIER
                           or "filter" not in held):
            continue
        rows = rows_of[level]
        own = typing.cast("dict[str, object]", held["filter"]) if not worded else {}
        filters = [] if worded else [own] + [each for each in shared if each is not own]
        again = _entry_written(typing.cast("dict[str, object]", held), filters, name + _SEP + level,
                               [cells[row] for row in rows], seed)
        if again is None:
            continue
        for at in range(len(rows)):
            if written[rows[at]] != again[at]:
                written[rows[at]] = again[at]
                changed = True
    return written if changed else None


def wordy(cells: "list[str]") -> bool:
    """Whether a column of record numbers is words (`_wordy`), read on its first 2,000 present cells. Raises TypeError
    for a cell that is not text."""
    present: "list[str]" = []
    for cell in cells:
        if not isinstance(cell, str):
            raise TypeError("synthtwin reads a table's cells as text only.")
        if parsing.trimmed(cell):
            present += [cell]
            if len(present) >= 2000:
                break
    return _wordy(present)


def _wordy(cells: "list[str]") -> bool:
    """Whether half or more of a column's cells hold three words -- pieces between spaces each holding a run of two
    letters or more: words, not a record number's letters (`M`, `DEV-`, `^^^HOSP^MR`) nor a token's (`aZ3kP9qL`)."""
    seen = 0
    wordy = 0
    for cell in cells:
        if not isinstance(cell, str):
            raise TypeError("synthtwin reads a table's cells as text only.")
        if not cell:
            continue
        seen = seen + 1
        words = 0
        run = 0
        longest = 0
        for character in cell + " ":
            if _is_space(character):
                if longest >= 2:
                    words = words + 1
                run = 0
                longest = 0
                continue
            run = run + 1 if _is_letter(character) and not _is_digit(character) else 0
            longest = max(longest, run)
        if words >= 3:
            wordy = wordy + 1
    return seen > 0 and wordy * 2 >= seen


def _laid_literals(key: str) -> bool:
    """Whether every run of letters a key template keeps as written reads as a record number's own letters -- a single
    letter, capitals of at most five letters, small letters of at most three (`M`, `DEV`, `HOSP`, `rec`) -- never a word
    written as a name is (`Brooks`, `Oak`), and no two runs of two letters or more stand with only spaces between
    them, as a street's name and its suffix do (`OAK ST`)."""
    word_before = False
    for part in _parts_of(key):
        if part[:1] != _LIT:
            word_before = False
            continue
        text = part[1:]
        if text and all(_is_space(character) for character in text):
            continue
        run = ""
        for character in text + "\x00":
            if _is_letter(character) and not _is_digit(character):
                run = run + character
                continue
            if len(run) > 1:
                capitals = all("A" <= letter <= "Z" for letter in run)
                small = all("a" <= letter <= "z" for letter in run)
                if not ((capitals and len(run) <= 5) or (small and len(run) <= 3)):
                    return False
            run = ""
        letters = [character for character in text if _is_letter(character) and not _is_digit(character)]
        whole_word = len(letters) > 1 and len(letters) == len(text)
        if whole_word and word_before:
            return False
        word_before = whole_word
    return True


def _key_level(cell: object) -> str:
    """A key cell read as the description's key blocks name a level: trimmed and lower-cased."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.strip().lower()


def _level_rows(key_cells: "list[str]", levels: object) -> "dict[str, list[int]]":
    """The rows of each level of ``levels`` (a key read trimmed and lower-cased, as the description's key blocks name
    their levels), in row order."""
    rows_of: "dict[str, list[int]]" = {}
    for row in range(len(key_cells)):
        level = _key_level(key_cells[row])
        if isinstance(levels, (dict, set, frozenset)) and level in levels:
            if level not in rows_of:
                rows_of[level] = []
            rows_of[level] += [row]
    return rows_of


def keyed_entry(cells: "list[str]", key_cells: "list[str]", levels: "set[str]", keep: "list[str]",
                persons: "list[int] | None", floor: int) -> "dict[str, object] | None":
    """The entry of a keyed value column whose key blocks ``levels`` the description holds as record numbers (lane
    CAT-C, `MODE_KEYED`): for each such level, the identifier entry of its rows' real cells (`entry_of`, a filter of
    its real values and its templates' places over every row among them), or, for a level of words (`wordy`), the
    entry of a person's details at its real cells' lengths (lane CAT-D); None where no level keeps one. The real
    cells are read here, inside, and only the zone's model of them is returned. Raises TypeError for a cell that is
    not text; nothing else."""
    if len(key_cells) != len(cells):
        return None
    rows_of = _level_rows(key_cells, levels)
    held: "dict[str, object]" = {}
    for level in sorted(rows_of):
        rows = rows_of[level]
        level_cells = [cells[row] for row in rows]
        level_persons = [persons[row] for row in rows] if persons is not None and len(persons) == len(cells) else None
        # ...A LEVEL OF WORDS (lane CAT-D: a questionnaire's free-text answers, held for want of an answer) is written as
        # a column of words held as record numbers is (lane CAT-C): a person's details at its real cells' lengths, every
        # word made up but its layout's, never by a record number's layout; its twin had held filler on every row.
        if wordy(level_cells):
            worded = entry_of(level_cells, MODE_DETAIL, keep, level_persons, floor, None, True, True)
            if worded is not None and worded["style"] == "words" and "real_lengths" in worded:
                held[level] = worded
                continue
        # ...and each level's rare layouts that keep no letter as written (lane CAT-D: a pressure written `99/64` on
        # seven of a key's 36 rows, beside `127/51`), so no row of it stays the description's filler.
        found = entry_of(level_cells, MODE_IDENTIFIER, keep, level_persons, floor, None, True, False, False, True)
        # ...a level written in its layout keeps its filter, and a level no template is kept for its guard alone
        # (release 38's outside review, item 2), so no block's key is a real key of another (`_zone_filters`).
        if found is not None and ("filter" in found or "guard" in found):
            held[level] = found
    if not held:
        return None
    return {"mode": MODE_KEYED, "levels": held}


def _entry_written(entry: "dict[str, object]", filters: "list[dict[str, object]]", name: str, cells: "list[str]",
                   seed: int, fixed: "FixedFacts | None" = None) -> "list[str] | None":
    """`write_column`'s writing of one entry, the zone's filters and what the description fixes handed in."""
    if _numbers_not_counted(entry) or _pairs_not_counted(entry):
        # ...A RECORD VERSION 0.1.0 WROTE may hold the numbers of one person, or two words only one person writes side by
        # side: the column keeps the description's own cells.
        return None
    writer = _writer_of(entry, _stream(seed, name, "text"), filters)
    _fixed_into(writer, fixed)
    if writer.mode == MODE_HELD:
        return _held_filled(writer, cells, name, seed)
    if writer.style != "words" and not writer.keys:
        return None
    if writer.mode == MODE_IDENTIFIER and _kept_as_described(entry):
        # ...A RECORD WRITTEN BEFORE LANE HIPAAFIX-2 keeps no filter of its column's real runs, and a filter of them
        # this release could not hold is withheld: a key drawn from such an entry could hold a real ZIP code or a real
        # record number inside it, so the column keeps the description's own cells, off its own real keys by their
        # construction -- each one a real key of ANY record-number column of the table may be drawn again in its own
        # form, as release 40h wrote such a column off them (`_described_kept`; Codex's review of release 40i, item 4).
        return _described_kept(writer, cells)
    if writer.mode == MODE_IDENTIFIER and writer.filters:
        if _already_in_layout(writer, cells):
            return None
    elif writer.mode == MODE_IDENTIFIER and (_already_written(writer, cells) or _wider_than_real(writer, cells)):
        return None
    counts: "dict[str, int]" = {}
    for row in range(len(cells)):
        cell = _text(cells[row])
        if cell in writer.keep or not parsing.trimmed(cell):
            continue
        counts[cell] = (counts[cell] if cell in counts else 0) + 1
    aliases: "dict[str, list[str]]" = {}
    if writer.filters:
        # ...ONE PERSON IS ONE KEY: every value of the description's twin is held by its merged key, so no key written
        # anew is one person with a value left as it is; and the values one merged key writes several ways (a fold
        # collision) are left as that twin wrote them, so they stay one person -- but only where none of them may be
        # a real key read every way (`may_be_real`): a twin that wrote one so is written anew, value by value.
        # ...AND ONE THAT MAY BE IS WRITTEN ANEW AS ONE PERSON (release 38's outside review, item 8: `M62000` and
        # `m62000` came out `M69219` and `m65229`, so 1,000 persons read 1,001): its commonest spelling is written
        # anew for every row of the group, and each other spelling takes that new key in its own case, marks and
        # leading noughts (`_variant_of`).
        merged_of: "dict[str, list[str]]" = {}
        for cell in counts:
            merged = parsing.merged_key(cell)
            if merged not in merged_of:
                merged_of[merged] = []
            merged_of[merged] += [cell]
        for merged in merged_of:
            writer.merged |= {merged}
            group = merged_of[merged]
            if len(group) > 1 and not _any_may_be_real(writer, group):
                for cell in group:
                    del counts[cell]
            elif len(group) > 1:
                first = sorted((-counts[cell], cell) for cell in group)[0][1]
                aliases[first] = [cell for cell in group if cell != first]
                for cell in aliases[first]:
                    counts[first] = counts[first] + counts[cell]
                    del counts[cell]
    if not counts:
        return None
    for cell in writer.keep:
        writer.written |= {cell}
        writer.folded |= {parsing.folded(cell)}
    if "list" in writer.entry:
        listed = _listed(writer, counts)
        return [listed[cell] if cell in listed else cell for cell in cells]
    if writer.mode == MODE_DETAIL and writer.style == "words":
        if not writer.keys:
            return None
        detailed = _detail_written(writer, counts)
        return [detailed[cell] if cell in detailed else cell for cell in cells]
    total = sum(counts[cell] for cell in counts)
    lengths = [len(cell) for cell in counts]
    words = [parsing.token_count(cell) for cell in counts]
    bounds = (min(lengths), max(lengths), min(words), max(words))
    keys, budgets = _budgets(writer, total)
    # ...each template's keys owed, near enough: the column's different values in its share of the rows.
    for at in range(len(keys)):
        if keys[at]:
            writer.needed[keys[at]] = (len(counts) * budgets[at]) // max(1, total) + 1
    # The commonest values first, a tie by the value: the same values and counts are written alike whatever rows hold
    # them (a key column the keyed zone dealt and the same column it did not).
    order = [cell for _count, cell in sorted((-counts[cell], cell) for cell in counts)]
    renamed: "dict[str, str]" = {}
    assigned: "dict[str, str]" = {}
    left = [budget for budget in budgets]
    # ONE VALUE AT EACH END: the first value of the column's least length, of its greatest, of its fewest words and of
    # its most is written to keep that end; every other value's length is its template's own (`_value_for`).
    anchors: "dict[str, tuple[int, ...]]" = {}
    for wanted_at in range(4):
        for cell in order:
            measure = len(cell) if wanted_at < 2 else parsing.token_count(cell)
            if measure == bounds[wanted_at]:
                anchors[cell] = (anchors[cell] if cell in anchors else ()) + (wanted_at,)
                break
    free_lengths = typing.cast("list[int]", writer.entry["free_lengths"]) if "free_lengths" in writer.entry else []
    worn = _worn_templates(writer, keys, order)
    worn_places = {worn[cell] for cell in worn}
    # ...each worn template's rows left to the real rows that wear it (lane CAT-C, `_worn_room`).
    worn_room = _worn_room(writer, keys, worn, counts) if writer.filters else []
    # ...the person's own column leaving room for the rows its placeholder members take at the end (lane CAT-D).
    _members_room(writer, keys, worn, counts, worn_room)
    # ...and no value written wider into a layout the description counted in a worn one (`_counted_elsewhere`).
    absorbed = _counted_elsewhere(writer, keys, worn_places, worn_room) if worn_room else set()
    for cell in order:
        place = 0
        for at in range(len(keys)):
            if left[at] > left[place]:
                place = at
        # ...A RECORD NUMBER THE DESCRIPTION'S TWIN WROTE IN A REAL TEMPLATE STAYS IN IT (lane TEXTZONE): that twin
        # holds the published count of each layout exactly, so a value keeps its layout, and a value it wrote in no
        # real template (wider than the real) goes to a template none of its values wears (`_worn_templates`).
        if cell in worn:
            place = worn[cell]
        elif worn:
            spare = [at for at in range(len(keys)) if at not in worn_places]
            if writer.filters:
                # ...A VALUE WRITTEN WIDER GOES ONLY WHERE A TEMPLATE'S TWIN ROWS STAY AT OR UNDER THE REAL ROWS THAT
                # WEAR IT (lane CAT-C), a template none of the twin's values wears first: the description's twin moved
                # some values of a crowded layout wider (an NPI's 979 of 20,000), which go back; a member of a layout
                # it publishes none of (a warehouse's `-1`) goes to that layout while its real rows leave room, and
                # beside layouts the twin already fills stays as written, so no layout's count passes the real one.
                # ...a template of the value's own class first (figures alone or not), as the description's twin
                # widens a value in its own kinds.
                figures = parsing.is_digit_text(parsing.trimmed(cell))
                roomy = [at for at in range(len(keys))
                         if keys[at] and worn_room[at] >= counts[cell] and at not in absorbed]
                if not roomy:
                    # ...and where none has room, a template no twin value wears takes it all the same, its count
                    # being one the description's twin moved (a worn one holds a published count exactly).
                    roomy = [at for at in spare if keys[at] and at not in absorbed]
                if not roomy and _any_may_be_real(writer, [cell]):
                    # ...and a value that would stay as written though it may be a real key of ANY record-number
                    # column of the table (that twin kept it off its own column's alone: a patient number written
                    # wider into the encounter numbers' width) is written anew in a template all the same.
                    roomy = [at for at in range(len(keys)) if keys[at]]
                if not roomy:
                    continue
                place = sorted((_figures_alone(writer, keys[at]) != figures, at in worn_places, -worn_room[at], at)
                               for at in roomy)[0][3]
                worn_room[place] = worn_room[place] - counts[cell]
            elif spare:
                place = sorted((-left[at], at) for at in spare)[0][1]
        key = keys[place]
        kept_length = 0
        if key and not _slotted(writer, key) and _used_once(writer, key):
            if writer.mode == MODE_FREE and writer.style == "words" and "free" in writer.entry:
                # ...A SENTENCE MANY PEOPLE WRITE WHOLE (a template of one value, `Lungs clear to auscultation
                # bilaterally.`, written once already) keeps its rows' length: the value is drawn from the chain at
                # the template's own length (lane CAT-D: such values had gone to the longest templates, and the
                # zoo's notes' 10th percentile of length read 122 against the real 81).
                kept_length = len(_joined([part[1:] for part in writer.parts[key]], ""))
                key = ""
            else:
                others = [at for at in range(len(keys)) if keys[at] == "" or _slotted(writer, keys[at])
                          or not _used_once(writer, keys[at])]
                if others:
                    place = sorted((-left[at], at) for at in others)[0][1]
                    key = keys[place]
        left[place] = left[place] - counts[cell]
        target = 0
        if kept_length:
            target = min(bounds[1], max(bounds[0], kept_length))
        elif not key and free_lengths and writer.mode == MODE_FREE:
            drawn_length = free_lengths[_below(writer.state, len(free_lengths))]
            target = min(bounds[1], max(bounds[0], int(f"{drawn_length}")))
        renamed[cell] = _value_for(writer, cell, key, bounds, anchors[cell] if cell in anchors else (), target)
        if kept_length and renamed[cell] != cell and parsing.token_count(renamed[cell]) < bounds[2]:
            # ...but never fewer words than the column's fewest: such a draw is let go and the value drawn at a length
            # the free cells hold, as before.
            writer.written -= {renamed[cell]}
            writer.folded -= {parsing.folded(renamed[cell])}
            drawn_length = free_lengths[_below(writer.state, len(free_lengths))] if free_lengths else len(cell)
            renamed[cell] = _value_for(writer, cell, "", bounds, anchors[cell] if cell in anchors else (),
                                       min(bounds[1], max(bounds[0], int(f"{drawn_length}"))))
        # ...A TEMPLATE WITH NO FRESH VALUE LEFT (a short one, `<n>m`, most of whose values are published levels)
        # hands the value to the others, the most rows still owed first.
        if renamed[cell] == cell and key:
            for _left, at in sorted((-left[other], other) for other in range(len(keys)) if keys[other] != key):
                if keys[at] and not _slotted(writer, keys[at]) and _used_once(writer, keys[at]):
                    continue
                # ...a record number handed on only to a template its rows leave room in (lane CAT-C, `_worn_room`).
                if worn_room and worn and cell not in worn and worn_room[at] < counts[cell]:
                    continue
                renamed[cell] = _value_for(writer, cell, keys[at], bounds, (), target)
                if renamed[cell] != cell:
                    key = keys[at]
                    left[at] = left[at] - counts[cell]
                    if worn_room and worn:
                        worn_room[at] = worn_room[at] - counts[cell]
                    break
        # ...AND A VALUE NO TEMPLATE HAD A FRESH KEY FOR STAYS AS WRITTEN ONLY WHERE IT MAY BE NO REAL KEY (lane CAT-C):
        # the description's twin kept it off its own column's keys alone (a patient number of one to four figures,
        # every short layout full, written wider into the encounter numbers' five), so one that may be a real key of
        # any record-number column is drawn again in its own spelling's form (`_drawn_in_its_form`).
        if renamed[cell] == cell and writer.filters and _any_may_be_real(writer, [cell]):
            renamed[cell] = _drawn_in_its_form(writer, cell)
        assigned[cell] = key
    if writer.style == "words" and writer.mode == MODE_FREE:
        _balanced(writer, counts, renamed, assigned, bounds, anchors)
    for first in aliases:
        for cell in aliases[first]:
            renamed[cell] = _variant_of(renamed[first], cell) if first in renamed and renamed[first] != first else cell
            # ...a spelling made anew, or left as written, that a filter may hold read every way (a number's other form
            # among them: `11.2E+01` is the real key `112` of a column beside) is written as the group's new key itself,
            # which cleared every filter and is one person with it (release 39's outside review, item 1).
            if first in renamed and renamed[cell] != renamed[first] and _any_may_be_real(writer, [renamed[cell]]):
                renamed[cell] = renamed[first]
    written: "list[str]" = []
    for cell in cells:
        written += [renamed[cell] if cell in renamed else cell]
    return written


def _significant(text: str) -> "list[int]":
    """The places of a key's characters its merged key keeps (`parsing.merged_key`): its letters, every character past
    ASCII, and each figure but the noughts a run of figures opens with (a run of noughts alone keeps its last)."""
    places: "list[int]" = []
    at = 0
    while at < len(text):
        character = text[at:at + 1]
        if _is_digit(character):
            end = at
            while end < len(text) and _is_digit(text[end:end + 1]):
                end = end + 1
            start = at
            while start < end - 1 and text[start:start + 1] == "0":
                start = start + 1
            places += list(range(start, end))
            at = end
            continue
        if _is_ascii_letter(character) or ord(character) > 127:
            places += [at]
        at = at + 1
    return places


def _variant_of(new: str, old: str) -> str:
    """A key written anew for a merged group (``new``), spelled as the group's other spelling ``old`` is: old's
    characters, each one its merged key keeps replaced in turn by the new merged key's, a letter in old's case at that
    place, so its marks and the noughts its runs open with stand and the two spellings stay one person; ``new`` itself
    where the two merged keys are not as long or the result does not read as ``new``'s merged key."""
    target = parsing.merged_key(new)
    places = _significant(old)
    if len(places) != len(target):
        return new
    chars = [old[at:at + 1] for at in range(len(old))]
    for place in range(len(places)):
        wanted = target[place:place + 1]
        here = chars[places[place]]
        chars[places[place]] = _capital(wanted) if "A" <= here <= "Z" else wanted
    found = _joined(chars, "")
    return found if parsing.merged_key(found) == target and found != new else new


def _balanced(writer: _Writer, counts: "dict[str, int]", renamed: "dict[str, str]", assigned: "dict[str, str]",
              bounds: "tuple[int, int, int, int]", anchors: "dict[str, tuple[int, ...]]") -> None:
    """THE COLUMN'S LENGTH IN ALL KEPT: the values written anew, taken together, as long as the description's twin's.

    The description publishes a free-text column's average length, and
    where its values are each held once it holds it exactly. The new
    values' lengths are their templates' own, so their sum lands near
    the old one, not on it; values held by fewest rows (a value at the
    column's ends' anchors aside) are then drawn again, each one step
    longer or shorter in its own template and never past an end, until
    the sums agree or `BALANCE_TRIES` draws are spent.
    """
    shortest, longest, fewest, most = bounds
    gap = 0
    for cell in counts:
        gap = gap + counts[cell] * (len(cell) - len(renamed[cell]))
    if gap == 0:
        return
    order = [cell for _count, _length, cell in sorted((counts[cell], len(cell), cell) for cell in counts)]
    order = order + order + order
    spent = 0
    for cell in order:
        if gap == 0 or spent >= BALANCE_TRIES:
            return
        count = counts[cell]
        key = assigned[cell] if cell in assigned else ""
        old = renamed[cell]
        if count > abs(gap) or old == cell or (key and not _slotted(writer, key)) or cell in anchors:
            continue
        wanted_class = _class_of(old)
        step = 1 if gap > 0 else -1
        if not key:
            # A cell of the chain is cut at any length: it takes as much of the gap as stays inside the ends.
            reach = max(1, len(old) // 10)
            room = (longest - len(old)) if gap > 0 else (len(old) - shortest)
            step = step * max(0, min(abs(gap) // count, reach, room))
            if step == 0:
                continue
        for _attempt in range(8):
            spent = spent + 1
            drawn = _cell_of(writer, key) if key else _free_drawn(writer, len(old) + step)
            found = _class_of(drawn)
            if (len(drawn) != len(old) + step or not _fresh(writer, drawn) or found[0] != wanted_class[0]
                    or found[1] != wanted_class[1] or not shortest <= len(drawn) <= longest
                    or not fewest <= found[2] <= most):
                continue
            if len(old) <= FRESH_CAP:
                writer.written -= {old}
                writer.folded -= {parsing.folded(old)}
            renamed[cell] = _take(writer, drawn)
            gap = gap - count * step
            break


def _worn_templates(writer: _Writer, keys: "list[str]", cells: "list[str]") -> "dict[str, int]":
    """For a column of record numbers, each different value of the description's twin that already wears one of the
    zone's templates (its runs read as the real cells' are), and that template's place in ``keys``; nothing for words."""
    worn: "dict[str, int]" = {}
    if writer.style == "words":
        return worn
    for cell in cells:
        if _holds_a_mark(cell):
            continue
        key, _runs = _run_key(run_tokens(cell, writer.style), writer.kept)
        for at in range(len(keys)):
            if keys[at] == key:
                worn[cell] = at
    return worn


def _figures_alone(writer: _Writer, key: str) -> bool:
    """Whether a key template writes figures alone: runs of figures and nothing else."""
    for part in writer.parts[key]:
        if part[:1] == _LIT or part[1:2] != "d":
            return False
    return True


def _counted_elsewhere(writer: _Writer, keys: "list[str]", worn_places: "set[int]", room: "list[int]") -> "set[int]":
    """The templates no twin value wears whose layouts the description counted in a worn one (the 2,000,000-row proof
    of release 38): their places in ``keys``.

    A layout too small to name is counted in the column's commonest
    published one (rule A1 of the description, `taxonomy.
    a1_census_is_absorbed`), so the description's twin writes its rows in
    that layout and the template there is worn by more twin rows than real
    rows wear it, by about those rows. A template no twin value wears, of
    no more real rows than that excess (and the sampling's rounding:
    `SAMPLE_CAP` rows read at an even stride, so each template's rows are
    known to a stride), is such a layout: a value the description's twin
    wrote wider (a crowded layout's) put there would be counted in the
    commonest layout again by validate, past its published count -- the
    proof's record-number column held 34,654 of them, 1.7 per cent of its
    rows. Nothing where no worn template holds more twin rows than real.
    Determinism: a fixed function of its arguments; no draw."""
    over = 0
    for at in sorted(worn_places):
        if at < len(room) and room[at] < 0:
            over = over - room[at]
    if over <= 0:
        return set()
    read = int(f"{writer.entry['read']}") if "read" in writer.entry else 0
    values = int(f"{writer.entry['values']}") if "values" in writer.entry else 0
    stride = (values + read - 1) // read if 0 < read < values else 0
    slack = stride * len(keys)
    return {at for at in range(len(keys)) if keys[at] and at not in worn_places and 0 < room[at] <= over + slack}


def _worn_room(writer: _Writer, keys: "list[str]", worn: "dict[str, int]", counts: "dict[str, int]") -> "list[int]":
    """For each template of ``keys``, the real rows that wear it (its rows among the rows read, scaled to every value
    row) less the twin's rows whose value already wears it; nought for the chain's ''."""
    read = int(f"{writer.entry['read']}") if "read" in writer.entry else 0
    values = int(f"{writer.entry['values']}") if "values" in writer.entry else 0
    room: "list[int]" = []
    for key in keys:
        rows = int(f"{writer.templates[key]['rows']}") if key else 0
        room += [(rows * values) // read if read > 0 else rows]
    for cell in worn:
        room[worn[cell]] = room[worn[cell]] - counts[cell]
    return room


def _members_room(writer: _Writer, keys: "list[str]", worn: "dict[str, int]", counts: "dict[str, int]",
                  room: "list[int]") -> None:
    """In the person's own column (`members_person`), the rows its placeholder members will take, given back to the
    room of the template the twin's values wear most (lane CAT-D).

    The person census deals each person's rows after this zone, and the
    members are then written on the persons whose rows are nearest theirs
    (`members_dealt`), persons this zone wrote in the column's commonest
    layout: so that layout holds the members' rows now and will not, and a
    value the description's twin wrote wider (a warehouse key of seven
    figures beside six-figure keys and their `-1` member) has room to go back.
    Any other column, and an entry without members, is left as it is."""
    members = _members_held(writer.entry)
    if not room or not worn or not members or "members_person" not in writer.entry \
            or writer.entry["members_person"] is not True:
        return
    rows_worn = [0 for _key in keys]
    for cell in worn:
        rows_worn[worn[cell]] = rows_worn[worn[cell]] + counts[cell]
    ranked = sorted((-rows_worn[at], at) for at in range(len(keys)) if keys[at])
    if ranked:
        room[ranked[0][1]] = room[ranked[0][1]] + sum(rows for rows, _member in members)


def _slotted(writer: _Writer, key: str) -> bool:
    """Whether a template holds a slot (one without slots is one value, written once)."""
    return len(typing.cast("list[object]", writer.templates[key]["slots"])) > 0


def _used_once(writer: _Writer, key: str) -> bool:
    """Whether a template without slots has had its one value written."""
    template_text = ""
    for part in writer.parts[key]:
        template_text = template_text + part[1:]
    return template_text in writer.written


def _wider_than_real(writer: _Writer, cells: "list[str]") -> bool:
    """Whether every key of the description's twin is longer than every real key: those keys are off the real by their
    width alone, and a twin linked to this table joins it only by keys that clear that width (`inside_links.link`
    refuses a linked twin's key shorter than the bound), so the zone leaves them as they are."""
    longest = writer.entry["longest"] if "longest" in writer.entry else None
    if not isinstance(longest, int) or isinstance(longest, bool):
        return False
    shortest = -1
    for cell in cells:
        text = _text(cell)
        if not parsing.trimmed(text) or text in writer.keep:
            continue
        shortest = len(text) if shortest < 0 else min(shortest, len(text))
    return shortest > longest


def _already_written(writer: _Writer, cells: "list[str]") -> bool:
    """Whether every cell of a key column already wears a template and keeps its rules (the zone then leaves it)."""
    seen = 0
    for cell in cells:
        text = _text(cell)
        if not parsing.trimmed(text) or text in writer.keep or _holds_a_mark(text):
            continue
        seen = seen + 1
        if seen > 2000:
            break
        key, runs = _run_key(run_tokens(text, writer.style), writer.kept)
        if key not in writer.templates:
            return False
        template = writer.templates[key]
        slots = typing.cast("list[dict[str, object]]", template["slots"])
        if template["luhn"] is True and not _luhn_ok(_joined_digits(runs)):
            return False
        if template["ipv4"] is True and any(int(written) > 255 for _kind, written in runs):
            return False
        for place in range(len(slots)):
            # A place of a run of hexadecimal or base 64 that the real writes in four characters or fewer is a rule of
            # the layout (a UUID's version and variant); a run of figures' narrow places are the range of numbers
            # issued, which the description's twin keeps off the real on purpose (its rules, a check figure and an
            # IPv4 address's bound, are read above).
            if f"{slots[place]['class']}" not in ("h", "b"):
                continue
            alphabets = typing.cast("list[str]", slots[place]["places"]) if "places" in slots[place] else []
            written = runs[place][1]
            for spot in range(min(len(alphabets), len(written))):
                if 1 <= len(alphabets[spot]) <= 4 and written[spot] not in alphabets[spot]:
                    return False
    return True


def _kept_as_described(entry: object) -> bool:
    """Whether a record-number column's entry keeps the description's own cells (`_described_kept`): its runs withheld
    (`RUNS_WITHHELD`), or a record an earlier release wrote, which keeps no filter of them, one of whose templates holds
    a run another key may be read in (`_runs_exposed`)."""
    state = _runs_state(entry)
    if state == "withheld":
        return True
    if state != "unread" or not isinstance(entry, dict) or "templates" not in entry:
        return False
    templates = entry["templates"]
    if not isinstance(templates, dict):
        return False
    for key in templates:
        if _runs_exposed(key):
            return True
    return False


def kept_as_described(zone: object, name: str) -> bool:
    """Whether the zone keeps a column of record numbers as the description's own twin writes it (`_kept_as_described`),
    each value a real key of any record-number column of the table may be drawn again in its own form. Raises
    `TextError` for a zone of another version."""
    entries = _entries(zone)
    entry = entries[name] if name in entries else None
    return isinstance(entry, dict) and "mode" in entry and entry["mode"] == MODE_IDENTIFIER and _kept_as_described(entry)


def _described_kept(writer: _Writer, cells: "list[str]") -> "list[str] | None":
    """The description's own twin's cells of a column kept as described (`_kept_as_described`), each different value a
    real key of any record-number column of the table may be -- read every way it is one person, `may_be_real` -- drawn
    again in its own form (`_drawn_in_its_form`), the values one merged key writes several ways kept one person
    (`_variant_of`); None where no value is. Determinism: the writer's stream alone."""
    if not writer.filters:
        return None
    counts: "dict[str, int]" = {}
    for cell in cells:
        text = _text(cell)
        if text in writer.keep or not parsing.trimmed(text):
            continue
        counts[text] = (counts[text] if text in counts else 0) + 1
        if len(text) <= FRESH_CAP:
            writer.written |= {text}
            writer.folded |= {parsing.folded(text)}
        writer.merged |= {parsing.merged_key(text)}
    groups: "dict[str, list[str]]" = {}
    for text in sorted(counts):
        merged = parsing.merged_key(text)
        if merged not in groups:
            groups[merged] = []
        groups[merged] += [text]
    renamed: "dict[str, str]" = {}
    for merged in sorted(groups):
        group = groups[merged]
        if not _any_may_be_real(writer, group):
            continue
        first = sorted((-counts[text], text) for text in group)[0][1]
        renamed[first] = _drawn_in_its_form(writer, first)
        for text in group:
            if text != first:
                variant = _variant_of(renamed[first], text) if renamed[first] else ""
                renamed[text] = renamed[first] if variant and _any_may_be_real(writer, [variant]) else variant
    if not renamed:
        return None
    return [renamed[_text(cell)] if _text(cell) in renamed else cell for cell in cells]


def _held_filled(writer: _Writer, cells: "list[str]", name: str, seed: int) -> "list[str] | None":
    """A held column's blank cells filled, as many as the real column held values the description held."""
    blanks = [row for row in range(len(cells)) if not parsing.trimmed(_text(cells[row]))]
    present = len(cells) - len(blanks)
    real_present = int(f"{writer.entry['present']}")
    wanted = min(len(blanks), max(0, real_present - present))
    if wanted <= 0 or not writer.keys:
        return None
    state = _stream(seed, name, "held rows")
    chosen = [row for row in blanks]
    for place in range(wanted):
        other = place + _below(state, len(chosen) - place)
        chosen[place], chosen[other] = chosen[other], chosen[place]
    filled = [cell for cell in cells]
    keys, budgets = _budgets(writer, wanted)
    queue: "list[str]" = []
    for place in range(len(keys)):
        for _row in range(budgets[place]):
            queue += [keys[place]]
    for at in range(len(queue)):
        other = at + _below(writer.state, len(queue) - at)
        queue[at], queue[other] = queue[other], queue[at]
    for place in range(wanted):
        key = queue[place] if place < len(queue) else writer.keys[0]
        # ...never a real value few people hold (lane FIXG1, plan P4-D602): drawn again up to `TRIES` times, the cell
        # left blank, as the description's twin wrote it, where every draw is one.
        drawn = ""
        for _attempt in range(TRIES):
            drawn = _cell_of(writer, key) if key else _free_drawn(writer, 12)
            if not _rare_hit(writer, drawn) and not _tells_of_few(writer, drawn):
                break
            drawn = ""
        if drawn:
            filled[chosen[place]] = drawn
    return filled


def _rare_hit(writer: _Writer, text: str) -> bool:
    """Whether the entry's filter of the real values few people hold may hold a value, as written or folded (lane
    FIXG1, plan P4-D602); False where the entry keeps no such filter (a record written before it). Raises `TextError`
    for a damaged filter."""
    rare = writer.entry["rare"] if "rare" in writer.entry else None
    return isinstance(rare, dict) and (_filter_holds(rare, text) or _filter_holds(rare, parsing.folded(text)))


# -- the values few people hold, never written as they stand (lane FIXG1, plan P4-D602) ------------------------------
#
# WHY. The tool's own rule, said on its screens and in its pages, is that a value fewer than the smallest group's
# people hold is never shown. Round 3 of the public-data trials (a public perioperative record; class G4) found it held
# for the description and broken in the twin drawn from the inside record: 404 real device descriptions, each held by
# fewer than 11 patients, filled 46 per cent of a device table's twin, written again by the record's carried spellings;
# and on invented tables a label's tail templates spelled real rare values again, slot by slot from their real census,
# and a pool's stand-ins can equal one (`Y` beside a published `N`). Each of those roads is closed where it writes; THIS
# ZONE IS THE LAST GUARD for any road a later lane opens: a filter, a label or text column at a time, of the column's
# real values fewer than the floor's people hold (`rare_values_entry`, the published spellings and missing spellings
# none of them), and the finished twin's cells the filter may hold are written again, one value for one, as a made-up
# spelling of the same kind that no published spelling, no other value of the twin column and none of the filter's is
# (`rare_values_replaced`). A filter has no false silence: a real value it holds always reads as held; a value it never
# held reads so only by its rare false alarm, and is then made up too.

RARE_ZONE = "rare"
RARE_VERSION = 1
# The spellings of a value's own walk read for its replacement, and the endings tried after them.
RARE_WALKED = 64
RARE_ENDINGS = 999


def rare_values_entry(cells: "list[str]", keep: "list[str]", persons: "list[int] | None",
                      floor: int, numbers: bool = True) -> "dict[str, object]":
    """One column's entry of the rare zone: the filter of its real values fewer than ``floor`` different people hold
    that hold a part few people write or a detail (`_rare_values_filter`: ``persons`` each row's person, each row its
    own where None; ``keep`` the published and missing spellings, never in it). The real cells are read here, inside,
    and only the filter is returned.

    ``numbers`` False (a column whose description counts numbers among its labels, `n_numeric`): no value that reads
    as a number is set. Those cells of the twin are the description's own pool of numbers (method G8.3a to c), drawn
    and validated as numbers -- their mean and their forms -- and a made-up number equal to a real one by chance is
    the stated limit of plan P4-D244 (K-HZ-17), not a value read from the table: numbers are no label (the owner's
    ruling of 2026-11-15). Measured: an assay with censoring marks (`<0.5`, `>50`, 330 different values of one
    decimal) had its pooled numbers written again, wider than any the column writes, and validation missed the
    label's forms. Rules (1) to (3) of plan P4-D602 still keep every number read from the table out. Raises
    TypeError for a cell that is not text; no I/O."""
    return _rare_values_filter(cells, keep, persons, floor, numbers)


def rare_zone_of(entries: "dict[str, dict[str, object]]") -> "dict[str, object]":
    """The rare zone of a record: its version and each column's filter."""
    return {"version": RARE_VERSION, "columns": entries}


def _rare_entries(zone: object) -> "dict[str, dict[str, object]]":
    if not isinstance(zone, dict) or "version" not in zone or zone["version"] != RARE_VERSION or "columns" not in zone:
        raise TextError("The inside record's rare zone is of another version; the twin keeps its cells.")
    columns = zone["columns"]
    if not isinstance(columns, dict):
        raise TextError("The inside record's rare zone is damaged; the twin keeps its cells.")
    return typing.cast("dict[str, dict[str, object]]", columns)


def rare_columns(zone: object) -> "tuple[str, ...]":
    """The columns the rare zone guards, in name order. Raises `TextError` for a zone of another version."""
    return tuple(sorted(_rare_entries(zone)))


def _rare_held(filtered: "dict[str, object]", text: str) -> bool:
    """Whether a column's filter of its rare values may hold a value, as written or folded."""
    return _filter_holds(filtered, text) or _filter_holds(filtered, parsing.folded(text))


def rare_may_hold(zone: object, name: str, text: str) -> bool:
    """Whether the rare zone's filter of a column may hold a value (`_rare_held`), for a number another column is to
    lend it (lane SAME, `cli._identities_held`); False where the zone guards no such column. Raises `TextError` for a
    zone of another version or a damaged filter; no I/O."""
    entries = _rare_entries(zone)
    return name in entries and _rare_held(entries[name], text)


def _number_class(text: str) -> bool:
    """Whether a spelling reads as a number (its kind kept by a replacement: a code of figures stays figures)."""
    return parsing.parse_number(parsing.trimmed(text)) is not None


def worn_as(made: str, name: str) -> str:
    """A made-up spelling in another spelling's case and spaces: each English letter turned to the case of the letter
    at its place where both are as long, else to the case all the other's English letters share; its spaces before
    and after kept. Only English letters are turned (`_capital`, `_small`), so the result folds as ``made`` does.
    Raises TypeError for a spelling that is not text; no I/O."""
    if not isinstance(made, str):
        raise TypeError("internal check: a spelling is text")
    if not isinstance(name, str):
        raise TypeError("internal check: a spelling is text")
    body = parsing.trimmed(name)
    core = parsing.trimmed(made)
    uppers = 0
    lowers = 0
    for character in body:
        if _is_capital(character):
            uppers = uppers + 1
        elif _is_small(character):
            lowers = lowers + 1
    worn = ""
    for at in range(len(core)):
        character = core[at]
        model = body[at] if len(body) == len(core) else ""
        upper_wanted = _is_capital(model) if model else (uppers > 0 and lowers == 0)
        lower_wanted = _is_small(model) if model else (lowers > 0 and uppers == 0)
        if upper_wanted:
            character = _capital(character)
        elif lower_wanted:
            character = _small(character)
        worn = worn + character
    start = len(name) - len(name.lstrip())
    end = len(name.rstrip())
    return name[:start] + worn + name[end:]


def worn_apart(made: str, spellings: "list[str]") -> "list[str] | None":
    """Each of one level's spellings wearing ``made``, every one kept apart from the others; None where ``made`` holds
    too few English letters to keep them apart.

    Landing 40l (the outside review's item 10 on lane FIXG1's stand-ins): the
    spellings of one level differ in their case and their outer spaces
    (`parsing.folded`), and `worn_as` gives a made-up spelling of another
    length the case all of a spelling's English letters share, or none, so
    `AB0`, `Ab0`, `aB0` and `ab0` wearing `AB01` were written `AB01`,
    `AB01`, `AB01` and `ab01`: two spellings where the description counts
    four, and the twin missed them. Where `worn_as` keeps the spellings
    apart, its spellings stand (no twin byte moves); else each English
    letter of ``made`` takes the case of the spelling's own English letter
    of the same rank, those past the spelling's last its case
    (`_worn_by_rank`: `Ab0` wears `Ab01`); else the spellings, in their
    order, take the first patterns of capitals over ``made``'s English
    letters that no spelling before them took, each keeping its own outer
    spaces. Guarantees: as long as ``spellings`` and in its order, each
    folding onto ``made``, every one different where not None; a fixed
    function of the two. Raises TypeError for a spelling that is not text;
    no I/O.
    """
    plain = [worn_as(made, spelling) for spelling in spellings]
    if _apart(plain):
        return plain
    ranked = [_worn_by_rank(made, spelling) for spelling in spellings]
    if _apart(ranked):
        return ranked
    core = parsing.trimmed(made)
    places: "list[int]" = []
    for at in range(len(core)):
        if _is_capital(core[at]) or _is_small(core[at]):
            places += [at]
    # ...at most 2 ** 16 patterns: a level of more spellings than that takes a longer made-up spelling (the caller).
    room = 2 ** min(len(places), 16)
    patterned: "list[str]" = []
    used: "set[str]" = set()
    for spelling in spellings:
        start, end = _spaces_around(spelling)
        chosen = ""
        for pattern in range(room):
            worn = ""
            rank = 0
            for at in range(len(core)):
                character = core[at]
                if rank < len(places) and places[rank] == at:
                    character = _capital(character) if (pattern >> rank) & 1 else _small(character)
                    rank = rank + 1
                worn = worn + character
            tried = spelling[:start] + worn + spelling[end:]
            if tried not in used:
                chosen = tried
                break
        if not chosen:
            return None
        used |= {chosen}
        patterned += [chosen]
    return patterned


def _apart(spellings: "list[str]") -> bool:
    """Whether no two of the spellings are the same."""
    return len(set(spellings)) == len(spellings)


def _spaces_around(spelling: str) -> "tuple[int, int]":
    """Where a spelling's text starts and ends inside its outer spaces. Raises TypeError for a spelling that is not
    text; no I/O."""
    if not isinstance(spelling, str):
        raise TypeError("internal check: a spelling is text")
    return len(spelling) - len(spelling.lstrip()), len(spelling.rstrip())


def _worn_by_rank(made: str, name: str) -> str:
    """``made`` in ``name``'s case letter by letter: each English letter of ``made`` turned to the case of ``name``'s
    English letter of the same rank, those past ``name``'s last English letter to its case; ``name``'s spaces before
    and after kept (landing 40l, `worn_apart`). Raises TypeError for a spelling that is not text; no I/O."""
    if not isinstance(made, str):
        raise TypeError("internal check: a spelling is text")
    if not isinstance(name, str):
        raise TypeError("internal check: a spelling is text")
    body = parsing.trimmed(name)
    cases: "list[bool]" = []
    for character in body:
        if _is_capital(character):
            cases += [True]
        elif _is_small(character):
            cases += [False]
    core = parsing.trimmed(made)
    worn = ""
    rank = 0
    for at in range(len(core)):
        character = core[at]
        if cases and (_is_capital(character) or _is_small(character)):
            capital = cases[rank] if rank < len(cases) else cases[len(cases) - 1]
            character = _capital(character) if capital else _small(character)
            rank = rank + 1
        worn = worn + character
    start, end = _spaces_around(name)
    return name[:start] + worn + name[end:]


def _is_capital(character: str) -> bool:
    """Whether a character is one capital ASCII letter."""
    if not isinstance(character, str):
        raise TypeError("internal check: a letter is text")
    return len(character) == 1 and _UPPER.find(character) >= 0


def _is_small(character: str) -> bool:
    """Whether a character is one small ASCII letter."""
    if not isinstance(character, str):
        raise TypeError("internal check: a letter is text")
    return len(character) == 1 and _LOWER.find(character) >= 0


def _small(character: str) -> str:
    """A capital ASCII letter as its small letter; any other character as it is."""
    if not isinstance(character, str):
        raise TypeError("internal check: a letter is text")
    found = _UPPER.find(character)
    return _LOWER[found] if found >= 0 and len(character) == 1 else character


def rare_values_replaced(zone: object, name: str, cells: "list[str]", published: "list[str]") -> "list[str] | None":
    """A finished twin column with each value the rare zone's filter may hold written again as a made-up spelling;
    None where the zone guards no such column or no cell is one.

    The values are read a level at a time (the spellings that fold onto
    one, `parsing.folded`), and a level any spelling of which the filter
    may hold, as written or folded, takes ONE made-up spelling, which each
    of its spellings then wears in its own case and spaces (`worn_as`),
    so the column keeps how many levels and spellings it holds and how
    many rows hold each. The made-up spelling is the first of the level's
    first spelling's own walk (`parsing.stand_ins_from`: a code counts
    down in its layout, a word through its letters) that reads as a
    number exactly where the spelling does, folds onto no published
    spelling (``published``: the description's levels and missing
    spellings), no spelling the twin column holds and none made up
    before it, and that the filter does not hold; else, for a code of
    figures whose walk down has no room left, the first counting up at
    its width that is so (a made-up code keeps the column's width); else
    the spelling with the first ending `1`, `2`, ... that is so; else
    (landing 40l, the outside review's item 11) a number's further ending
    that is so, then the first free `rare-N` the filter does not hold
    (`_last_stand_in`). The level's spellings each wear it apart from the
    others (`worn_apart`, the review's item 10), the made-up spelling given
    letters after it where it has too few to keep them apart. One set of
    taken spellings and one memory of the runs of them serve every level's
    walk (the review's item 13). A published spelling and a blank cell are
    never written again. Determinism: a
    fixed function of the zone, the name, the cells and the published
    spellings (no draw). Raises `TextError` for a zone of another version
    or a damaged filter; nothing else.
    """
    entries = _rare_entries(zone)
    if name not in entries:
        return None
    filtered = entries[name]
    if not isinstance(filtered, dict):
        raise TextError("The inside record's rare zone is damaged; the twin keeps its cells.")
    kept = {parsing.folded(spelling) for spelling in published}
    taken: "set[str]" = set(kept)
    levels: "dict[str, list[str]]" = {}
    for cell in cells:
        if not isinstance(cell, str):
            raise TypeError("internal check: a twin cell is text")
        if not parsing.trimmed(cell):
            continue
        level = parsing.folded(cell)
        taken |= {level}
        if level in kept:
            continue
        spellings = levels[level] if level in levels else []
        if cell not in spellings:
            levels[level] = spellings + [cell]
    renamed: "dict[str, str]" = {}
    # ONE set of taken spellings and one memory of the runs of them each walk steps over (landing 40l, the outside
    # review's item 13): a frozen copy of the set for every level, and every walk started again over the levels made
    # before it, cost folds that grew with the square of a rare tail of consecutive codes.
    skips: "dict[tuple[str, str, str], str]" = {}
    for level in sorted(levels):
        spellings = sorted(levels[level])
        if not [each for each in spellings if _rare_held(filtered, each)]:
            continue
        first = spellings[0]
        numbered = _number_class(first)
        made = ""
        for each in parsing.stand_ins_from(first, RARE_WALKED, taken, skips):
            if _number_class(each) == numbered and not _rare_held(filtered, each):
                made = each
                break
        # ...else a code of figures counts UP at its width, so the made-up code keeps the column's width (as a named
        # pool's stand-in does, `generation._names_stood_in`).
        body = parsing.trimmed(first)
        if not made and parsing.is_whole_figures(body) and body[:1] != "-":
            for step in range(1, RARE_WALKED + 1):
                tried = f"{int(body) + step:0{len(body)}d}"
                if len(tried) > len(body):
                    break
                if (parsing.folded(tried) not in taken and _number_class(tried) == numbered
                        and not _rare_held(filtered, tried)):
                    made = tried
                    break
        ending = 1
        while not made and ending <= RARE_ENDINGS:
            tried = f"{parsing.trimmed(first)}{ending}"
            if (parsing.folded(tried) not in taken and _number_class(tried) == numbered
                    and not _rare_held(filtered, tried)):
                made = tried
            ending = ending + 1
        if not made:
            made = _last_stand_in(first, numbered, len(renamed) + 1, taken, filtered)
        worn = worn_apart(made, spellings)
        # ...a level of more spellings than the made-up spelling's letters can keep apart takes letters after it
        # (landing 40l, the outside review's item 10), each such spelling checked as every other is.
        extra = 1
        while worn is None and not numbered and extra <= 16:
            tried = f"{made}{'x' * extra}"
            if parsing.folded(tried) not in taken and not _rare_held(filtered, tried):
                found_worn = worn_apart(tried, spellings)
                if found_worn is not None:
                    made, worn = tried, found_worn
            extra = extra + 1
        if worn is None:
            worn = [worn_as(made, spelling) for spelling in spellings]
        taken |= {parsing.folded(made)}
        for at in range(len(spellings)):
            renamed[spellings[at]] = worn[at]
    if not renamed:
        return None
    return [renamed[cell] if cell in renamed else cell for cell in cells]


def _last_stand_in(first: str, numbered: bool, start: int, taken: "set[str]", filtered: "dict[str, object]") -> str:
    """The made-up spelling of a level whose walk, count and endings found none: never a taken spelling, never one the
    filter may hold.

    Landing 40l (the outside review's item 11 on lane FIXG1's stand-ins): it
    was `rare-N` unchecked, so a column that publishes `rare-1` (or
    `RARE-1`) had its rare level written onto that published level, whose
    count then rose by the rows it took. Now, for a value that reads as a
    number, the first of its own endings past `RARE_ENDINGS` that still
    reads as one (a code of figures stays figures; `rare-N` was text); then
    the first of `rare-N`, `rare-N+1`, ... from ``start`` (the spellings
    made up before it, as before); each folding onto no taken spelling and
    not held by the filter. Where `rare-N` was free it is still the one
    written, so no twin byte moves there. Every candidate past the taken
    spellings is fresh, so only the filter's rare false alarm turns one
    down; the search is bounded all the same, and raises `TextError` past
    the bound (the twin then keeps the cells the zones wrote, as for a
    damaged filter). No I/O.
    """
    bound = len(taken) + 4096
    if numbered:
        for step in range(1, bound + 1):
            tried = f"{parsing.trimmed(first)}{RARE_ENDINGS + step}"
            if (parsing.folded(tried) not in taken and _number_class(tried)
                    and not _rare_held(filtered, tried)):
                return tried
    for step in range(start, start + bound + 1):
        tried = f"rare-{step}"
        if parsing.folded(tried) not in taken and not _rare_held(filtered, tried):
            return tried
    raise TextError("The inside record's rare zone found no made-up spelling free of the column's values.")


# -- the values a description joins into bands, never written as they stand (landing 40m, plan P4-D611) ---------------
#
# WHY. A column of numbers beside a person column whose values fewer than the floor's people hold is described with
# each such value joined to the values beside it into a band the floor's people hold (lane MULTIROW-1, contract NF141):
# the description says so in its evidence, and its summary names no such value. The twin drawn from the inside record
# wrote them all the same. Release 40l's rerun of the public perioperative record measured it on the surgeries' table:
# a discharge code written in figures and read as a count (no question offered `code` for it) kept its 10 codes that 1
# to 10 patients hold on 52 twin cells -- every real row of them, dealt again from the real census by a long table's
# keyed zone a false key had opened; with that key gone (lane FIXH1) the description's twin's cells, dealt by the
# relations zone, held 4 of those codes on 1,967 cells. The rare zone above guards labels and text only (a number is no
# label, the owner's ruling of 2026-11-15), so no zone stood guard over a value the description itself had joined.
# THIS ZONE IS THAT GUARD, beside the rare zone: for a number column the description bands in people, the values the
# description joined and, for each, the value its band is written as -- read off the column's cells banded by the
# description's own rule (`profile._values_banded_in_people`, its subjects and floor, a value's attachment and rows,
# the band's value kept off every spelling of nothing: the outside review of release 40m, items 2 and 3) -- and the
# finished twin's cells holding a joined value are written as that value, in the cell's own form. A value no real cell
# holds (a made-up number) is left as it stands; a cell past a top code's mark is that rule's.

BANDS_ZONE = "bands"
BANDS_VERSION = 1


def _band_plain(text: str, comma: bool) -> "tuple[str, str, bool] | None":
    """A trimmed text written as a plain decimal number (an optional minus, figures with no leading nought but a lone
    one, an optional point -- a comma where ``comma`` -- with a figure or more after it), as its whole figures, its
    fraction's figures and its sign; None for any other text, the description's own reading of a banded cell
    (`profile._plain_figures`). No I/O."""
    negative = text[:1] == "-"
    mark = "," if comma else "."
    whole = ""
    fraction = ""
    found = False
    nought = True
    for at in range(1 if negative else 0, len(text)):
        character = text[at]
        if character == mark and not found:
            found = True
            continue
        if not "0" <= character <= "9":
            return None
        nought = nought and character == "0"
        if found:
            fraction = fraction + character
        else:
            whole = whole + character
    if not whole or (len(whole) > 1 and whole[0] == "0") or (found and not fraction) or (negative and nought):
        return None
    return whole, fraction, negative


def _band_cell(cell: str, comma: bool, affixed: bool) -> "tuple[str, str, str, bool, str] | None":
    """A cell holding a plain number, as (the text before it, its whole figures, its fraction's figures, its sign, the
    text after it): the whole trimmed cell, or, for a number beside its unit (``affixed``), the core the affixed reading
    splits off (`taxonomy.affixed_split`), the cell's own spaces kept either side. None for any other cell. No I/O."""
    trimmed = parsing.trimmed(cell)
    if not trimmed:
        return None
    outer = _leading_space(cell)
    found = _band_plain(trimmed, comma)
    if found is not None:
        return cell[:outer], found[0], found[1], found[2], cell[outer + len(trimmed):]
    if not affixed:
        return None
    from synthtwin import taxonomy

    parts = taxonomy.affixed_split(cell, comma)
    if parts is None:
        return None
    prefix, middle, suffix = f"{parts[0]}", f"{parts[1]}", f"{parts[2]}"
    if prefix + middle + suffix != trimmed:
        return None
    core = parsing.trimmed(middle)
    inner = _band_plain(core, comma)
    if inner is None:
        return None
    lead = _leading_space(middle)
    before = cell[:outer] + prefix + middle[:lead]
    after = middle[lead + len(core):] + suffix + cell[outer + len(trimmed):]
    return before, inner[0], inner[1], inner[2], after


def _leading_space(text: str) -> int:
    """How many characters of space the reader trims open ``text`` (`parsing.trimmed`). No I/O."""
    at = 0
    while at < len(text) and not parsing.trimmed(text[at:at + 1]):
        at = at + 1
    return at


def _band_key(whole: str, fraction: str, negative: bool) -> str:
    """The value of a plain number, one spelling for each value: `15`, `15.0` and `15.00` are `15`; `-0.50` is `-0.5`."""
    end = len(fraction)
    while end > 0 and fraction[end - 1] == "0":
        end = end - 1
    start = 0
    while start < len(whole) - 1 and whole[start] == "0":
        start = start + 1
    text = whole[start:] + ("." + fraction[:end] if end else "")
    return ("-" + text) if negative and text != "0" else text


def _band_parts(key: str) -> "tuple[str, str, bool]":
    """A value's whole figures, its fraction's figures and its sign (`_band_key`'s spelling read back). No I/O."""
    negative = key[:1] == "-"
    whole = ""
    fraction = ""
    found = False
    for at in range(1 if negative else 0, len(key)):
        if key[at] == "." and not found:
            found = True
        elif found:
            fraction = fraction + key[at]
        else:
            whole = whole + key[at]
    return whole, fraction, negative


def _band_order(key: str) -> int:
    """A value's place among the others, in Python integers: its figures scaled to `_BAND_PLACES` decimals."""
    whole, fraction, negative = _band_parts(key)
    scaled: int = _band_figures(whole) * _BAND_SCALE + int((fraction + "0" * _BAND_PLACES)[:_BAND_PLACES])
    return -scaled if negative else scaled


def _band_figures(figures: str) -> int:
    """The whole number a run of figures writes, read a piece of at most `_BAND_PIECE` figures at a time, so a cell of
    more figures than Python reads at once (4,300 by default; release 40m3's outside review, item 1: a declared missing
    marker of 4,301 figures stopped every column's rewrite) is read all the same. An empty run is nought. Python
    integers alone. No I/O."""
    value = 0
    for start in range(0, len(figures), _BAND_PIECE):
        piece = figures[start:start + _BAND_PIECE]
        value = value * int("1" + "0" * len(piece)) + int(piece)
    return value


# How many figures `_band_figures` reads at once: well under Python's own limit of 4,300.
_BAND_PIECE = 1000


# The decimals a value's place is read at (the description reads a banded cell of at most 12), and their scale.
_BAND_PLACES = 12
_BAND_SCALE = 1_000_000_000_000


def banded_values_entry(cells: "list[str]", banded: "list[str]", comma: bool = False,
                        affixed: bool = False) -> "dict[str, object] | None":
    """One column's entry of the bands zone: each real value the description joined into a band and the value that
    band is written as, read off the column's cells and the same cells as the description banded them
    (``banded``: `profile._values_banded_in_people`, the description's own rule -- the subjects it counts, a value's
    attachment to them and its rows, the band's written value kept off every spelling of nothing); None where no
    value was joined.

    A value is a plain number (`_band_cell`, the description's own reading of a banded cell; ``affixed`` a number
    beside its unit) read at its value (`15` and `15.0` are one); a row whose two cells are the same, or either of
    which holds no plain number, is left out. The real cells are read here, inside, and only the pairs of values are
    returned, with how the column writes a number: `{"joined": [[value, written as], ...], "comma": ...,
    "affixed": ...}`, the pairs in the order of the values, each value once (its first row's band, as a band holds a
    value whole). Raises TypeError for a cell that is not text, ValueError where the two lists differ in length;
    no I/O."""
    if len(cells) != len(banded):
        raise ValueError("internal check: a column and its banded cells differ in length")
    written_as: "dict[str, str]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        band = banded[row]
        if not isinstance(cell, str) or not isinstance(band, str):
            raise TypeError("internal check: a cell was not text")
        if cell == band:
            continue
        found = _band_cell(cell, comma, affixed)
        joined = _band_cell(band, comma, affixed)
        if found is None or joined is None:
            continue
        key = _band_key(found[1], found[2], found[3])
        value = _band_key(joined[1], joined[2], joined[3])
        if key != value and key not in written_as:
            written_as[key] = value
    if not written_as:
        return None
    ordered = [key for _place, key in sorted((_band_order(key), key) for key in written_as)]
    return {"joined": [[key, written_as[key]] for key in ordered], "comma": comma, "affixed": affixed}


def bands_zone_of(entries: "dict[str, dict[str, object]]") -> "dict[str, object]":
    """The bands zone of a record: its version and each column's joined values."""
    return {"version": BANDS_VERSION, "columns": entries}


def _bands_entries(zone: object) -> "dict[str, dict[str, object]]":
    if not isinstance(zone, dict) or "version" not in zone or zone["version"] != BANDS_VERSION or "columns" not in zone:
        raise TextError("The inside record's bands zone is of another version; the twin keeps its cells.")
    columns = zone["columns"]
    if not isinstance(columns, dict):
        raise TextError("The inside record's bands zone is damaged; the twin keeps its cells.")
    return typing.cast("dict[str, dict[str, object]]", columns)


def banded_columns(zone: object) -> "tuple[str, ...]":
    """The columns the bands zone guards, in name order. Raises `TextError` for a zone of another version."""
    return tuple(sorted(_bands_entries(zone)))


def banded_values_replaced(zone: object, name: str, cells: "list[str]") -> "list[str] | None":
    """A finished twin column with each cell holding a value the bands zone joined written as a band's value; in a
    column of bare numbers one joined value for one band value wherever band values are free beside it, so the column
    keeps its count of different values there; None where the zone guards no such column or no cell holds one.

    WHICH BAND VALUE (`_band_targets`; release 40m's CI, the health zoo's table of day numbers drawn from the inside
    record: written each as its own band's value, a weight's 91 joined values fell onto band values the twin already
    held, its 155 different values -- the count its description publishes -- became 125, and the twin missed its own
    description three times). Each joined value the column holds is written as the value its band is joined to where
    the column holds that number nowhere else and no other joined value took it -- the lowest joined value of a band
    first. In a column of bare numbers, the joined values left are matched, in the order of the values within each
    class, to the band values the column neither holds nor gave: between the same two numbers its other cells hold
    (release 40m3: no joined value is matched past a number a cell left as it stands holds, so every rung and rank
    those cells hold stands; matched across the whole column, a visit table's severity lost 3.6 of its mean to band
    values free only in its lower tail), of the same sign and the same number of whole
    figures (so the counts of negative numbers and of zeros, and the widths, stand), of no more decimals than the
    fewest any of the joined value's cells write, and inside the column's own lowest and highest numbers; only where
    too few such band values are free do the joined values farthest from them keep their own band's value, the column
    then holding fewer different values. A number the column holds is read as the number its cell denotes
    (`parsing.exact_of_spelling`: `5e0` holds 5), so a band value counts as free only where no cell denotes it, and a
    joined value is never matched past it. A value written as its own band's value is no boundary to the matching: a
    joined value matched inside a stretch can pass one, so two rewritten values can change places (release 40m3's
    outside review, item 2: `[8, 14, 16]` written `[8, 15, 11]`) -- the order holds between the rewritten values and
    the cells left as they stand, and among the values matched in one stretch and class. Where the matching cannot be
    worked out, every joined value takes its own band's value (item 1).
    Beside a unit, every joined value keeps its own band's value, as release 40m wrote it: the description's rule
    admitted each band value as a value only in its own band's spellings, and a cell beside its unit is matched as
    written by a spelling of nothing; a bare number is matched by the number it denotes, which the rule admitted in
    any form (the outside review of this repair, item 1). Every value written is a band's value -- one at least the
    description's smallest group of people hold in the column as described, never a joined value -- so no joined value
    is written as it stands.

    The cell keeps its own form: the text either side of its number (a number beside its unit where the entry says
    the column writes one so), its decimal mark (a comma where the entry says so), and its decimals where the written
    value needs no more (a twin's `12.0` joined to `20` is written `20.0`; joined to `20.5`, `20.5`).
    A cell that holds no plain number, or a value the zone did not join (a made-up number no real cell holds), is left
    as it stands. Determinism: a fixed function of the zone, the name and the cells (no draw), linear in the cells but
    for a few sorts of the different values. Raises `TextError` for a zone of another version or a damaged entry;
    TypeError for a cell that is not text."""
    entries = _bands_entries(zone)
    if name not in entries:
        return None
    entry = entries[name]
    pairs = entry["joined"] if isinstance(entry, dict) and "joined" in entry else None
    comma = entry["comma"] if isinstance(entry, dict) and "comma" in entry else None
    affixed = entry["affixed"] if isinstance(entry, dict) and "affixed" in entry else None
    if not isinstance(pairs, list) or not isinstance(comma, bool) or not isinstance(affixed, bool):
        raise TextError("The inside record's bands zone is damaged; the twin keeps its cells.")
    written_as: "dict[str, str]" = {}
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2 or not isinstance(pair[0], str) or not isinstance(pair[1], str) \
                or _band_plain(pair[0], False) is None or _band_plain(pair[1], False) is None:
            raise TextError("The inside record's bands zone is damaged; the twin keeps its cells.")
        written_as[pair[0]] = pair[1]
    # ...the column's numbers as they stand: the numbers its other cells denote, each at its place among the values,
    # the fewest decimals each joined value is written with, and its lowest and highest plain numbers.
    read: "list[tuple[int, tuple[str, str, str, bool, str], str]]" = []
    held: "dict[object, bool]" = {}
    beside: "dict[int, bool]" = {}
    joined: "dict[str, int]" = {}
    denoted: "dict[str, object]" = {}
    lowest: "int | None" = None
    highest: "int | None" = None
    for row in range(len(cells)):
        cell = cells[row]
        if not isinstance(cell, str):
            raise TypeError("internal check: a twin cell is text")
        found = _band_cell(cell, comma, affixed)
        if found is not None:
            key = _band_key(found[1], found[2], found[3])
            place = _band_order(key)
            lowest = place if lowest is None or place < lowest else lowest
            highest = place if highest is None or place > highest else highest
            if key in written_as:
                read += [(row, found, key)]
                joined[key] = min(joined[key], len(found[2])) if key in joined else len(found[2])
                continue
            text = key
        elif affixed:
            continue
        else:
            text = parsing.trimmed(cell)
            text = parsing.written_with_a_decimal_comma(text) if comma else text
        if text not in denoted:
            denoted[text] = _band_identity(text)
            if denoted[text] is not None:
                beside[_band_between(denoted[text])] = True
        if denoted[text] is not None:
            held[denoted[text]] = True
    if not read or lowest is None or highest is None:
        return None
    # ...and where the matching cannot be worked out, each joined value is written as its own band's value, release
    # 40m's rule (release 40m3's outside review, item 1): the twin never keeps a joined value for want of a match.
    try:
        target = _band_targets(written_as, joined, held, lowest, highest, not affixed, sorted(beside))
    except (ArithmeticError, ValueError, IndexError, KeyError, TypeError):
        target = {key: written_as[key] for key in joined}
    out = list(cells)
    for row, found, key in read:
        whole, fraction, negative = _band_parts(target[key])
        fraction = fraction + "0" * max(0, len(found[2]) - len(fraction))
        number = ("-" if negative else "") + whole + (("," if comma else ".") + fraction if fraction else "")
        out[row] = found[0] + number + found[4]
    return out


def _band_identity(text: str) -> object:
    """The number a plain or written number denotes (`parsing.exact_of_spelling`), or, for a plain number this format
    cannot hold, its own spelling; None for a text that denotes no number. Two texts give one identity exactly when
    they denote one number. No I/O."""
    exact = parsing.exact_of_spelling(text)
    if exact is not None:
        return exact
    return ("plain", text) if _band_plain(text, False) is not None else None


def _band_between(identity: object) -> int:
    """A number's place among the values at twice `_band_order`'s scale, so a number of more decimals than it reads
    falls strictly between two places it reads: twice its figures scaled to `_BAND_PLACES` decimals, rounded down, and
    one more where any figure was cut off. ``identity``: `_band_identity`'s answer (the exact number a spelling
    denotes, or a plain number's own spelling). Python integers alone. No I/O."""
    if isinstance(identity, tuple) and len(identity) == 2 and identity[0] == "plain":
        found = _band_plain(f"{identity[1]}", False)
        if found is None:
            raise TextError("The inside record's bands zone is damaged; the twin keeps its cells.")
        return 2 * _band_order(_band_key(found[0], found[1], found[2]))
    if not isinstance(identity, tuple) or len(identity) != 3:
        raise TextError("The inside record's bands zone is damaged; the twin keeps its cells.")
    sign = identity[0]
    digits = identity[1]
    power = identity[2]
    if not isinstance(sign, int) or not isinstance(digits, tuple) or not isinstance(power, int):
        raise TextError("The inside record's bands zone is damaged; the twin keeps its cells.")
    if not digits:
        return 0
    figures = ""
    for digit in digits:
        if not isinstance(digit, str):
            raise TextError("The inside record's bands zone is damaged; the twin keeps its cells.")
        figures = figures + digit
    shift: int = power + _BAND_PLACES
    if shift >= 0:
        scaled: int = _band_figures(figures + "0" * shift)
        return 2 * sign * scaled
    # ...only the figures standing above the twelfth decimal are read (release 40m3's outside review, item 1: a
    # number of 4,301 figures after its point was read whole and stopped the rewrite); the triple's last figure is
    # never a nought, so a figure is cut off exactly where any is left out.
    kept = len(figures) + shift
    whole: int = _band_figures(figures[:kept]) if kept > 0 else 0
    if sign > 0:
        return 2 * whole + 1
    return -2 * whole - 1


def _band_gap(beside: "list[int]", place: int) -> "int | None":
    """Which stretch between the numbers a column's other cells hold a value lies in (``beside``: their places at
    `_band_between`'s scale, in order, each once; ``place``: the value's `_band_order`): how many of them lie below it,
    or None where one of them is the value itself. No I/O."""
    doubled = 2 * place
    low = 0
    high = len(beside)
    while low < high:
        middle = (low + high) // 2
        if beside[middle] < doubled:
            low = middle + 1
        else:
            high = middle
    if low < len(beside) and beside[low] == doubled:
        return None
    return low


def _band_form(key: str) -> "tuple[int, int]":
    """A value's sign (-1, 0 or 1) and its number of whole figures (`_band_key`'s spelling read back). No I/O."""
    whole, fraction, negative = _band_parts(key)
    sign = -1 if negative else (0 if whole == "0" and not fraction else 1)
    return sign, len(whole)


def _band_targets(written_as: "dict[str, str]", joined: "dict[str, int]", held: "dict[object, bool]", lowest: int,
                  highest: int, across: bool, beside: "list[int]") -> "dict[str, str]":
    """The band value each joined value a column holds is written as (`banded_values_replaced`).

    ``written_as``: each joined value's band value; ``joined``: the joined values the column holds, each with the
    fewest decimals its cells write; ``held``: the numbers its other cells denote (`_band_identity`); ``lowest`` and
    ``highest``: its extremes (`_band_order`); ``across``: whether a joined value may take another band's value (a
    column of bare numbers); ``beside``: the places of the numbers its other cells denote (`_band_between`), in order,
    each once. First, in the order of the values, each joined value takes its own band's value where the column holds
    that number nowhere else and no lower joined value of the band took it. Then, ``across``, the joined values left
    are matched to the band values the column neither holds nor gave, stretch by stretch and class by class -- a
    stretch lies between two numbers the column's other cells hold (`_band_gap`), so NO JOINED VALUE IS MATCHED PAST
    A NUMBER ANOTHER CELL HOLDS and every rung and rank those cells hold stands (a value step one wrote as its own
    band's value is no boundary, so a matched value can pass it); a class is one sign and one number of whole
    figures (`_band_form`), so no count of negative numbers or of zeros and no width moves -- and inside them IN
    ORDER, the lowest joined value to the lowest band value and so up (`_matched`), a joined value taking no band
    value of more decimals than its fewest and none outside the lowest and highest: those written with the fewest
    decimals first, each from what the ones before them left. Where the band values outnumber the joined values, the
    band values farthest from every joined value are set aside first; where they are fewer, the joined values
    farthest from every band value keep their own band's value, the column then holding fewer different values -- as
    wherever no band value is free between the numbers beside a joined value.

    WHY THE STRETCH (release 40m3; release 40m2's CI, tests/test_long_tables_tied.py, a visit table whose sicker
    persons hold more rows): matched in order across the whole column, a joined value took whatever band value was
    free, however far. The visit table's severity held its free band values in its lower tail and its joined values
    left in its middle, so 8,538 of its 21,092 cells moved 8.8 down on average and up to 23.4 (a spread of 10): its
    mean fell from 45.2 to 41.6, its spread rose from 10.3 to 12.1, five of its published rungs, its mean and its
    spread left their windows, and the persons' mean severity fell from 40.0 to 37.0. Inside the stretch its cells move
    0.13 on average and 0.5 at most, as its own bands' values move them, and it keeps 165 different values (162 at its
    own bands' values; 206 matched across). A fixed function of its arguments (Python integers and exact numbers
    alone), a few sorts of the values. No I/O."""
    ordered = [key for _place, key in sorted((_band_order(key), key) for key in joined)]
    taken: "dict[object, bool]" = dict(held)
    target: "dict[str, str]" = {}
    for key in ordered:
        band = written_as[key]
        identity = _band_identity(band)
        if identity not in taken:
            taken[identity] = True
            target[key] = band
    if across:
        # ...the band values left, inside the column's extremes, by their stretch, form and decimals; the joined
        # values left, by their stretch, form and fewest decimals.
        free: "dict[tuple[int, tuple[int, int]], dict[int, list[tuple[int, str]]]]" = {}
        for place, value in sorted((_band_order(value), value) for value in {written_as[key]: True for key in written_as}):
            stretch = _band_gap(beside, place)
            if _band_identity(value) in taken or not lowest <= place <= highest or stretch is None:
                continue
            form = (stretch, _band_form(value))
            decimals = len(_band_parts(value)[1])
            if form not in free:
                free[form] = {}
            if decimals not in free[form]:
                free[form][decimals] = []
            free[form][decimals] += [(place, value)]
        rest: "dict[tuple[int, tuple[int, int]], dict[int, list[tuple[int, str]]]]" = {}
        for key in ordered:
            stretch = _band_gap(beside, _band_order(key))
            if key in target or stretch is None:
                continue
            form = (stretch, _band_form(key))
            if form not in rest:
                rest[form] = {}
            if joined[key] not in rest[form]:
                rest[form][joined[key]] = []
            rest[form][joined[key]] += [(_band_order(key), key)]
        for form in sorted(rest):
            pool: "list[tuple[int, str]]" = []
            added: "dict[int, bool]" = {}
            offered = free[form] if form in free else {}
            for decimals in sorted(rest[form]):
                for each in sorted(offered):
                    if each <= decimals and each not in added:
                        added[each] = True
                        pool = sorted(pool + offered[each])
                matched, pool = _matched(rest[form][decimals], pool)
                for _place, key in rest[form][decimals]:
                    if key in matched:
                        target[key] = matched[key]
    for key in ordered:
        if key not in target:
            target[key] = written_as[key]
    return target


def _matched(keys: "list[tuple[int, str]]", values: "list[tuple[int, str]]"
             ) -> "tuple[dict[str, str], list[tuple[int, str]]]":
    """``keys`` matched to ``values`` in order (each a list of (place, text) in order), and the values left over.

    Where one list is the longer, its members farthest from every member of the other are set aside first (the higher
    of two as far first, `_nearest_kept`) until the two are as long; then the k-th key takes the k-th value. A fixed
    function of the two lists. No I/O."""
    if len(values) > len(keys):
        kept, left = _nearest_kept(values, keys, len(keys))
        return {keys[at][1]: kept[at][1] for at in range(len(keys))}, left
    kept, _left = _nearest_kept(keys, values, len(values))
    return {kept[at][1]: values[at][1] for at in range(len(values))}, []


def _nearest_kept(points: "list[tuple[int, str]]", others: "list[tuple[int, str]]", count: int
                  ) -> "tuple[list[tuple[int, str]], list[tuple[int, str]]]":
    """The ``count`` of ``points`` nearest the ``others`` (each a list of (place, text) in order), in order, and the
    rest in order: each point's distance to its nearest other, the farthest set aside first, the higher of two as far
    first. No I/O."""
    if count >= len(points):
        return list(points), []
    ranked: "list[tuple[int, int, int]]" = []
    for at in range(len(points)):
        place = points[at][0]
        found = _first_at_or_above(others, place)
        distance: "int | None" = None
        for near in (found - 1, found):
            if 0 <= near < len(others):
                apart = abs(others[near][0] - place)
                distance = apart if distance is None or apart < distance else distance
        ranked += [(-(distance if distance is not None else 0), -place, at)]
    aside: "dict[int, bool]" = {}
    for _distance, _place, at in sorted(ranked)[: len(points) - count]:
        aside[at] = True
    return ([points[at] for at in range(len(points)) if at not in aside],
            [points[at] for at in range(len(points)) if at in aside])


def _first_at_or_above(values: "list[tuple[int, str]]", place: int) -> int:
    """The index of the first of ``values`` (in order) at or above ``place``; their count where none is. No I/O."""
    low = 0
    high = len(values)
    while low < high:
        middle = (low + high) // 2
        if values[middle][0] < place:
            low = middle + 1
        else:
            high = middle
    return low


# -- a column of few whole numbers, written only as values the floor's people hold (lane L, plan P4-D612) -------------
#
# WHY. A coding system written in figures -- a discharge disposition `3` to `109`, a survey's answer codes `1`, `2`,
# `7`, `8`, `9`, a group code -- is read as a count wherever no answer says it holds codes (a count and a code list are
# written alike), and a count's twin drawn from the inside record is drawn along its quantile function: between two
# codes it writes numbers the real column does not hold, and a code few patients hold can stand for a whole stretch of
# codes. Release 40m's rerun of the public perioperative record measured it on the surgeries' table, the discharge code
# read as a count: 1,638 twin cells of 2 codes fewer than 11 patients hold (one code a single real row holds, written
# on 1,394 twin rows) and 1,670 cells of codes the real column does not hold. The rare zone guards labels and text, the
# bands zone the values the description joined (`banded_values_replaced`); no zone stood guard over a count of few
# values.
# THIS ZONE IS THAT GUARD: for a column of few whole numbers (at most `FEW_VALUES_MOST` different) written as a code
# list is (`code_shaped`), the values its real cells write that at least the floor's people hold under every person
# column the description counts in (rows, where none counts them), with each one's rows, and the spellings the
# description reads as no value -- read inside, kept in the record, never published -- and the finished twin's cells
# holding any other number are written as one of those values: the nearest one its twin column holds fewer times than
# its real share asks, a stay's or a patient's cells together, so the column's counts move toward the real ones. No
# value fewer than the floor's people hold and no value the real column does not hold is written in such a column; a
# cell holding no plain number (a word, a blank, a unit) or a spelling of nothing stands.

FEW_ZONE = "few"
FEW_VERSION = 1
# The most different whole numbers a column may hold and be guarded: a code list, a score, a survey answer with its
# reserve codes -- each measured on the public tables at 3 to 42 (a discharge code 35, an intensive-care group code 42, a
# survey's visit category 14); a count of a stay's days 119 to 124 and a blood loss 173 stay outside.
FEW_VALUES_MOST = 100
# The fewest different whole numbers a guarded column holds: two values are a yes or no, which the twin writes by its
# own counts.
FEW_VALUES_LEAST = 3


def _whole_of(cell: str, comma: bool) -> "int | None":
    """A cell holding a plain decimal number whose value is whole (`15`, `15.0`, `-8`; `_band_plain`, its decimal mark a
    comma where ``comma``), as that number; None for any other cell, a number of more than 15 whole figures among them.
    No I/O."""
    found = _band_plain(parsing.trimmed(cell), comma)
    if found is None:
        return None
    whole, fraction, negative = found
    if fraction != "0" * len(fraction) or len(whole) > 15:
        return None
    value = int(whole)
    return -value if negative else value


def few_values_census(cells: "list[str]", owners: "list[list[object]] | None", floor: int, comma: bool = False,
                      absent: "frozenset[str]" = frozenset(), mark: int = 0) -> "list[tuple[int, int, int]] | None":
    """Each whole number a column's cells write, in order, with the rows that write it and the fewest people who hold
    it under any one person column (``owners``: each column's key of each row; counted up to ``floor``; None counts each
    row as its own); None where a cell holds a plain number that is not whole, where fewer than `FEW_VALUES_LEAST` or
    more than `FEW_VALUES_MOST` different whole numbers are written, or where an owner column and the cells differ in
    length. A cell holding no plain number (a word, a blank) and a cell whose trimmed text is in ``absent`` (a spelling
    the description reads as no value: Codex's review of lane L, item 2) are passed over. ``mark`` above nought: every
    whole number from it up is read as it (a top code's reading, so a shape read so says nothing of the values past
    it). Linear in the cells. Raises TypeError for a cell that is not text; no I/O."""
    columns = owners if owners else None
    if columns is not None:
        for owned in columns:
            if len(owned) != len(cells):
                return None
    rows: "dict[int, int]" = {}
    holders: "dict[int, list[dict[object, bool]]]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        if not isinstance(cell, str):
            raise TypeError("internal check: a cell was not text")
        bare = parsing.trimmed(cell)
        if bare in absent or _band_plain(bare, comma) is None:
            continue
        value = _whole_of(cell, comma)
        if value is None:
            return None
        if mark > 0 and value >= mark:
            value = mark
        if value not in rows:
            if len(rows) >= FEW_VALUES_MOST:
                return None
            rows[value] = 0
            holders[value] = [{} for _column in (columns if columns is not None else [None])]
        rows[value] = rows[value] + 1
        held = holders[value]
        for at in range(len(held)):
            if len(held[at]) < floor:
                held[at][columns[at][row] if columns is not None else row] = True
    if len(rows) < FEW_VALUES_LEAST:
        return None
    return [(value, rows[value], min(len(each) for each in holders[value])) for value in sorted(rows)]


def code_shaped(census: "list[tuple[int, int, int]]", floor: int) -> bool:
    """Whether a column's whole numbers (`few_values_census`: each value, its rows, its people up to ``floor``) are
    written as a code list is: an empty stretch inside its range -- at least one whole number missing between two
    neighbouring values -- with a value at least the floor's rows and people hold on each side of it. A scale of
    consecutive values (an age, a score) has no such stretch, and a count's long tail has its empty stretches among
    values few hold; a code list (`3`, `6`, `15`, `20`, `100`), a survey answer beside its reserve codes (`1`, `2`,
    `7`, `9`) and a count recorded in even steps do. It decides no reading: it chooses what a person is shown, and is
    measured, not guessed, on the public tables (lane L). A fixed function of its arguments. No I/O."""
    for at in range(len(census) - 1):
        low = census[at]
        high = census[at + 1]
        if high[0] - low[0] >= 2 and low[1] >= floor and low[2] >= floor and high[1] >= floor and high[2] >= floor:
            return True
    return False


def few_values_entry(cells: "list[str]", owners: "list[list[object]] | None", floor: int, comma: bool = False,
                     absent: "frozenset[str]" = frozenset(), unit: str = "") -> "dict[str, object] | None":
    """One column's entry of the few-values zone: each whole number its cells write that at least ``floor`` people hold
    under every person column in ``owners`` (rows where None), with its rows, the spellings of nothing ``absent`` its
    cells write, and the column that names the twin's stay or patient (``unit``, '' for none):
    `{"held": [[value, rows], ...], "comma": comma, "absent": [...], "unit": unit}`, the values in order and written as
    whole numbers (`15`, `-8`); None where the column is not one of few whole numbers (`few_values_census`) or is not
    written as a code list is (`code_shaped`, counted in the same people).

    ONLY A CODE LIST'S SHAPE (lane L, measured on the public tables): guarded wherever it held few whole numbers, a
    count of a stay's days written once a patient (67 values, 23 of them held by 11 patients or more) had 22,404 of
    its twin cells moved and two of 25 conclusions on an intensive-care table left the real one, and a report's
    version number and its count of reactions moved one of 40 on a drug-safety table; a count's rare values are its
    tail, and a number is no label (the owner's ruling of 2026-11-15). Guarded only where a code list's shape stands,
    no conclusion moved on any public table measured. The real cells are read here, inside; only the values, their
    rows and the spellings of nothing are returned, never a row. Linear in the cells. Raises TypeError for a cell that
    is not text; no I/O."""
    census = few_values_census(cells, owners, floor, comma, absent)
    if census is None or not code_shaped(census, floor):
        return None
    held = [[f"{value}", rows] for value, rows, people in census if rows >= floor and people >= floor]
    written: "dict[str, bool]" = {}
    for cell in cells:
        bare = parsing.trimmed(cell)
        if bare in absent and bare not in written:
            written[bare] = True
    return {"held": held, "comma": comma, "absent": sorted(written), "unit": unit}


def few_zone_of(entries: "dict[str, dict[str, object]]") -> "dict[str, object]":
    """The few-values zone of a record: its version and each column's held values."""
    return {"version": FEW_VERSION, "columns": entries}


def _few_entries(zone: object) -> "dict[str, dict[str, object]]":
    if not isinstance(zone, dict) or "version" not in zone or zone["version"] != FEW_VERSION or "columns" not in zone:
        raise TextError("The inside record's few-values zone is of another version; the twin keeps its cells.")
    columns = zone["columns"]
    if not isinstance(columns, dict):
        raise TextError("The inside record's few-values zone is damaged; the twin keeps its cells.")
    return typing.cast("dict[str, dict[str, object]]", columns)


def few_columns(zone: object) -> "tuple[str, ...]":
    """The columns the few-values zone guards, in name order. Raises `TextError` for a zone of another version."""
    return tuple(sorted(_few_entries(zone)))


def few_unit(zone: object, name: str) -> str:
    """The column naming the stay or patient whose cells of ``name`` the zone writes together ('' for none). Raises
    `TextError` for a zone of another version or a damaged entry."""
    entries = _few_entries(zone)
    if name not in entries:
        return ""
    entry = entries[name]
    unit = entry["unit"] if isinstance(entry, dict) and "unit" in entry else ""
    if not isinstance(unit, str):
        raise TextError("The inside record's few-values zone is damaged; the twin keeps its cells.")
    return unit


def _few_held(entry: object) -> "tuple[list[tuple[int, int]], bool, frozenset[str]]":
    """An entry's held values with their rows (in order), its decimal comma and its spellings of nothing; raises
    `TextError` where the entry is damaged."""
    pairs = entry["held"] if isinstance(entry, dict) and "held" in entry else None
    comma = entry["comma"] if isinstance(entry, dict) and "comma" in entry else None
    absent = entry["absent"] if isinstance(entry, dict) and "absent" in entry else []
    if not isinstance(pairs, list) or not pairs or not isinstance(comma, bool) or not isinstance(absent, list):
        raise TextError("The inside record's few-values zone is damaged; the twin keeps its cells.")
    held: "list[tuple[int, int]]" = []
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2 or not isinstance(pair[0], str) \
                or isinstance(pair[1], bool) or not isinstance(pair[1], int) or pair[1] < 1:
            raise TextError("The inside record's few-values zone is damaged; the twin keeps its cells.")
        value = _whole_of(pair[0], False)
        if value is None or (held and value <= held[-1][0]):
            raise TextError("The inside record's few-values zone is damaged; the twin keeps its cells.")
        held += [(value, pair[1])]
    spelled: "dict[str, bool]" = {}
    for text in absent:
        if not isinstance(text, str):
            raise TextError("The inside record's few-values zone is damaged; the twin keeps its cells.")
        spelled[text] = True
    return held, comma, frozenset(spelled)


def _few_slot(places: "list[int]", place: int) -> int:
    """Which held value a number lies nearest, in Python integers: the index of the first of ``places`` (in order) at
    or above ``place``, moved down one where the one below is nearer or as near. ``places`` is never empty. No I/O."""
    low = 0
    high = len(places)
    while low < high:
        middle = (low + high) // 2
        if places[middle] < place:
            low = middle + 1
        else:
            high = middle
    if low >= len(places):
        return len(places) - 1
    if low > 0 and place - places[low - 1] <= places[low] - place:
        return low - 1
    return low


def few_values_replaced(zone: object, name: str, cells: "list[str]",
                        units: "list[str] | None" = None) -> "list[str] | None":
    """A finished twin column with each cell holding a plain number its entry does not hold written as one it holds;
    None where the zone guards no such column or no cell holds such a number.

    WHICH VALUE (lane L, plan P4-D612). Each value the entry holds asks for its real share of the column's cells that
    hold a plain number. Every number to write again is placed at the held value nearest it (`_few_slot`, the lower of
    two as near), and those slots are taken in order, the lowest first; a slot's cells take, in row order, the held
    values nearest that slot's own value among those the column still holds fewer times than their shares ask (the
    lower of two as near), as many as each lacks, then the next nearest; where none lacks any, the slot's own value.
    So a number drawn between two codes, a code few people hold and a value its band was written as nowhere in the
    real column become the codes the real column holds most often near them, and the column's counts move toward the
    real ones; a cell holding a held value never moves. WHERE ``units`` IS GIVEN (the twin's column naming the stay
    or patient, `few_unit`), the cells one unit holds of one number are written together, as one value (Codex's review
    of lane L, item 3: a patient's one value, split between two codes by row quotas), a unit taken whole even where
    its value lacks fewer cells.

    The cell keeps its own form: the text either side of its number and its decimals (a twin's `104.0` written
    `105.0`), its decimal mark a comma where the entry says so. A cell that holds no plain number, or a spelling of
    nothing the entry names (Codex's item 2: a declared `-9` written as a code), stands. Determinism: a fixed function
    of the zone, the name, the cells and the units (no draw); linear in the cells -- a search among at most
    `FEW_VALUES_MOST` held values a cell, then at most that many slots each read against them (Codex's item 6: a sort of
    every different number to write again was not). Raises `TextError` for a zone of another version or a damaged
    entry; TypeError for a cell that is not text; ValueError where ``units`` and the cells differ in length."""
    entries = _few_entries(zone)
    if name not in entries:
        return None
    held, comma, absent = _few_held(entries[name])
    if units is not None and len(units) != len(cells):
        raise ValueError("internal check: a twin's units and its column differ in length")
    holds: "dict[int, int]" = {}
    for value, _rows in held:
        holds[value] = 0
    places = [value * _BAND_SCALE for value, _rows in held]
    # ...the column's plain numbers: each held value's count, and the rows to write again by the held value they lie
    # nearest (at `_band_order`'s scale, Python integers), each slot's rows in row order -- in groups, one a unit's
    # cells of one number, where ``units`` is given, else one a row.
    slots: "dict[int, dict[str, list[int]]]" = {}
    numbered = 0
    for row in range(len(cells)):
        cell = cells[row]
        if not isinstance(cell, str):
            raise TypeError("internal check: a twin cell is text")
        bare = parsing.trimmed(cell)
        if bare in absent:
            continue
        found = _band_cell(cell, comma, False)
        if found is None:
            continue
        numbered = numbered + 1
        whole = _whole_of(cell, comma)
        if whole is not None and whole in holds:
            holds[whole] = holds[whole] + 1
            continue
        slot = _few_slot(places, _band_order(_band_key(found[1], found[2], found[3])))
        if slot not in slots:
            slots[slot] = {}
        key = f"{units[row]}\x1f{bare}" if units is not None else f"{row}"
        if key not in slots[slot]:
            slots[slot][key] = []
        slots[slot][key] += [row]
    if not slots:
        return None
    total = 0
    for _value, rows in held:
        total = total + rows
    out = list(cells)
    for slot in range(len(held)):
        if slot not in slots:
            continue
        groups = [slots[slot][key] for key in slots[slot]]
        at_group = 0
        while at_group < len(groups):
            # ...the held value nearest the slot's own that its column holds on fewer cells than its share asks, and
            # how many it lacks (rounded up); none lacking, the slot's own value, for every group left.
            choice = -1
            lacking = 0
            for at in range(len(held)):
                short = numbered * held[at][1] - holds[held[at][0]] * total
                if short <= 0:
                    continue
                if choice < 0 or abs(places[at] - places[slot]) < abs(places[choice] - places[slot]):
                    choice = at
                    lacking = (short + total - 1) // total
            if choice < 0:
                choice = slot
                lacking = len(cells)
            value = held[choice][0]
            taken = 0
            while at_group < len(groups) and (taken == 0 or taken < lacking):
                for row in groups[at_group]:
                    found = _band_cell(cells[row], comma, False)
                    if found is None:
                        continue
                    fraction = "0" * len(found[2])
                    number = ("-" if value < 0 else "") + f"{abs(value)}" + ((("," if comma else ".") + fraction)
                                                                            if fraction else "")
                    out[row] = found[0] + number + found[4]
                taken = taken + len(groups[at_group])
                at_group = at_group + 1
            holds[value] = holds[value] + taken
    return out


# -- the texts few people typed among numbers, dates and times (version 0.1.1, plan P4-D743) ---------------------------
#
# WHY. Beside its numbers a column of measurements holds what somebody typed where a number was expected: `not detected`,
# `<0.15`, and also a remark about one patient, with a name in it. A measurement of a thousand different spellings or
# fewer is dealt back spelling by spelling (`MODE_CENSUS`), whoever holds them, so version 0.1.0 wrote such a remark into
# the twin word for word: in columns of counts, scores and results, wherever no other cell held a telephone number, a
# date or a long number, for which alone the column was left out of that dealing (`inside_holds.held_spelling`). The rare
# zone (`RARE_ZONE`) guards columns of labels and of text, not these.
#
# WHAT IS DONE. Before any zone of the record reads a column of numbers, of dates or of times, each text in it that
# fewer people than the floor share is read as `text-1`, `text-2`, ... (`texts_of_few`), so no zone holds it and no step
# of the twin can write it. Two texts are one where they differ by their numbers alone (`typed_form`): `5 mg` and
# `12.5 mg`. Where the floor's people share a form, a cell whose NUMBERS point to one of them -- a day (`Mar 4 2021`,
# `3/14/2022`), a telephone number, `chart 1234` -- must be shared itself. A text without a letter stays, whoever typed it
# (`5-10`, `2+`), but one that reads as such a detail. A number stays, an amount with its signs (`<0.15`, `$12,500`) and a
# spelling of nothing (`N/A`).

# The most different cells of a form many people share that are asked what their numbers tell, while none of them tells.
_TELLING_LOOKED_AT = 10_000
# So many figures in the numbers of one text point to one person, however they are set apart: `3/14/2022`, `123 45 6789`,
# `555-0142`, `10001-1234`. One number is counted by its figures in a row alone: `100.1234 kg` is a weight.
_TELLING_FIGURES = 7
# The marks that open or close a text and say nothing of it: `(14.03.2022)`, `ref 90210.`
_OPENS_A_TEXT = " ([{\"'"
_CLOSES_A_TEXT = " .,;:!?)]}\"'"
# The signs an amount takes before its number and after it.
_BEFORE_AN_AMOUNT = "<>=\u2264\u2265~\u2248\u00b1$\u20ac\u00a3\u00a5 "
_AFTER_AN_AMOUNT = "%*+ "
# A word that says whose the number beside it is, as a hash sign does; after any other word, a whole number of so many
# figures is read as such a number too: hospitals, wards and studies each have an abbreviation of their own for one.
_RECORD_WORDS = frozenset(("chart", "record", "ssn", "acct", "account", "id", "case", "visit", "encounter", "accession",
                           "specimen", "sample", "serial", "policy", "member", "subscriber", "license", "licence", "plate",
                           "patient", "pt", "subject", "participant"))
_RECORD_FIGURES = 4
# A form this share of a column's cells wear (one in so many) is how the column writes its values, no text in it.
_OWN_FORM_PART = 2


def typed_form(cell: str) -> str:
    """A cell with each number in it read as one `0`, folded and its spaces evened: `12.5 mg` and `5  MG` are `0 mg`,
    and a plain number `0`. A dotted chain is no number (`192.0.2.12` is `0:0:0.0`). A fixed function of the text;
    raises TypeError for a cell that is not text; no I/O."""
    form = f"{parsing.folded(cell)}"
    form = form.replace("1", "0").replace("2", "0").replace("3", "0").replace("4", "0").replace("5", "0")
    form = form.replace("6", "0").replace("7", "0").replace("8", "0").replace("9", "0")
    while "00" in form:
        form = form.replace("00", "0")
    form = form.replace("0.0.0", "0:0:0")
    form = form.replace("0.0", "0")
    while "0,0" in form:
        form = form.replace("0,0", "0")
    while "  " in form:
        form = form.replace("  ", " ")
    return form


def _holds_a_letter(cell: str) -> bool:
    for character in cell:
        if _is_letter(character):
            return True
    return False


def _figures_in(cell: str) -> int:
    figures = 0
    for character in cell:
        figures = figures + (1 if _is_digit(character) else 0)
    return figures


def _reads_as_a_number(cell: str) -> bool:
    """Whether a cell is a number in either writing, with a point or a comma, one too large to hold or one that says
    minus twice included (`parsing.classify_number`). A day written with points, a network address and a telephone number
    with its country's sign (`14.03.2022`, `192.0.2.12`, `+13195550142`) are none, though the readers take each for
    one."""
    from synthtwin import taxonomy

    if (parsing.classify_number(cell) == parsing.NOT_A_NUMBER
            and parsing.classify_number(parsing.written_with_a_decimal_comma(cell)) == parsing.NOT_A_NUMBER):
        return False
    if typed_form(cell) in ("0", "-0"):
        return True
    return not (date_counts.a_date_alone(cell) or taxonomy.identifier_words_form(cell) in (
        taxonomy.WORDS_TELEPHONE, taxonomy.WORDS_NETWORK_ADDRESS))


def _without_its_marks(cell: str) -> str:
    """A text without the brackets, the quotes, the stops and the spaces around it: `14.03.2022.` is a day, though a
    chain of figures with a point behind it reads as a number."""
    bare = f"{cell}"
    while bare and bare[0] in _OPENS_A_TEXT:
        bare = bare[1:]
    while bare and bare[-1] in _CLOSES_A_TEXT:
        bare = bare[:-1]
    return bare


def _an_amount(text: str) -> bool:
    """Whether a cell is a number (`_reads_as_a_number`), or one with the signs an amount takes: `<0.15`, `>= 10`,
    `$12,500`, `40 %`, `12500*`; the marks around it are none of it (`_without_its_marks`)."""
    cell = _without_its_marks(text)
    if _reads_as_a_number(cell):
        return True
    bare = _without_its_signs(cell)
    return bool(bare) and len(bare) < len(cell) and _reads_as_a_number(bare)


def _without_its_signs(cell: str) -> str:
    """A text without the signs an amount takes before it and behind it (`<`, `~`, `*`, `?`)."""
    bare = f"{parsing.folded(cell)}"
    while bare and bare[0] in _BEFORE_AN_AMOUNT:
        bare = bare[1:]
    while bare and bare[-1] in _AFTER_AN_AMOUNT:
        bare = bare[:-1]
    return bare


def _names_a_record(cell: str) -> bool:
    """Whether a text holds a number that says whose it is: beside a hash sign or a word of `_RECORD_WORDS` (`#12`,
    `chart 12`), or a whole number of `_RECORD_FIGURES` figures or more after any word (`ref: 90210`, `krn1234`).
    An amount before its unit is none (`1200 ml`)."""
    if not _figures_in(cell):
        return False
    word, after, figures, whole = "", False, 0, True
    read = f"{parsing.folded(cell)}  "
    for at in range(len(read) - 1):
        character = read[at]
        if character == "#":
            return True
        if _is_digit(character):
            figures = figures + 1
            continue
        # ...a point or a comma goes on with a number where a figure follows it, and else ends the text's part.
        if figures and not (character in ".," and _is_digit(read[at + 1])):
            if (after or word) and whole and figures >= _RECORD_FIGURES:
                return True
            after, figures, whole = False, 0, True
        elif figures:
            whole = False
        if _is_letter(character):
            word = f"{word}{character}"
            continue
        if word in _RECORD_WORDS:
            return True
        after = after or bool(word)
        word = ""
    return False


def _reads_as_a_time(cell: str, hours: bool = False, own: str = "") -> bool:
    """Whether a cell is a date, a stamp or a time of day in any format the description reads, or in the one its column is
    written in (``own``: a layout, `layout {DD}-{MON}-{YY}`, or a system of counted days); in a column of ``hours`` a time
    of day alone: a day typed there is the day of the patient who has it, and no rule of dates reads it."""
    if parsing.clock_form(cell) is not None:
        return True
    if hours:
        return False
    if own in date_counts.MEMBERS:
        return date_counts.counted(own, cell) is not None
    for name in ((own,) if own else ()) + parsing.DATE_FORMATS:
        if parsing.parse_datetime(cell, name) is not None:
            return True
    return False


def _tells_by_its_numbers(text: str, dated: bool = False) -> bool:
    """Whether the numbers of a text point to one person, whoever shares its words: `_TELLING_FIGURES` figures in several
    numbers or in a row, a day (`Mar 4`, `3/2021`), a telephone number, a network address, a pair of coordinates, an age of
    90 or more, a record's number (`_names_a_record`). Two bare numbers of fewer figures do not (`5/10` is a score, `2-3` a
    range), nor does an amount, but among dates or times (``dated``) one of `_TELLING_FIGURES` figures or more: a
    telephone number is written so."""
    from synthtwin import taxonomy

    cell = _without_its_marks(text)
    if _an_amount(cell):
        return dated and _figures_in(cell) >= _TELLING_FIGURES
    form = f"{typed_form(cell)}"
    numbers = form.count("0")
    if (numbers > 1 and _figures_in(cell) >= _TELLING_FIGURES) or date_counts.a_date_alone(cell) or _names_a_record(cell):
        return True
    words = taxonomy.identifier_words_form(cell)
    if words == taxonomy.WORDS_MONTH_AND_DAY:
        return _holds_a_letter(cell) or numbers > 2
    return words in (taxonomy.WORDS_TELEPHONE, taxonomy.WORDS_FIGURES, taxonomy.WORDS_NETWORK_ADDRESS,
                     taxonomy.WORDS_COORDINATE_PAIR, taxonomy.WORDS_AGE_PAST_89)


def _may_be_a_remark(cell: str, dated: bool = False) -> bool:
    """Whether a text typed among numbers may say something of one person: it holds a letter, reads as a person's detail
    (`_a_detail`), or its numbers tell (`_tells_by_its_numbers`, ``dated`` as it reads it). No amount does otherwise."""
    return _tells_by_its_numbers(cell, dated) or (not _an_amount(cell) and (_holds_a_letter(cell) or _a_detail(cell)))


def texts_of_few(cells: "list[str]", keep: "list[str]", persons: "list[int] | None", floor: int,
                 dated: bool = False, hours: bool = False, own: str = "") -> "dict[str, str]":
    """What the record reads in place of each text of a column of numbers, dates or times that fewer than ``floor``
    different people share (``persons``, each row's person; each row its own where None).

    A cell is such a text where fewer people than the floor write its form (`typed_form`) and it may be a remark
    (`_may_be_a_remark`), or where the floor's people share the form, the cell's own numbers point to one person
    (`_tells_by_its_numbers`) and fewer write the cell itself. None of them is: a number or an amount, a missing spelling
    (``keep`` and `parsing.is_missing_text`), a cell in the form half the column's cells wear, and, in a column of
    dates or times (``dated``), a date or a time in any format the description reads and in the column's own (``own``:
    `25-MAR-21`, each such day a patient's or two); in one of times (``hours``), a time of day alone. Among dates, one
    known to the month alone that the floor's people write (`03/2019`, a registry's) is how the column writes its dates.
    The dates zone reads each and writes another in its place (`date_counts.a_month_only`).

    What it is read as: `text-1`, `text-2`, ..., a number a text in the order of their first rows, none the column holds
    already, its spellings kept apart by their capitals (`worn_apart`), so the column holds as many different values as
    before: more spellings of one text than that keeps apart are texts of their own. The dictionary is empty where no text
    is one. A fixed function of its arguments. Raises TypeError for a cell that is not text; no I/O."""
    kept = set(keep)
    forms: "dict[str, str]" = {}
    filled = 0
    worn: "dict[str, int]" = {}
    taken: "set[str]" = set()
    for each in cells:
        cell = _text(each)
        if cell in forms:
            form = forms[cell]
        else:
            form = typed_form(cell)
            if len(forms) < RARE_PARTS_MEMO:
                forms[cell] = form
            if form == "text-0":
                taken |= {parsing.folded(cell)}
        if form:
            filled = filled + 1
            worn[form] = (worn[form] if form in worn else 0) + 1
    if not [form for form in worn if worn[form] * _OWN_FORM_PART < filled]:
        return {}
    # ...the cells that may be such texts, in the order of their first rows: each cell of a form while fewer people than
    # the floor have written it, and each cell whose numbers tell.
    offered: "dict[str, str]" = {}
    people: "dict[str, list[int]]" = {}
    tells: "dict[str, bool]" = {}
    looked: "dict[str, int]" = {}
    telling: "set[str]" = set()
    level_people: "dict[str, list[int]]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        form = forms[cell] if cell in forms else typed_form(cell)
        if not form or worn[form] * _OWN_FORM_PART >= filled:
            continue
        person = persons[row] if persons is not None and row < len(persons) else row
        holding = people[form] if form in people else []
        if len(holding) < floor:
            offered[cell] = form
            if person not in holding:
                people[form] = holding + [person]
        if "0" not in form:
            continue
        if cell not in tells:
            seen = looked[form] if form in looked else 0
            if seen >= _TELLING_LOOKED_AT and form not in telling:
                continue
            looked[form] = seen + 1
            tells[cell] = _tells_by_its_numbers(cell, dated) and not (dated and (
                _reads_as_a_time(cell, hours, own) or (not hours and date_counts.a_month_only(cell) is not None)))
            if tells[cell]:
                telling |= {form}
                offered[cell] = form
        if tells[cell]:
            level = parsing.folded(cell)
            known = level_people[level] if level in level_people else []
            if len(known) < floor and person not in known:
                level_people[level] = known + [person]
    levels: "dict[str, list[str]]" = {}
    for cell in offered:
        if cell in kept or parsing.is_missing_text(cell) or (dated and _reads_as_a_time(cell, hours, own)):
            continue
        level = parsing.folded(cell)
        if len(people[offered[cell]]) < floor:
            aside = _may_be_a_remark(cell, dated)
        else:
            aside = cell in tells and tells[cell] and len(level_people[level]) < floor
        if aside and level not in levels:
            levels[level] = [cell]
        elif aside:
            levels[level] += [cell]
    out: "dict[str, str]" = {}
    step = 0
    for level in levels:
        spellings = levels[level]
        step = _next_text(step, taken, kept)
        apart = worn_apart(f"text-{step}", spellings) if len(spellings) > 1 else [f"text-{step}"]
        if apart is None:
            # ...more spellings than the capitals of one made-up text keep apart: each of them is a text of its own.
            apart = [f"text-{step}"]
            while len(apart) < len(spellings):
                step = _next_text(step, taken, kept)
                apart += [f"text-{step}"]
        for at in range(len(spellings)):
            out[spellings[at]] = apart[at]
    return out


def _next_text(step: int, taken: "set[str]", kept: "set[str]") -> int:
    """The next number after ``step`` whose `text-1` the column does not hold."""
    step = step + 1
    while f"text-{step}" in taken or f"text-{step}" in kept:
        step = step + 1
    return step


# A NUMBER OF SEVEN FIGURES OR MORE TYPED AMONG COUNTS OR RESULTS (plan P4-D747): a telephone number, a record's number or a
# day written without its marks, set down in the wrong field. It is a number to every reader, so it stood in the record
# and in the twin on the rows of the one who has it. Among numbers that nearly all -- all but one cell in
# `_LONGER_PART` -- have `_SHORT_FIGURES` figures or fewer before their mark, one that fewer people than the floor have is
# read by its size alone: its first figure, a five and noughts (`8123407` as `8500000`), the middle of the numbers that open
# so, or a nought for the five where that would be larger than any number of the column (`3195550142`, its largest, as
# `3000000000`): the range a column is held to stands. An analysis meets the same value out of range, and no part of the
# number stands: three figures of it would be the area of the telephone, or the month and the day of `3142022`. A true
# result of that length -- a virus counted in millions -- keeps its place among the others, and the mean of several of them.
_SHORT_FIGURES = 5
_LONGER_PART = 20
# ...a number that ends in so many noughts was rounded, so it is a result: `1250000`.
_ROUNDED = 3
# A number no farther from one of them than such a part of it opens with its first four figures.
_NEAR_PART = 10_000
# How many figures of a long number of few people the twin's report prints.
_SHOWN_FIGURES = 4
# The least number of `_TELLING_FIGURES` figures, and one past any telephone number, record number or day.
_LEAST_TYPED = 1_000_000
_MOST_TYPED = 1e30


def _figures_before(cell: str, comma: bool) -> int:
    """How many figures a cell writes before its decimal mark; with an exponent (`3.195550142e9`), how many its number
    has there."""
    if "e" in cell or "E" in cell:
        found = _figures_of(_long_read(cell, comma))
        if found is not None:
            return len(f"{abs(found[0])}") + found[1]
    mark = "," if comma else "."
    figures = 0
    for character in cell:
        if character == mark:
            break
        figures = figures + (1 if "0" <= character <= "9" else 0)
    return figures


def _typed_figures(cell: str, comma: bool) -> str:
    """The figures of a cell that is a whole number of `_TELLING_FIGURES` figures or more and nothing beside it but marks
    (`_number_in`), its sign and the noughts before it left out; '' for any other cell, for a rounded number (`_ROUNDED`),
    for one figure written over and over (`9999999`, a placeholder), and for a day or a network address whose points a
    decimal comma makes one number (`14.03.2022`), which is a text (`texts_of_few`)."""
    from synthtwin import taxonomy

    found = _figures_of(_long_read(_number_in(cell), comma))
    if found is None or not 0 <= found[1] < _ROUNDED:
        return ""
    figures = f"{_figures_at(abs(found[0]), found[1], 0)}"
    if len(figures) < _TELLING_FIGURES or figures == figures[0] * len(figures):
        return ""
    if typed_form(cell) not in ("0", "-0") and (
            date_counts.a_date_alone(cell) or taxonomy.identifier_words_form(cell) == taxonomy.WORDS_NETWORK_ADDRESS):
        return ""
    return figures


def _number_in(cell: str) -> str:
    """The number of a cell that is one with marks around it: `[3195550123]`, `3195550124;`, `~3195550126?`, a figure a
    spreadsheet keeps as text by the quote before it. The cell itself where it reads as a number, or where none is left."""
    if parsing.parse_number(cell) is not None:
        return cell
    bare = _without_its_marks(cell)
    return bare if parsing.parse_number(bare) is not None else _without_its_marks(_without_its_signs(bare)) or cell


def _by_its_size(cell: str, second: str = "5") -> str:
    """A number as its first figure, a five (or ``second``) and noughts, the noughts before it not counted; its sign, its
    marks and its exponent stay."""
    width, opening, _ending = _figures_written(cell)
    out = ""
    seen = 0
    for each in cell:
        if "0" <= each <= "9" and seen < width:
            seen = seen + 1
            out = out + (each if seen <= opening + 1 else second if seen == opening + 2 else "0")
        else:
            out = out + each
    return out


def _by_its_size_within(cell: str, ends: "typing.Collection[float]", comma: bool) -> str:
    """A number by its size alone (`_by_its_size`), with a nought for the five where that would stand past one of ``ends``,
    the largest and the smallest number of its column."""
    shown = _by_its_size(cell)
    number = parsing.parse_number(_long_read(_number_in(cell), comma))
    size = parsing.parse_number(_long_read(_number_in(shown), comma))
    if number is not None and size is not None:
        for end in ends:
            if abs(number) <= abs(end) < abs(size) and number * end > 0:
                return _by_its_size(cell, "0")
    return shown


def _ends_of(cells: "typing.Iterable[str]", comma: bool) -> "list[float]":
    """The smallest number below nought and the largest above it of some cells; nought where there is none."""
    low, high = 0.0, 0.0
    for cell in cells:
        number = parsing.parse_number(_long_read(_number_in(cell), comma))
        if number is not None:
            low, high = min(low, number), max(high, number)
    return [low, high]


def _longer_cells(cells: "list[str]", comma: bool) -> "tuple[int, int]":
    """How many cells hold a number of more than `_SHORT_FIGURES` figures before its mark, and how many are filled."""
    longer = 0
    filled = 0
    for each in cells:
        cell = _text(each)
        filled = filled + (1 if cell else 0)
        if len(cell) > _SHORT_FIGURES and _figures_before(cell, comma) > _SHORT_FIGURES:
            longer = longer + 1
    return longer, filled


def typed_numbers_of_few(cells: "list[str]", keep: "list[str]", persons: "list[int] | None", floor: int,
                         comma: bool = False) -> "dict[str, str]":
    """What the record reads in place of each number of `_TELLING_FIGURES` figures or more that fewer than ``floor``
    different people have among the counts or results of a column (``persons``, each row's person; each row its own where
    None): the number by its size alone, inside the range of the column's numbers (`_by_its_size_within`), every spelling
    and every row of it alike.

    Read so are the whole numbers (`_typed_figures`) of a column whose cells hold a number of more than `_SHORT_FIGURES`
    figures before its mark in one of `_LONGER_PART` at most; in any other column -- of amounts, of codes, of numbers a
    laboratory gives -- those alone that open with a plus and as many figures as a telephone number of another country.
    A missing spelling (``keep``) is none. The dictionary is empty where no number is one. One pass, and a second over a
    column that holds one. A fixed function of its arguments. Raises TypeError for a cell that is not text; no I/O."""
    from synthtwin import taxonomy

    longer, filled = _longer_cells(cells, comma)
    if not longer:
        return {}
    among_short = longer * _LONGER_PART <= filled
    kept = set(keep)
    figures_of: "dict[str, str]" = {}
    spellings: "dict[str, list[str]]" = {}
    people: "dict[str, list[int]]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        if len(cell) < _TELLING_FIGURES or not (among_short or "+" in cell) or cell in kept:
            continue
        if cell not in figures_of:
            figures = _typed_figures(cell, comma) if _figures_before(cell, comma) >= _TELLING_FIGURES else ""
            if figures and not among_short and not (
                    typed_form(cell) == "+0" and taxonomy.identifier_words_form(cell) == taxonomy.WORDS_TELEPHONE):
                figures = ""
            figures_of[cell] = figures
            if figures and figures not in spellings:
                spellings[figures] = [cell]
                people[figures] = []
            elif figures:
                spellings[figures] += [cell]
        figures = figures_of[cell]
        if not figures:
            continue
        person = persons[row] if persons is not None and row < len(persons) else row
        if len(people[figures]) < floor and person not in people[figures]:
            people[figures] += [person]
    ends = _ends_of(figures_of, comma) if spellings else []
    return {cell: _by_its_size_within(cell, ends, comma) for figures in spellings if len(people[figures]) < floor
            for cell in spellings[figures]}


def typed_numbers_stored(cells: "list[str]", keep: "list[str]", owners: "list[list[object]]", floor: int, comma: bool,
                         stored: "set[float]") -> "list[float]":
    """The numbers of `typed_numbers_of_few` that ``stored`` holds, lowest first, each counted under every person column of
    ``owners`` (rows where there is none) and named where fewer than ``floor`` people hold it under one of them. A
    description publishes a column's largest number where rows enough hold it, and they can be one patient's. One reading
    of the cells a person column. Raises TypeError for a cell that is not text; no I/O."""
    found: "set[float]" = set()
    for people in owners if owners else [None]:
        for cell in typed_numbers_of_few(cells, keep, typing.cast("list[int] | None", people), floor, comma):
            number = parsing.parse_number(_long_read(_number_in(cell), comma))
            if number is not None and number in stored:
                found |= {number}
    return sorted(found)


def numbers_aside(texts: "dict[str, str]") -> "list[str]":
    """The cells set aside of a column (`texts_of_few`, `typed_numbers_of_few`) that are numbers."""
    return [cell for cell in texts if parsing.parse_number(texts[cell]) is not None]


def whole_numbers_stored(held: object) -> "set[float]":
    """Every number of `_TELLING_FIGURES` figures or more before its point that some part of a description or of a private
    record holds as a number, whatever its place. Linear in what is held; no I/O."""
    found: "set[float]" = set()
    _whole_numbers_stored(held, found)
    return found


def _whole_numbers_stored(held: object, found: "set[float]") -> None:
    if isinstance(held, (list, tuple)):
        for each in held:
            _whole_numbers_stored(each, found)
    elif isinstance(held, dict):
        for key in held:
            _whole_numbers_stored(held[key], found)
    elif isinstance(held, (int, float)) and _LEAST_TYPED <= abs(held) < _MOST_TYPED:
        found |= {float(held)}


def typed_numbers_held(cells: "list[str]", stored: "set[float]", comma: bool) -> "list[float]":
    """The numbers of ``stored`` that a column nobody counted the people of may hold from a wrong field (plan P4-D747),
    lowest first: in a column of counts or results the whole ones of `_TELLING_FIGURES` figures or more, neither rounded
    nor one figure over and over (`_typed_figures`); in any other those a cell writes as a telephone number of another
    country. Raises TypeError for a cell that is not text; no I/O."""
    longer, filled = _longer_cells(cells, comma)
    if longer * _LONGER_PART <= filled:
        return [number for number in sorted(stored) if _typed_figures(f"{number!r}", False)]
    signed = [parsing.parse_number(_long_read(cell, comma))
              for cell in typed_numbers_of_few(cells, [], [0] * len(cells), 2, comma)]
    return sorted({number for number in signed if number is not None and number in stored})


def _near_one(number: float, ordered: "list[float]") -> bool:
    """Whether a number is one of ``ordered`` (lowest first) or lies within a `_NEAR_PART` part of one: a number drawn
    between two telephone numbers has their first figures, and the end of a range is the number and a half."""
    low = 0
    high = len(ordered)
    while low < high:
        middle = (low + high) // 2
        if ordered[middle] < number:
            low = middle + 1
        else:
            high = middle
    for at in (low - 1, low):
        if 0 <= at < len(ordered) and abs(number - ordered[at]) * _NEAR_PART <= abs(ordered[at]):
            return True
    return False


def typed_numbers_moved(cells: "list[str]", typed: "set[float]", comma: bool,
                        ends: "frozenset[float]" = frozenset()) -> "list[str] | None":
    """A finished twin column with each cell that holds one of ``typed``, or a number as near one as its first figures
    (`_near_one`), written by its size alone (`_by_its_size`), in its own form; None where no cell holds one. ``ends``
    are the largest and smallest numbers its description publishes, past which none is written (`_by_its_size_within`). One
    pass, each different cell read once. Raises TypeError for a cell that is not text; no I/O."""
    ordered = sorted(typed)
    renamed: "dict[str, str]" = {}
    looked_at: "set[str]" = set()
    for cell in cells:
        if cell in looked_at or not ordered:
            continue
        looked_at |= {cell}
        if len(cell) < _TELLING_FIGURES or _figures_before(cell, comma) < _TELLING_FIGURES:
            continue
        number = parsing.parse_number(_long_read(_number_in(cell), comma))
        if number is not None and _near_one(number, ordered):
            renamed[cell] = _by_its_size_within(cell, ends, comma)
    return [renamed[cell] if cell in renamed else cell for cell in cells] if renamed else None


def numbers_unshown(page: str, typed: "tuple[float, ...]", long_ones: "tuple[float, ...]") -> str:
    """A sentence of a twin's report with none of the numbers of few people in it: the report leaves with the twin, and prints
    a column's largest number, its percentiles and the ranges worked out from them as the description holds them (plan
    P4-D747).

    Each number the sentence writes that is one of ``typed``, or as near one as the end of a range (`_near_one`), stands by
    its size as the twin writes a column's largest (`_by_its_size`, a nought for the five); one of ``long_ones``, the long
    numbers of few people (`long_number`), with its first `_SHOWN_FIGURES` figures. Every other character stands, the sign
    of a number too, and so do a count (`1234567 row(s)`) and figures within a name (`_no_statistic`). One reading of the
    sentence. No I/O."""
    near = sorted([abs(each) for each in typed])
    exact = sorted([abs(each) for each in long_ones])
    out: "list[str]" = []
    at = 0
    begun = 0
    while at < len(page):
        if not "0" <= page[at] <= "9":
            at = at + 1
            continue
        end = _number_ends(page, at)
        written = page[at:end]
        shown = written
        if end - at >= _TELLING_FIGURES and not _no_statistic(page, at, end):
            number = parsing.parse_number(written)
            if number is not None and _near_one(number, near):
                shown = _by_its_size(written, "0")
            elif number is not None and _near_one(number, exact):
                shown = f"{float(f'{number:.{_SHOWN_FIGURES}g}')!r}"
        if shown != written:
            out += [page[begun:at], shown]
            begun = end
        at = end
    return _joined(out + [page[begun:]], "")


# The words after a number of the report that say it counts something: `1234567 row(s)`, `7000000 of its cells`.
_COUNTED = ("row", "cell", "value", "column", "people", "person", "patient", "of ")


def _no_statistic(page: str, start: int, end: int) -> bool:
    """Whether a number of a sentence is no number of a column: figures within a name (`RESULT_1234567`), or a count."""
    before, after = page[max(0, start - 1):start], page[end:end + 1]
    if any(beside and (beside == "_" or _is_letter(beside)) for beside in (before, after)):
        return True
    return after == " " and any(page[end + 1:end + 1 + len(word)] == word for word in _COUNTED)


def with_four_figures(text: str) -> str:
    """A text with each number of `_TELLING_FIGURES` characters or more in it written with `_SHOWN_FIGURES` figures."""
    out = ""
    at = 0
    while at < len(text):
        end = _number_ends(text, at) if "0" <= text[at] <= "9" else at + 1
        number = parsing.parse_number(text[at:end]) if end - at >= _TELLING_FIGURES else None
        out = out + (f"{float(f'{number:.{_SHOWN_FIGURES}g}')!r}" if number is not None else text[at:end])
        at = end
    return out


def _number_ends(page: str, start: int) -> int:
    """Where the number that begins at a place of a page ends: its figures, a point among them, and an exponent."""
    at = start
    point = False
    while at < len(page):
        each = page[at]
        if "0" <= each <= "9":
            at = at + 1
        elif each == "." and not point and at + 1 < len(page) and "0" <= page[at + 1] <= "9":
            point = True
            at = at + 1
        else:
            break
    if at + 2 < len(page) and page[at] in ("e", "E") and page[at + 1] in ("+", "-") and "0" <= page[at + 2] <= "9":
        at = at + 2
        while at < len(page) and "0" <= page[at] <= "9":
            at = at + 1
    return at


def a_day_reads_as_a_number(cells: "list[str]") -> bool:
    """Whether a column every cell of which is read as a number may hold a day or an address all the same: with a decimal
    comma a point only parts the figures, so `14.03.2022` and `192.0.2.12` are whole numbers. One pass; no I/O."""
    for cell in cells:
        if _two_points(cell):
            return True
    return False


def _two_points(cell: str) -> bool:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.count(".") > 1


def texts_stood_in(zone: object, name: str) -> bool:
    """Whether the census a column is dealt from (`MODE_CENSUS`) holds what stands for a text or a number of few people, so
    the twin's report says what it is: as the describing step counted them, for a column may hold a `text-1` of its own.
    Raises `TextError` for a zone of another version; no I/O."""
    entries = _entries(zone)
    entry = entries[name] if name in entries else {}
    counted = entry[TEXTS_ASIDE] if "census" in entry and TEXTS_ASIDE in entry else 0
    return isinstance(counted, int) and counted > 0


def set_aside(cells: "list[str]", texts: "dict[str, str]") -> "list[str]":
    """A column's cells with each text of few people read as what stands for it (`texts_of_few`); the same list where
    there is none. Raises nothing; no I/O."""
    return [texts[cell] if cell in texts else cell for cell in cells] if texts else cells


# -- the numbers few people have, in the texts the twin makes up (version 0.1.1, plan P4-D745) -------------------------
#
# WHY. A remark of the twin is made up from what the record keeps of the real ones: the words and the forms of a sentence
# that enough people write, and the numbers. For a word and for a form the people were counted; for a number they were not.
# Each stood in the record as somebody wrote it and was drawn again, so version 0.1.0 wrote into made-up remarks the year
# one patient was born in, the last four figures of a telephone number, and a chart number with its first figure changed.
# A list of short labels had the same fault where enough people share a label's WORDS (`chart 88213 lost`).
#
# WHAT IS DONE. The people of each number are counted over every row, eleven at most (`_numbers_of_few`), and a number that
# fewer people than the floor have is not learned: another stands in its place (`_numbers_stood_in`).
#  - A NUMBER THAT POINTS TO ONE PERSON -- a part of a telephone number or of an address, a record's number, a long one --
#    is drawn anew. A day, a time, a telephone number and the like are counted whole as well, because shared numbers can still
#    make one patient's day.
#  - A MEASURE (`pain 3`, `36.8`) becomes one of the nearest numbers that nobody or enough people have, which one is drawn.
#    Where every number around it is of few people as well (the ages of a hundred remarks, a curve's readings) it says
#    nothing of one person, and it stays (`_on_a_dense_scale`); a day or a time stays where all those around it are
#    somebody's as well (`_beside_in_time`), of a time a third of them: any made-up one is then somebody's by chance.
#  - In a label only the first kind is touched, and only in a text in words: a code, a size and a dose stay.
# A made-up text that holds one of these still, or says an age of 90 or more, is not written (`_tells_of_few`). A column
# without such numbers is written as before.
#
# ONE READER OF AN OLD AGE (plan P4-D771). Whether a number says the age of one person above 89, by itself or by a year of birth,
# is asked of the function the last check asks (`taxonomy.old_ages_said`, `taxonomy.old_years_of_birth`), of one number while a
# column is learned and of the whole text before one is written. The writer had asked for the first identifier of any kind near the
# number instead, so `99 yo` beside a record's number or a name was no age to it, and the twin said it.

# The entry's filter of the numbers few people have, {} where there are none; a record of version 0.1.0 has no such word.
NUMBERS_OF_FEW = "numbers_of_few"
# A minute says nothing of one person where one in this many of the minutes around it is somebody's.
_CLOCKS_HELD = 3
# How a number points to one person: not at all, being a measure or a part of a time; as a long number, written within a
# tenth of itself; as that person's alone, drawn anew; as a part of a day; of a network's address; or of a telephone
# number and the like. A part of `_PART_FIGURES` figures or fewer says nothing alone: the whole is asked for, not the part.
_NEAR, _CLOCK, _TENTH, _ANEW, _DAY, _ADDRESS, _PART = 0, 1, 2, 3, 4, 5, 6
_PART_FIGURES = 3
# The words that may stand between the numbers and the name of one day (`4th of March`), and between a record's word and
# its number (`chart no. 1234`); and how many marks and spaces may stand between two numbers written together.
_WITHIN_A_DAY = frozenset(("th", "st", "nd", "rd", "of", "de", "del"))
_BEFORE_ITS_NUMBER = frozenset(("no", "nr", "num", "number"))
_APART_MOST = 3
# The words after a number that say it is an amount: `5000 units`.
_UNITS = frozenset(("unit", "units", "u", "iu", "mg", "mcg", "ug", "g", "kg", "lb", "lbs", "oz", "ml", "l", "dl", "cc", "mm", "cm",
                    "m", "km", "meq", "mmol", "mol", "kcal", "cal", "cells", "copies", "steps", "mmhg", "bpm", "kpa", "hz"))
# The words that say a number with a point is a part of a place, and the decimals such a one has at least.
_PLACE_WORDS = frozenset(("lat", "latitude", "latitud", "lon", "long", "lng", "longitude", "longitud", "gps"))
_PLACES_LEAST = 3
# A number with a point beside a record's word is its number from so many figures in all (`_a_record_with_a_point`).
_RECORD_POINTED = 5
# So many letters and figures run together, in two numbers and two words or more, are one person's as well: `1EG4-TE5-MK73`.
_MIXED_LEAST = 7
_MIXED_MARKS = ("-", "_", "/", ".")
# Where the figures of the other alphabets begin that people write numbers with, each its nought and nine more in a row:
# Arabic and Persian, N'Ko, the ten of India, Thai, Lao, Tibetan, Burmese, Khmer, Mongolian, and the wide ones.
_OTHER_NOUGHTS = (0x0660, 0x06F0, 0x07C0, 0x0966, 0x09E6, 0x0A66, 0x0AE6, 0x0B66, 0x0BE6, 0x0C66, 0x0CE6, 0x0D66, 0x0DE6,
                  0x0E50, 0x0ED0, 0x0F20, 0x1040, 0x17E0, 0x1810, 0xFF10)
# How many pieces of a text before a year are handed to its one reader (`taxonomy.an_old_year_of_birth`), more than it looks at; how
# many with no space among them before a number, or after it, to the reader of ages; and no person is older than this.
_BIRTH_PIECES = 40
_PIECES_BESIDE = 28
_CENSUS_AGES = 125
# Every month has so many days.
_EVERY_MONTH = 28
# A measure's stand-in is one of the nearest so many numbers, looked for so many steps away.
_NEAR_KEPT = 6
_NEAR_MOST = 400
# The first three figures of a postal code whose area holds 20,000 people or fewer (the list Safe Harbor's guidance gives
# from the census of 2000, and those the census of 2010 adds): no made-up number of five or nine figures opens with them.
_SMALL_POSTAL_AREAS = frozenset(("036", "059", "063", "102", "202", "203", "204", "205", "369", "556", "692", "753", "772",
                                 "790", "821", "823", "830", "831", "878", "879", "884", "890", "893"))


def _plain_figures(word: str) -> str:
    """A word that is a number in the figures of another alphabet (`\u0669\u0664`), in plain figures; '' for every other."""
    plain = ""
    for character in word:
        opening = [first for first in _OTHER_NOUGHTS if first <= ord(character) < first + 10]
        if not opening:
            return ""
        plain = plain + _DIGITS[ord(character) - opening[0]]
    return plain


def _tokens_read(cell: str) -> "list[tuple[str, str]]":
    """The pieces of a text (`word_tokens`, `dated`), with an age of 90 or more that it writes in words or in the figures of
    another alphabet put in plain ones (`taxonomy.ages_in_figures`), and so a year of birth that shows one (`_says_90`): as
    a word many people write it would be kept, and every reader of ages reads plain figures. Every other text is read as
    it stands."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    from synthtwin import taxonomy

    tokens = dated(word_tokens(taxonomy.ages_in_figures(cell)))
    if cell.isascii():
        return tokens
    plain = [_plain_figures(written) if kind == "w" else "" for kind, written in tokens]
    if not any(plain):
        return tokens
    read = [("n", figures) if figures else token for figures, token in zip(plain, tokens)]
    return [read[at] if plain[at] and (_says_90(read, at) or _born_long_ago(read, at)) else tokens[at]
            for at in range(len(tokens))]


def _holds_a_figure(cell: str) -> bool:
    for figure in _DIGITS:
        if figure in cell:
            return True
    return False


def _figured(token: "tuple[str, str]") -> bool:
    """Whether a piece of a text is a number, a part of a day in figures among them."""
    return token[0] in ("n", "dd", "dy") or (token[0] == "dm" and _is_digit(token[1][:1]))


def _joins(tokens: "list[tuple[str, str]]", last: int, at: int) -> bool:
    """Whether a number is written together with the one before it: nothing between them but `_APART_MOST` marks and
    spaces, none of them a mark that cuts a list, and neither a measure. Between two numbers of `_PLACES_LEAST` decimals
    or more any mark may stand."""
    if at - last > _APART_MOST + 1:
        return False
    listed = False
    for kind, written in tokens[last + 1:at]:
        if kind == "w" or (kind == "s" and "\n" in written):
            return False
        listed = listed or written in (",", ";", "|")
    decimals = [len(_number_parts(written)[2]) for written in (tokens[last][1], tokens[at][1])]
    return min(decimals) >= _PLACES_LEAST if max(decimals) else not listed


def _a_unit_after(tokens: "list[tuple[str, str]]", at: int) -> bool:
    """Whether the word after a number says it is an amount: `5000 units`, `250mg`."""
    for kind, written in tokens[at + 1:at + 3]:
        if kind == "w":
            return _lowered(written) in _UNITS
    return False


def _beside_a_month(tokens: "list[tuple[str, str]]", at: int, step: int) -> int:
    """The place of the number beside a month's name (or beside a day's number), before or after it, nothing between them
    but marks, spaces and the words of a day (`4th of March`, `March 4, 1934`); -1 where there is none (`may 5 mg`)."""
    for place in range(at + step, at + step * (_APART_MOST + 3), step):
        if not 0 <= place < len(tokens):
            return -1
        kind, written = tokens[place]
        if kind == "n":
            return -1 if _a_unit_after(tokens, place) else place
        if kind not in ("s", "o") and (kind != "w" or _lowered(written) not in _WITHIN_A_DAY):
            return -1
    return -1


def _days_said(tokens: "list[tuple[str, str]]") -> "list[tuple[int, int]]":
    """The days of a text (`dated`), and its months of a year, each by its first and its last place: the three parts of one
    `dated` read, and a month's name with the number of the day, of the year or of both beside it."""
    found: "list[tuple[int, int]]" = []
    parts = [at for at in range(len(tokens)) if tokens[at][0] in ("dd", "dm", "dy")]
    for first in range(0, len(parts) - 2, 3):
        found += [(parts[first], parts[first + 2])]
    for at in range(len(tokens)):
        if tokens[at][0] != "w" or not _named_month(tokens[at][1]):
            continue
        before, after = _beside_a_month(tokens, at, -1), _beside_a_month(tokens, at, 1)
        if before >= 0 and not _a_day(tokens[before][1]):
            before = -1
        if after >= 0 and _a_year(tokens[after][1]):
            found += [(before if before >= 0 else at, after)]
        elif before >= 0:
            found += [(before, at)]
        elif after >= 0 and _a_day(tokens[after][1]):
            year = _beside_a_month(tokens, after, 1)
            found += [(at, year if year >= 0 and _a_year(tokens[year][1]) else after)]
    return found


def _stretches(tokens: "list[tuple[str, str]]") -> "list[tuple[int, int, int]]":
    """The numbers of a text (`dated`) that are written together, each stretch by its first and its last place, and `_DAY`
    or `_CLOCK` where it is a day (`_days_said`) or a time (`10:35`), `_ANEW` where it is a record's number written in
    groups (`_records_in_groups`), else -1: `212 555 0142`, `40.7511, -73.9902`. A number that stands alone is a stretch of
    its own, and so are a measure and each whole number of a list."""
    found = [(first, last, _DAY) for first, last in _days_said(tokens)]
    taken = {at for first, last, _how in found for at in range(first, last + 1)}
    for first, last in _records_in_groups(tokens):
        if not any(at in taken for at in range(first, last + 1)):
            found += [(first, last, _ANEW)]
            taken |= {at for at in range(first, last + 1)}
    first = last = how = -1
    for at in range(len(tokens)):
        if at in taken or tokens[at][0] != "n":
            continue
        timed = at > 1 and tokens[at - 1][1] == ":" and last == at - 2
        ahead = at + 2 < len(tokens) and tokens[at + 1][1] == ":" and tokens[at + 2][0] == "n"
        if first >= 0 and (timed or (how < 0 and not ahead and _joins(tokens, last, at)
                                     and not any(place in taken for place in range(last, at)))):
            last = at
            continue
        if first >= 0:
            found += [(first, last, how)]
        first, last, how = at, at, (_CLOCK if ahead else -1)
    if first >= 0:
        found += [(first, last, how)]
    return found


def _records_in_groups(tokens: "list[tuple[str, str]]") -> "list[tuple[int, int]]":
    """The numbers beside a word that says whose they are which are written in groups, each by its first and its last place:
    `chart 12,268`, `case 1,23,456`. A comma parts a list of numbers elsewhere (`_joins`); between groups of two figures or
    three, three in the last, and beside such a word, it parts the thousands of one. A unit after it says an amount
    (`sample 12,268 cells`), as after a number with a point (`_a_record_with_a_point`)."""
    found: "list[tuple[int, int]]" = []
    at = 0
    while at < len(tokens):
        first = at
        at = at + 1
        if tokens[first][0] != "n" or len(tokens[first][1]) > _PART_FIGURES or not parsing.is_digit_text(tokens[first][1]):
            continue
        last = first
        while (last + 2 < len(tokens) and tokens[last + 1][1] == "," and tokens[last + 2][0] == "n"
               and len(tokens[last + 2][1]) in (_PART_FIGURES - 1, _PART_FIGURES) and parsing.is_digit_text(tokens[last + 2][1])):
            last = last + 2
        if (last > first and len(tokens[last][1]) == _PART_FIGURES and _record_word_before(tokens, first)
                and not _a_unit_after(tokens, last)):
            found += [(first, last)]
        at = last + 1
    return found


def _a_record_with_a_point(tokens: "list[tuple[str, str]]", first: int, last: int) -> bool:
    """Whether a number with a point beside a record's word can be the record's own: `_PLACES_LEAST` figures or more behind
    the point, or `_RECORD_POINTED` in all, and no unit after it: `chart 12.268`, `case 22.0415`, not `visit 36.8`."""
    _sign, whole, after = _number_parts(tokens[first][1])
    return first == last and (len(after) >= _PLACES_LEAST or len(whole + after) >= _RECORD_POINTED) and not _a_unit_after(
        tokens, last)


def _record_word_before(tokens: "list[tuple[str, str]]", at: int) -> str:
    """The word before a number that says whose it is (`_RECORD_WORDS`), or `#`; '' where none stands there."""
    for back in range(at - 1, max(-1, at - 3 - _APART_MOST), -1):
        kind, written = tokens[back]
        if written == "#":
            return "#"
        if kind == "w" and _lowered(written) not in _BEFORE_ITS_NUMBER:
            return _lowered(written) if _lowered(written) in _RECORD_WORDS else ""
        if _figured(tokens[back]):
            return ""
    return ""


def _a_track(numbers: "list[str]") -> bool:
    """Whether a list of numbers with a point is a row of places: every other one within a degree, the two apart."""
    values = [_number_value(written) for written in numbers]
    one, other = values[0::2], values[1::2]
    return (len(one) == len(other) and max(one) - min(one) < 1 and max(other) - min(other) < 1
            and abs(one[0] - other[0]) > 2 and max(abs(value) for value in values) <= 180)


def _points(text: str, numbers: "list[str]") -> int:
    """How several numbers written together point to one person: `_DAY`, a month and a day or a month of a year;
    `_ADDRESS`, of a network; `_ANEW`, a pair of coordinates; `_PART`, a telephone number, and `_TELLING_FIGURES` figures
    or more cut by dashes or points, opened by a nought or holding a long number; `_NEAR`, as many figures side by side,
    which say it only whole; -1, nothing (`120/80`, `4-5`, a list of measures)."""
    from synthtwin import taxonomy

    if "." in numbers[0]:
        return _ANEW if (taxonomy.a_coordinate_pair(text) if len(numbers) == 2 else _a_track(numbers)) else -1
    form = taxonomy.identifier_words_form(f"x {text}")
    if form == taxonomy.WORDS_NETWORK_ADDRESS:
        return _ADDRESS
    if form == taxonomy.WORDS_TELEPHONE or form == taxonomy.WORDS_FIGURES:
        return _PART
    if len(numbers) < 4 and (form == taxonomy.WORDS_MONTH_AND_DAY or date_counts.a_date_alone(text)):
        return _DAY
    if _figures_in(text) < _TELLING_FIGURES:
        return -1
    cut = text[:1] in ("0", "+") or "-" in text or "." in text
    return _PART if cut or any(len(written) >= _RECORD_FIGURES for written in numbers) else _NEAR


def _said_together(tokens: "list[tuple[str, str]]", first: int, last: int, how: int,
                   told: "dict[str, int]") -> "tuple[str, int]":
    """What a stretch of numbers says, folded, where it points to one person read whole, and how (`_points`; `_ANEW` for
    a whole number of `_PART_FIGURES` figures or more beside a word that says whose it is: `case 7` names nobody); '' and
    -1 for every other. A day and a time (``how``) are always read whole. ``told`` keeps what was read before."""
    text = _joined([written for _kind, written in tokens[first:last + 1]], "")
    grouped = how == _ANEW
    if how < 0 and first < last:
        if text in told:
            how = told[text]
        else:
            how = _points(text, [written for kind, written in tokens[first:last + 1] if kind == "n"])
            if len(told) < RARE_PARTS_MEMO:
                told[text] = how
    pointed = "." in tokens[first][1]
    whose = _record_word_before(tokens, first) if grouped or (
        how <= _NEAR and _figures_in(text) >= _PART_FIGURES
        and (not pointed or _a_record_with_a_point(tokens, first, last))) else ""
    if whose:
        # ...one with a point is drawn among all of its width, as the parts of a telephone number are: within a tenth of
        # itself (`_another_number`) its first figures would stand.
        return f"{whose} {parsing.folded(text)}", _PART if pointed else _ANEW
    return (parsing.folded(text) if how >= 0 else ""), how


def _alone(tokens: "list[tuple[str, str]]", at: int, placed: bool) -> int:
    """How a number points to one person by itself: `_ANEW` one of `_TELLING_FIGURES` figures or more or opened by a nought,
    or one with a point in a text that names a place (``placed``); `_TENTH` one of `_RECORD_FIGURES` or more, a year only
    where a person born in it is 90 or older; `_NEAR` a measure, and any number a unit follows."""
    _sign, before, after = _number_parts(tokens[at][1])
    if after:
        return _ANEW if placed and len(after) >= _PLACES_LEAST else _NEAR
    if len(before) < _RECORD_FIGURES or _a_year(before) >= _first_year_kept() or _a_unit_after(tokens, at):
        return _NEAR
    return _ANEW if len(before) >= _TELLING_FIGURES or before[:1] == "0" else _TENTH


def _mixed_runs(tokens: "list[tuple[str, str]]") -> "list[tuple[int, int]]":
    """The runs of letters and figures no space cuts that are written as one person's number is (`_MIXED_LEAST`), each by
    its first and its last place. One with a unit in it is an amount: `10mg/5ml`; and colons cut one, but in the address
    of a device, six pairs."""
    found: "list[tuple[int, int]]" = []
    colons = sum(1 for _kind, written in tokens if written == ":")
    for marks in (_MIXED_MARKS, (":",)) if colons > 4 else (_MIXED_MARKS,):
        first = 0
        for at in range(len(tokens) + 1):
            if at < len(tokens) and (_figured(tokens[at]) or tokens[at][0] == "w" or tokens[at][1] in marks):
                continue
            run = tokens[first:at]
            words = [written for kind, written in run if kind == "w"]
            numbers = [written for kind, written in run if kind != "w" and _is_digit(written[-1:])]
            if len(words) > 1 and len(numbers) > 1 and not any(_lowered(written) in _UNITS for written in words):
                size = sum(len(written) for written in words + numbers)
                text = _joined([written for _kind, written in run], "")
                pairs = [len(pair) for pair in f"{text}".split(":")]
                if size >= _MIXED_LEAST and (":" not in marks or pairs == [2] * 6):
                    found += [(first, at - 1)]
            first = at + 1
    return found


def _numbers_said(tokens: "list[tuple[str, str]]", told: "dict[str, int]",
                  labels: bool = False) -> "tuple[list[tuple[str, int, int]], dict[int, int]]":
    """The stretches of a text (`dated`) that point to one person read whole (`_said_together`, `_mixed_runs`), each with
    its first and its last place, and the places of its numbers, each with how it points to one person (`_alone`, or as
    its stretch does); in ``labels`` an age of 90 or more, or a year of birth that shows one, does as well."""
    whole: "list[tuple[str, int, int]]" = []
    places: "dict[int, int]" = {}
    placed = any(kind == "n" and "." in written for kind, written in tokens) and any(
        kind == "w" and _lowered(written) in _PLACE_WORDS for kind, written in tokens)
    for first, last, kind in _stretches(tokens):
        said, how = _said_together(tokens, first, last, kind, told)
        if said and not (labels and how <= _CLOCK):
            whole += [(said, first, last)]
        for at in range(first, last + 1):
            if _figured(tokens[at]):
                places[at] = how if how > _NEAR else _alone(tokens, at, placed)
                if labels and places[at] <= _CLOCK and _says_90(tokens, at):
                    places[at] = _TENTH
    if len(places) > 1:
        for first, last in _mixed_runs(tokens):
            whole += [(parsing.folded(_joined([written for _kind, written in tokens[first:last + 1]], "")), first, last)]
            for at in range(first, last + 1):
                if at in places:
                    places[at] = _PART
    return whole, places


def _asked(tokens: "list[tuple[str, str]]", places: "dict[int, int]", labels: bool) -> "list[int]":
    """The places of the numbers the floor of people is asked of one by one: no part of a time, and none of
    `_PART_FIGURES` figures or fewer that points to one person as a part of something (a day, a telephone number, a number
    beside a record's word: each is read whole); of ``labels`` only those that point to one person."""
    return [at for at in places if places[at] == _TENTH or (places[at] == _NEAR and not labels)
            or (places[at] > _TENTH and len(tokens[at][1]) > _PART_FIGURES)]


def _a_text_in_words(tokens: "list[tuple[str, str]]") -> bool:
    """Whether a label is a text in words and no code: a word of two letters or more, and a space."""
    return any(kind == "s" for kind, _written in tokens) and any(
        kind in ("w", "dm") and len(written) > 1 and not _is_digit(written[:1]) for kind, written in tokens)


def _points_in_words(tokens: "list[tuple[str, str]]", told: "dict[str, int]") -> bool:
    """Whether a label is a text in words with a number that points to one person (`_numbers_said`): `chart 88213 lost`."""
    if not any(_figured(token) for token in tokens) or not _a_text_in_words(tokens):
        return False
    places = _numbers_said(tokens, told, True)[1]
    return any(places[at] > _CLOCK for at in places)


def _on_a_dense_scale(written: str, people: "dict[str, list[int]]", floor: int) -> bool:
    """Whether a measure has only numbers of few people within `_NEAR_KEPT` steps on either side, of those as long as it:
    on a scale whose every value some few people have (the ages in a hundred remarks, a list of readings to the
    thousandth) a value says nothing of one of them, and none stands near that could be written in its place."""
    sign, whole, after = _number_parts(written)
    padded = len(whole) if len(whole) > 1 and whole[:1] == "0" else 0
    value = int(whole + after)
    for unit in range(max(0, value - _NEAR_KEPT), value + _NEAR_KEPT + 1):
        beside = _number_at(sign, unit, len(after), padded)
        if len(beside) == len(written) and (beside not in people or len(people[beside]) >= floor):
            return False
    return True


def _beside_in_time(tokens: "list[tuple[str, str]]", first: int, last: int, how: int) -> "list[str]":
    """The days (or, of a time, the minutes) within `_NEAR_KEPT` of one, each written as it is and folded: the number of
    the day of the month changed, of a month of a year the month's."""
    numbers = [at for at in range(first, last + 1) if _figured(tokens[at])]
    short = [at for at in numbers if len(tokens[at][1]) < 3]
    day = _day_of_a_month(tokens, first, last)
    if day < 0:
        # ...in figures alone, the second number: `3/14`, `3/4/34`, `10:35`; `1934-03` has one.
        day = short[1] if len(short) > 1 else (short[0] if short else -1)
    if day < 0:
        return []
    least, most = (0, 59) if how == _CLOCK else (1, _EVERY_MONTH if len(short) > 1 or tokens[day][0] == "dd" else 12)
    value, width = int(tokens[day][1]), len(tokens[day][1]) if tokens[day][1][:1] == "0" else 0
    before = _joined([written for _kind, written in tokens[first:day]], "")
    after = _joined([written for _kind, written in tokens[day + 1:last + 1]], "")
    return [parsing.folded(before + _padded(f"{each}", width) + after)
            for each in range(max(least, value - _NEAR_KEPT), min(most, value + _NEAR_KEPT) + 1) if each != value]


def _all_somebodys(beside: "list[str]", people: "dict[str, list[int]]", clock: bool) -> bool:
    """Whether the days around one are all somebody's; of a time, or a length of time in hours and minutes, one in
    `_CLOCKS_HELD` of the minutes around it: it names no day, and where that many are somebody's (`96:40`, the hours of a
    stay in a table of 20,000) too few are nobody's for a column of them to be made up (plan P4-D761)."""
    held = len([each for each in beside if each in people])
    return held * _CLOCKS_HELD >= len(beside) if clock else held == len(beside)


def _numbers_of_few(cells: "list[str]", tokens_of: "list[list[tuple[str, str]]]", persons: "list[int] | None", floor: int,
                    labels: bool) -> "dict[str, object]":
    """The filter of the numbers of a column of texts that fewer than ``floor`` different people have (``persons``, each row's
    person; each row its own where None), each as it is written, and of the stretches few people have that point to one
    person read whole; {} where there is none.

    Every row is read, not only those the column is learned from (``tokens_of``), and no more than ``floor`` people are
    kept a number. In a column of ``labels`` only the numbers that point to one person are counted, in the texts in words
    alone, and none is where no text learned from holds one. A measure on a dense scale is no number of few people
    (`_on_a_dense_scale`), and neither is a day, or a time, whose neighbours all are somebody's too (`_beside_in_time`):
    where every day of the years is some patient's, a made-up day is one of theirs by chance. Raises TypeError for a cell
    that is not text; no I/O."""
    told: "dict[str, int]" = {}
    # ...A MADE-UP TEXT CAN SAY AN OLD AGE WHERE NO REAL ONE DOES (plan P4-D771): numbers of one length are drawn from one another, so
    # `aged 71` beside `weight 106` came out as `aged 106`. Wherever a number can come out as one of 90 to 125, or as a year, the
    # filter is there for the writer to ask, with nothing in it but its own mark.
    marked = any(_may_come_out_old(token) for tokens in tokens_of for token in tokens)
    if labels and not any(_points_in_words(tokens, told) for tokens in tokens_of):
        return _filter_of([_SEP]) if marked else {}
    people: "dict[str, list[int]]" = {}
    measures: "set[str]" = set()
    theirs: "set[str]" = set()
    beside: "dict[str, list[str]]" = {}
    clocks: "set[str]" = set()
    read: "dict[str, list[str]]" = {}
    for row in range(len(cells)):
        cell = _text(cells[row])
        if cell in read:
            asked = read[cell]
        elif not _holds_a_figure(cell):
            continue
        else:
            tokens = dated(word_tokens(cell))
            asked = []
            if not labels or _a_text_in_words(tokens):
                whole, places = _numbers_said(tokens, told, labels)
                for at in _asked(tokens, places, labels):
                    asked += [tokens[at][1]]
                    # ...the last four figures of a telephone number are a measure too where every four are somebody's.
                    if (places[at] == _NEAR or (places[at] == _DAY and not _born_90_ago(tokens[at][1]))
                            or (places[at] == _PART and len(tokens[at][1]) == _PART_FIGURES + 1)):
                        measures |= {tokens[at][1]}
                    else:
                        theirs |= {tokens[at][1]}
                for said, first, last in whole:
                    asked += [said]
                    how = max([places[at] for at in places if first <= at <= last])
                    if said not in beside and (how == _DAY or how == _CLOCK):
                        beside[said] = _beside_in_time(tokens, first, last, how)
                        if how == _CLOCK:
                            clocks |= {said}
            if len(read) < RARE_PARTS_MEMO and len(cell) <= FRESH_CAP:
                read[cell] = asked
        person = persons[row] if persons is not None and row < len(persons) else row
        for each in asked:
            _people_add(people, each, person, floor)
    few = [each for each in people if len(people[each]) < floor
           and not (each in measures and each not in theirs and _on_a_dense_scale(each, people, floor))
           and not (each in beside and len(beside[each]) >= _NEAR_KEPT and _all_somebodys(beside[each], people, each in clocks))]
    if not few and not marked:
        return {}
    return _filter_of(few or [_SEP])


def _filter_of(readings: "list[str]") -> "dict[str, object]":
    """A filter that holds these readings, as the record keeps one."""
    found = _filter_new(len(readings))
    for each in readings:
        _filter_add(found, each)
    return _filter_written(found)


def _may_come_out_old(token: "tuple[str, str]") -> bool:
    """Whether another number of this one's length may be drawn in its place that is one of 90 to 125 or a year: one of two to four figures."""
    return _figured(token) and 2 <= len(_number_parts(token[1])[1]) <= 4


def _a_small_postal_area(written: str) -> bool:
    """Whether a number of five or nine figures opens as a postal code of an area of 20,000 people or fewer."""
    return len(written) in (ZIP_FIGURES, ZIP_PLUS_FOUR_FIGURES) and written[:3] in _SMALL_POSTAL_AREAS and "." not in written


def _number_at(sign: str, unit: int, places: int, padded: int = 0) -> str:
    """A number written from the units of its last place: 389 of three places is `0.389`."""
    after = "." + _padded(f"{unit % 10 ** places}", places) if places else ""
    return sign + _padded(f"{unit // 10 ** places}", padded) + after


def _another_number(written: str, few: "dict[str, object]", state: "list[int]", how: int, openings: "dict[str, str]",
                    least: int = 0, most: int = 0) -> str:
    """Another number in the form of ``written``, one that ``few`` does not hold. One that points to one person (``how``)
    is drawn among all of its width, a part of a network's address among all of those, one with a point and one of
    `_TENTH` within a tenth of itself; a measure and a year become one of the nearest, drawn as well, so nobody reads the
    first back from the second. None is a year of birth that shows an age of 90 or more; ``least`` and ``most`` bound a
    day of a month and an age. A number of `OPENING_RUN` figures or more opens as no real one of its width does, where a
    figure is left, and one of five or nine not as a postal code of a small area."""
    sign, whole, after = _number_parts(written)
    places = len(after)
    value = int(f"{whole}{after}" or "0")
    padded = len(whole) if len(whole) > 1 and whole[:1] == "0" else 0
    low = 0 if padded or len(whole) < 2 else 10 ** (len(whole) - 1 + places)
    high = 10 ** (len(whole) - (1 if padded else 0) + places) - 1
    anew = how > _CLOCK
    if how == _PART and len(whole) == _PART_FIGURES and whole[:1] not in ("0", "1") and not places:
        # ...an area code opens with neither a nought nor a one.
        low = 2 * 10 ** (_PART_FIGURES - 1)
    if most:
        low, high = least, most
        value = max(low - 1, min(value, high + 1))
    elif how == _ADDRESS:
        low, high, padded = 1, 254, 0
    elif how != _ANEW and how != _PART and _a_year(written):
        low, high, anew = _first_year_kept(), 2099, False
        value = max(value, low - 1)
    elif how == _TENTH or (how == _ANEW and places):
        wide = max(value // 10, 10 ** places // 2, _NEAR_KEPT)
        low, high = max(0 if places else low, value - wide), value + wide if places else min(high, value + wide)
    taken = openings[f"{len(whole)}"] if len(whole) >= OPENING_RUN and f"{len(whole)}" in openings else ""
    free = [figure for figure in "987654321" if figure not in taken]
    grown = 0
    for _turn in range(WIDEN_MOST):
        found: "list[str]" = []
        steps = [low + _below(state, high - low + 1) for _try in range(TRIES * 4)] if anew else [
            value + (step + 1) // 2 * (1 if step % 2 else -1) for step in range(1, 2 * _NEAR_MOST + 1)]
        for unit in steps:
            if not low <= unit <= high:
                continue
            another = _number_at(sign, unit, places, padded)
            if taken and free and another[len(sign):][:1] in taken and not padded:
                another = sign + free[_below(state, len(free))] + another[len(sign) + 1:]
            if (another == written or another in found or _born_90_ago(another) or _a_small_postal_area(another)
                    or (few and _filter_holds(few, another))):
                continue
            found += [another]
            if anew or len(found) >= _NEAR_KEPT or (len(found) > 1 and abs(unit - value) >= _NEAR_KEPT):
                break
        if found:
            return found[_below(state, len(found))]
        if most:
            return _number_at(sign, low + _below(state, high - low + 1), places, padded)
        if not anew:
            # ...none near it: any of its width.
            anew = True
            continue
        # ...every number of its width is of few people: one figure wider.
        low, high = 10 ** (len(whole) + grown + places), 10 ** (len(whole) + grown + 1 + places) - 1
        grown, padded = grown + 1, 0
    return sign + "9" * (len(whole) + WIDEN_MOST + 1)


def _first_year_kept() -> int:
    """The first year of birth that shows no age of 90 or more."""
    from synthtwin import taxonomy

    return taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR) + 1


def _born_90_ago(written: str) -> bool:
    return 0 < _a_year(written) < _first_year_kept()


def _an_age_here(tokens: "list[tuple[str, str]]", at: int) -> bool:
    """Whether the number at a place stands where a text says an age (`88 years old`, `aged 71`)."""
    whole = tokens[at][1]
    return len(whole) < 4 and parsing.is_digit_text(whole) and int(whole) <= _CENSUS_AGES and _where_ages_stand(tokens, at)


def _where_ages_stand(tokens: "list[tuple[str, str]]", at: int) -> bool:
    """Whether a number at this place would be read as an age, with one of 90 or more there: THE LAST CHECK'S OWN ANSWER (plan
    P4-D771; `_beside_a_person`). What follows a decimal comma is a part of it (`94,5 years old`)."""
    return _beside_a_person(tokens, at)


def _beside_a_person(tokens: "list[tuple[str, str]]", at: int) -> bool:
    """Whether the last check reads the number at a place as the age of one person: its reader's own answer
    (`taxonomy.an_age_beside_a_person`), the number as it stands, the words beside it whole and as many as that reader looks
    at, and none added. So `97 F` alone, `METOPROLOL TARTRATE 100 M` and `98.6 F` stay as they are, and `101 F, s/p fall`
    does not. A number below 90 is asked as 95 at its place."""
    from synthtwin import taxonomy

    first, whole_before = _pieces_beside(tokens, at, -1)
    last, whole_after = _pieces_beside(tokens, at, 1)
    written = tokens[at][1]
    sign, whole, part = _number_parts(written)
    if parsing.is_digit_text(whole) and len(whole) < 4 and int(whole) < taxonomy.TOP_CODE:
        written = sign + f"{taxonomy.TOP_CODE + 5}" + ("." + part if part else "")
    # ...a word cut where its pieces are too many is one more letter long, so it is no word that reader knows.
    before = ("" if whole_before else "x") + _joined([each for _kind, each in tokens[first:at]], "")
    return taxonomy.an_age_beside_a_person(before, written, _joined([each for _kind, each in tokens[at + 1:last + 1]], "")
                                           + ("" if whole_after else "x"))


def _pieces_beside(tokens: "list[tuple[str, str]]", at: int, step: int) -> "tuple[int, bool]":
    """How far the pieces beside a number are read, back (``step`` -1) or on (1): past as many spaces as the reader of ages looks
    at words (`taxonomy.WORDS_BESIDE_AN_AGE`), or `_PIECES_BESIDE` pieces with no space among them; and whether they end where the
    text or a word does."""
    from synthtwin import taxonomy

    place = at
    spaces = pieces = 0
    while 0 <= place + step < len(tokens) and spaces < taxonomy.WORDS_BESIDE_AN_AGE:
        if pieces >= _PIECES_BESIDE:
            return place, False
        place = place + step
        spaced = tokens[place][0] == "s"
        spaces, pieces = (spaces + 1, 0) if spaced else (spaces, pieces + 1)
    return place, True


def _says_90(tokens: "list[tuple[str, str]]", at: int) -> bool:
    """Whether the number at a place says that somebody is 90 or older: an age (`94 years old`, `aged 94`), or a year after
    a word of birth (`born in 1931`, `D.O.B. 3/4/1931`, `DOB 3/4/31`; `_old_birth`). A sign before it and what follows its point do
    not hide it: `aged 94.0`, `+94`."""
    from synthtwin import taxonomy

    whole = _number_parts(tokens[at][1])[1]
    if len(whole) not in (2, 3, 4) or not parsing.is_digit_text(whole):
        return False
    if _old_birth(tokens, at) > 0:
        return True
    return len(whole) < 4 and taxonomy.TOP_CODE <= int(whole) <= _CENSUS_AGES and _where_ages_stand(tokens, at)


def _old_birth(tokens: "list[tuple[str, str]]", at: int) -> int:
    """The year of birth the number at a place is, where it says an age above 89; 0 where it is none: the last check's own reader
    (`taxonomy.an_old_year_of_birth`)."""
    from synthtwin import taxonomy

    _sign, whole, part = _number_parts(tokens[at][1])
    if len(whole) not in (2, 4) or not parsing.is_digit_text(whole):
        return 0
    before = _joined([written for _kind, written in tokens[max(0, at - _BIRTH_PIECES):at]], "")
    behind = _joined([written for _kind, written in tokens[at + 1:at + 4]], "")
    return taxonomy.an_old_year_of_birth(before, whole, ("." + part if part else "") + behind)


def _born_long_ago(tokens: "list[tuple[str, str]]", at: int) -> bool:
    """Whether the number at a place is a year before 1900 after a word of birth (`born in 1894`): drawn between the ages and
    the years of a column it is nobody's, and it says an age above 89 all the same."""
    return 0 < _old_birth(tokens, at) < 1900


def _born_later(written: str, state: "list[int]") -> str:
    """Another year of birth for one that shows an age of 90 or more and is written in two figures (`31`) or before 1900, in its form: one that shows none."""
    first = _first_year_kept()
    if len(written) == 2:
        return _another_number(written, {}, state, _NEAR, {}, first % 100, 99)
    return _another_number(f"{first}", {}, state, _NEAR, {}, first, first + 60)


def _younger(written: str, few: "dict[str, object]", state: "list[int]", openings: "dict[str, str]") -> str:
    """Another age or year of birth for one that says 90 and is written with a sign or a point (`94.0`, `+94`), these as they
    are: an age of 1 to 89, a year no person of 90 was born in, and none of few people where a few draws find one."""
    from synthtwin import taxonomy

    sign, whole, after = _number_parts(written)
    another = ""
    for _try in range(TRIES):
        drawn = _another_number(whole, {}, state, _NEAR, openings, 0 if _a_year(whole) else 1,
                                0 if _a_year(whole) else taxonomy.TOP_CODE_LAST_AGE)
        another = sign + drawn + ("." + after if after else "")
        if not few or not _filter_holds(few, another):
            break
    return another


def _day_of_a_month(tokens: "list[tuple[str, str]]", first: int, last: int) -> int:
    """The place of the day of the month in a stretch that is a day: the part `dated` read, or the number of two figures
    at most beside the month's name; -1 where nothing says which it is (`3/14`)."""
    named = False
    day = -1
    for at in range(first, last + 1):
        if tokens[at][0] == "dd":
            return at
        named = named or tokens[at][0] == "w"
        if day < 0 and tokens[at][0] == "n" and _a_day(tokens[at][1]):
            day = at
    return day if named else -1


def _day_stood_in(tokens: "list[tuple[str, str]]", first: int, last: int, state: "list[int]") -> "dict[int, str]":
    """A day few people have with another day of the month, by the places it changes: the part `dated` read, or the number
    beside the month's name. Where three numbers of two figures at most are the day (`3/4/34`), both a day and a month
    stay what they may be, and the year is none a person of 90 was born in. A day without a year (`3/14`) is left as it
    is: nothing says which of its numbers is the month's."""
    numbers = [at for at in range(first, last + 1) if tokens[at][0] in ("n", "dd")]
    day = _day_of_a_month(tokens, first, last)
    changed: "dict[int, str]" = {}
    if day >= 0:
        changed[day] = _another_number(tokens[day][1], {}, state, _DAY, {}, 1, _EVERY_MONTH)
    elif len(numbers) == 3 and all(len(tokens[at][1]) < 3 for at in numbers):
        for at in numbers[:2]:
            least, most = (1, 12) if int(tokens[at][1]) <= 12 else (13, _EVERY_MONTH)
            changed[at] = _another_number(tokens[at][1], {}, state, _DAY, {}, least, most)
        if _born_90_ago(f"19{tokens[last][1]}"):
            changed[last] = _another_number(tokens[last][1], {}, state, _NEAR, {}, _first_year_kept() % 100, 99)
    return changed


def _numbers_stood_in(tokens_of: "list[list[tuple[str, str]]]", few: "dict[str, object]", openings: "dict[str, str]",
                      labels: bool) -> "list[list[tuple[str, str]]]":
    """The texts a column is learned from with another number in the place of each that ``few`` holds (`_another_number`):
    the same one wherever the number stands in the same use. Of a telephone number, an address or a record's number few
    people have, every number is another, however many have one of them; of a day, the day of the month (`3-Nov` beside
    another year is still that day), its month saying nothing alone. In a column of ``labels``, the numbers that point to
    one person in the texts in words. The draws are of the table's own numbers (the filter's bits), which nobody outside
    holds. A fixed function of its arguments."""
    from synthtwin import taxonomy

    state = [_digest(f"{few['map']}"[:4096])]
    told: "dict[str, int]" = {}
    given: "dict[str, str]" = {}
    days: "dict[str, dict[int, str]]" = {}
    out: "list[list[tuple[str, str]]]" = []
    for tokens in tokens_of:
        if not any(_figured(token) for token in tokens) or (labels and not _a_text_in_words(tokens)):
            out += [tokens]
            continue
        whole, places = _numbers_said(tokens, told, labels)
        rare = {at: _filter_holds(few, tokens[at][1]) for at in _asked(tokens, places, labels)}
        changed = [token for token in tokens]
        for said, first, last in whole:
            its = [at for at in places if first <= at <= last]
            if not _filter_holds(few, said) and not any(at in rare and rare[at] for at in its):
                continue
            for at in its:
                if places[at] in (_ANEW, _ADDRESS, _PART):
                    rare[at] = True
            if any(places[at] == _DAY for at in its):
                if said not in days:
                    changes = _day_stood_in(tokens, first, last, state)
                    days[said] = {at - first: changes[at] for at in changes}
                for step in days[said]:
                    changed[first + step] = (tokens[first + step][0], days[said][step])
        for at in rare:
            kind, written = tokens[at]
            aged = places[at] <= _TENTH and (rare[at] or _says_90(tokens, at)) and _an_age_here(tokens, at)
            if not rare[at] and not _says_90(tokens, at):
                continue
            use = f"{places[at]} {aged} {written} {_old_birth(tokens, at) > 0}"
            if use not in given:
                how, most = (_NEAR, taxonomy.TOP_CODE_LAST_AGE) if aged else (places[at], 0)
                asked = {} if how > _TENTH and len(written) <= _PART_FIGURES else few
                born = _old_birth(tokens, at) if parsing.is_digit_text(written) else 0
                if born and not _a_year(written):
                    given[use] = _born_later(written, state)
                elif not parsing.is_digit_text(written) and _says_90(tokens, at):
                    given[use] = _younger(written, few, state, openings)
                else:
                    given[use] = _another_number(written, asked, state, how, openings, 1 if aged else 0, most)
            changed[at] = (kind, given[use])
        out += [changed]
    return out


def _of_few(writer: _Writer, few: "dict[str, object]", said: str) -> bool:
    """Whether ``few`` holds a number or a stretch of numbers, asked once each (`RARE_PARTS_MEMO` kept)."""
    if said not in writer.asked:
        if len(writer.asked) >= RARE_PARTS_MEMO:
            writer.asked = {}
        writer.asked[said] = _filter_holds(few, said)
    return writer.asked[said]


def _off_the_few(writer: _Writer, written: str) -> str:
    """A number drawn for a made-up text, another in its place where few people have it (`_another_number`) or it opens as a
    small area's postal code: one read off a grid between two others, or one whose first figure was changed."""
    few = writer.entry[NUMBERS_OF_FEW] if NUMBERS_OF_FEW in writer.entry else None
    if not isinstance(few, dict) or not few or writer.mode == MODE_TAIL:
        return written
    if not _of_few(writer, few, written) and not _a_small_postal_area(written):
        return written
    return _another_number(written, few, writer.state, _NEAR, writer.openings)


def _tells_of_few(writer: _Writer, text: str) -> bool:
    """Whether a made-up text holds a number that few people have, or a stretch of numbers few people have that points to
    one of them read whole, or says an age of 90 or more; False where the column's numbers are all shared."""
    if not isinstance(text, str):
        raise TypeError("synthtwin writes a table's cells as text only.")
    few = writer.entry[NUMBERS_OF_FEW] if NUMBERS_OF_FEW in writer.entry else None
    if not isinstance(few, dict) or not few:
        return False
    from synthtwin import taxonomy

    plain = taxonomy.ages_in_figures(text)
    if text.isascii() and plain == text and not _holds_a_figure(text):
        return False
    # ...an old age, or a year of birth that shows one: the last check's own reading of the whole text (plan P4-D771).
    if taxonomy.old_ages_said(plain) or taxonomy.old_years_of_birth(plain):
        return True
    tokens = _tokens_read(text)
    labels = writer.mode in (MODE_TAIL, MODE_DETAIL)
    if labels and not _a_text_in_words(tokens):
        return False
    whole, places = _numbers_said(tokens, writer.told, labels)
    for each in [said for said, _first, _last in whole] + [tokens[at][1] for at in _asked(tokens, places, labels)]:
        if _of_few(writer, few, each):
            return True
    return False


def _numbers_not_counted(entry: "dict[str, object]") -> bool:
    """Whether the entry of a record written before `NUMBERS_OF_FEW` may hold a number of few people: nobody counted them,
    so its column keeps the description's own cells. In a label's tail only a text in words whose numbers point to one
    person is such a text, asked of each number its templates hold."""
    if NUMBERS_OF_FEW in entry or entry["style"] != "words" or "list" in entry:
        return False
    chain = entry["free"] if "free" in entry else None
    if isinstance(chain, dict) and chain["numbers"]:
        return True
    templates = typing.cast("dict[str, dict[str, object]]", entry["templates"])
    told: "dict[str, int]" = {}
    for key in templates:
        slots = typing.cast("list[dict[str, object]]", templates[key]["slots"])
        numbered = [at for at in range(len(slots)) if slots[at]["k"] == "n"]
        if numbered and entry["mode"] != MODE_TAIL:
            return True
        spelled = [_number_spellings(slots[at]) if slots[at]["k"] == "n" else [("x", 1)] for at in range(len(slots))]
        for step in range(max([len(each) for each in spelled] + [0]) if numbered else 0):
            text = ""
            at = 0
            for part in _parts_of(key):
                if part[:1] == _LIT:
                    text = text + part[1:]
                else:
                    text = text + spelled[at][step % len(spelled[at])][0]
                    at = at + 1
            if _points_in_words(dated(word_tokens(text)), told):
                return True
    return False


# -- the long numbers of few people, moved off (version 0.1.1, plan P4-D654) -------------------------------------------
#
# WHY. The twin is worked out from the description and the private record, and both hold numbers of the real table as
# they stand. A percentile is read between two rows of a column, and in a table of several rows a person both can be one
# person's: the percentile, and the record's points, are then that person's own number. A measurement of a thousand
# different spellings or fewer is dealt back spelling by spelling (`MODE_CENSUS`), whoever holds them. Of an age or a
# blood count that says nothing; a predicted risk written with 17 figures is one person's as a finger print is. Version
# 0.1.0 wrote such numbers as they stand: 2 to 4 real scores on 1,850 to 4,074 of 38,290 rows of a public table of
# intensive care treatments, and all of 896 measurements such as `523.4871` of an invented one.
#
# WHAT IS DONE. Once the record is complete, the describing step reads each column of long numbers again and names in
# the record those of its numbers that the description or the record holds, whatever the place, and one to ten people
# hold (`long_numbers_of_few`). The finished twin writes each of them a little way toward the next number, all its
# cells together (`long_numbers_moved`): worked out from the two alone, it can hold no other person's long number but
# by chance. A number the floor's people share stays, and so does a whole number (a code, a date in figures) and a
# short number as a computer stored it (12.4 read back as 12.39999962) or a column of six places writes it (12.400000).

LONG_ZONE = "long"
LONG_VERSION = 1
# A number of fewer figures is not one person's own: 36.6, 1013.25, 0.00123.
LONG_FIGURES = 7
# A number of so few figures is short however it was stored: four bytes keep 24 of its bits, so 12.4 is read back as
# 12.39999962, and sums in eight bytes leave a trace past the fifteenth figure (12.399999999999999).
_STORED_SHORT = 5
_FOUR_BYTES = 536_870_913.0
_EIGHT_BYTES_TRACE = 1e-14
# A number moves from one to nine twentieths of the way to the next, and of a twentieth of itself where the next is
# farther, so a column's outermost number stays near its place and no two change their order. THE NEXT IS ONE OF THE
# COLUMN'S OWN: a spread or a share the description holds as well lies past its lowest number or its highest, and no way
# is measured to it.
_LONG_PARTS = 20
_LONG_NEAREST, _LONG_FARTHEST = 1, 9
# How many places are drawn for it on either side, and how many it must find among numbers that follow each other or in
# a column with fewer places between its ends than so many a row: there most of those near it are another cell's.
_LONG_OFFERED = 4
_LONG_OFFERED_CROWDED = 64
_LONG_ROOM = 64
# ...and, where cells hold every one of those, how many of the nearest on either side are looked at, and past each end.
_LONG_BESIDE, _LONG_PAST = 128, 64
# How often a place is drawn again for a number that is the shortest spelling of itself: from 4 to 8 a computer writes
# one number in ten with 17 figures, the others with fewer.
_LONG_REDRAWN = 64
# How many different cells say whether a column is measured to its last figure.
_LONG_LOOKED_AT = 10_000


def _figures_of(read: str) -> "tuple[int, int] | None":
    """A number's figures as one signed whole number, the noughts that end them left out, and the power of ten the last
    of them stands at; None for a text that is no number."""
    exact = parsing.exact_of_spelling(read)
    if exact is None:
        return None
    figures = 0
    for figure in exact[1]:
        figures = figures * 10 + int(figure)
    return (-figures if exact[0] < 0 else figures), exact[2]


def long_number(read: str) -> bool:
    """Whether a text writes a number of `LONG_FIGURES` figures or more, noughts at either end not counted: not a whole
    number however written, nor a number of `_STORED_SHORT` figures or fewer as a computer stored it, in four bytes or
    in eight. Raises TypeError for what is not text. No I/O."""
    exact = parsing.exact_of_spelling(read)
    value = parsing.parse_number(read)
    if exact is None or value is None or exact[2] >= 0 or len(exact[1]) < LONG_FIGURES:
        return False
    for kept in range(_STORED_SHORT):
        short = float(f"{value:.{kept}e}")
        # ...the short number cut to the 24 bits four bytes keep, read at the places the text writes.
        spread = short * _FOUR_BYTES
        stored = f"{spread - (spread - short):.{-exact[2]}f}"
        if abs(value - short) <= abs(short) * _EIGHT_BYTES_TRACE or parsing.exact_of_spelling(stored) == exact:
            return False
    return True


def _long_read(written: str, comma: bool) -> str:
    return parsing.written_with_a_decimal_comma(written) if comma else written


def _may_be_long(cell: str) -> bool:
    """Whether a text holds figures enough for a long number and a mark a fraction is written with -- a point, a comma
    or an exponent below nought: most texts do not, none of a record's filters does, and none of those is parsed.
    HOWEVER LONG IT IS: behind the thousand spaces of a field of a fixed width, or after a page all rows share, a
    number is one patient's all the same."""
    if len(cell) <= LONG_FIGURES or not any(mark in cell for mark in (".", ",", "e-", "E-")):
        return False
    figures = 0
    for each in cell:
        if "0" <= each <= "9":
            figures = figures + 1
            if figures >= LONG_FIGURES:
                return True
    return False


def _long_parts(cell: str, comma: bool) -> "tuple[str, str, str]":
    """A cell as the text before its number, the number as written and the text after it: the whole cell where it is a
    number, or holds none; where a unit or a mark stands beside the number, as the affixed reading splits it
    (`taxonomy.affixed_split`), and none where that gives up on it (thousands of figures in a row)."""
    if parsing.parse_number(_long_read(cell, comma)) is not None:
        return "", cell, ""
    from synthtwin import errors, taxonomy

    try:
        parts = taxonomy.affixed_split(cell, comma)
    except errors.ProfileError:
        parts = None
    if parts is None:
        return "", cell, ""
    outer = _leading_space(cell)
    size = len(parts[0]) + len(parts[1]) + len(parts[2])
    return cell[:outer] + parts[0], parts[1], parts[2] + cell[outer + size:]


def _long_value(cell: str, comma: bool) -> "float | None":
    """The number of a cell that may hold a long one (`_may_be_long`); None for any other cell."""
    if not _may_be_long(cell):
        return None
    return parsing.parse_number(_long_read(_long_parts(cell, comma)[1], comma))


def _writes_a_long_number(cell: str, comma: bool) -> bool:
    return long_number(_long_read(_long_parts(cell, comma)[1], comma))


def holds_a_long_number(cells: "list[str]", comma: bool) -> bool:
    """Whether some cell of a column writes a long number (`long_number`). One pass at most, each different spelling
    read once. Raises TypeError for a cell that is not text; no I/O."""
    seen: "set[str]" = set()
    for cell in cells:
        if cell in seen or not _may_be_long(cell):
            continue
        if _writes_a_long_number(cell, comma):
            return True
        seen |= {cell}
    return False


def _measured_to_the_last(cells: "list[str]", comma: bool) -> bool:
    """Whether a column's numbers are read to the last figure they write: at least half of its first `_LONG_LOOKED_AT`
    different cells that write figures enough for a long number hold one (`long_number`). Its numbers that end in
    noughts are then long ones as well: `523.4870` beside `523.4871`, and not `12.400000` in a column of short numbers
    written to six places."""
    seen: "set[str]" = set()
    found = 0
    for cell in cells:
        if len(seen) >= _LONG_LOOKED_AT:
            break
        if cell not in seen and _may_be_long(cell) and _writes_long(cell, comma):
            seen |= {cell}
            found = found + (1 if _writes_a_long_number(cell, comma) else 0)
    return bool(seen) and 2 * found >= len(seen)


def _writes_long(cell: str, comma: bool) -> bool:
    """Whether a cell's number is written with `LONG_FIGURES` figures or more and a fraction, those that end it noughts
    or not."""
    number = _long_parts(cell, comma)[1]
    found = _figures_of(_long_read(number, comma))
    width, opening, ending = _figures_written(number)
    return found is not None and width - opening >= LONG_FIGURES and found[1] - ending < 0


def numbers_stored(held: object) -> "set[float]":
    """Every number some part of a description or of a private record holds, whatever its place: as a number with a
    fraction's type, or spelled in a text, its decimal mark a point or a comma, a unit beside it or not. The twin is
    worked out from the two, so a long number of the real table stands in it from here or by chance. Linear in what is
    held; raises nothing; no I/O."""
    found: "set[float]" = set()
    _numbers_stored(held, found)
    return found


def _numbers_stored(held: object, found: "set[float]") -> None:
    if isinstance(held, float):
        found |= {held}
    elif isinstance(held, (list, tuple)):
        for each in held:
            _numbers_stored(each, found)
    elif isinstance(held, dict):
        for key in held:
            _numbers_stored(key, found)
            _numbers_stored(held[key], found)
    elif isinstance(held, str):
        for comma in (False, True) if "," in held else (False,):
            number = _long_value(held, comma)
            if number is not None:
                found |= {number}


def long_numbers_of_few(cells: "list[str]", stored: "set[float]", owners: "list[list[object]] | None", floor: int,
                        comma: bool) -> "list[float]":
    """The long numbers of a column that ``stored`` holds and that one to ``floor`` - 1 people hold under some person
    column of ``owners`` -- rows, where it is empty --, lowest first; whoever holds them where ``owners`` is None (a
    twin's own column). A number is long where a cell writes it so (`long_number`), or, in a column measured to the
    last figure it writes, with noughts at its end (`_measured_to_the_last`). Two passes, at most ``floor`` people held
    a number and a person column, no more numbers than ``stored`` holds. Raises TypeError for a cell that is not text;
    no I/O."""
    to_the_last = _measured_to_the_last(cells, comma)
    looked_at: "set[str]" = set()
    long_ones: "set[float]" = set()
    holders: "dict[float, list[set[object]]]" = {}
    for row in range(len(cells)):
        number = _long_value(cells[row], comma)
        if number is None or number not in stored:
            continue
        if cells[row] not in looked_at:
            looked_at |= {cells[row]}
            if _writes_long(cells[row], comma) if to_the_last else _writes_a_long_number(cells[row], comma):
                long_ones |= {number}
        if number not in holders:
            holders[number] = [] if owners is None else [set() for _each in range(max(len(owners), 1))]
        for at, people in enumerate(holders[number]):
            if len(people) < floor:
                people |= {owners[at][row] if owners else row}
    return [number for number in sorted(holders) if number in long_ones
            and (owners is None or any(len(people) < floor for people in holders[number]))]


def long_zone_of(entries: "dict[str, dict[str, object]]") -> "dict[str, object]":
    """The record's zone of long numbers: its version and, a column, the stored numbers one to ten people hold (`own`),
    whether it writes a decimal comma (`comma`) and, where it holds a number of few people typed among counts or results
    (plan P4-D747), those of them the description holds (`typed`)."""
    return {"version": LONG_VERSION, "columns": entries}


def typed_columns(zones: object) -> "dict[str, set[float]]":
    """The columns a private record's zones say hold a number typed among counts or results, and the numbers of few
    people among those the description holds of each (`long_zone_of`); none where they name nothing that can be read."""
    found: "dict[str, set[float]]" = {}
    named = long_columns(zones)
    zone = zones[LONG_ZONE] if named and isinstance(zones, dict) and LONG_ZONE in zones else None
    columns = zone["columns"] if isinstance(zone, dict) and "columns" in zone else None
    for name in columns if isinstance(columns, dict) else {}:
        entry = columns[name] if isinstance(columns, dict) else None
        numbers = entry["typed"] if isinstance(entry, dict) and "typed" in entry else None
        if isinstance(numbers, list):
            found[f"{name}"] = {float(each) for each in numbers}
    return found


def long_columns(zones: object) -> "dict[str, tuple[set[float], bool]] | None":
    """What a private record's zones name of the long numbers of few people, by column (`long_zone_of`); None where
    they name nothing that can be read: a record of version 0.1.0, or none."""
    zone = zones[LONG_ZONE] if isinstance(zones, dict) and LONG_ZONE in zones else None
    if not isinstance(zone, dict) or "version" not in zone or zone["version"] != LONG_VERSION:
        return None
    columns = zone["columns"] if "columns" in zone else None
    if not isinstance(columns, dict):
        return None
    found: "dict[str, tuple[set[float], bool]]" = {}
    for name in columns:
        entry = columns[name]
        own = entry["own"] if isinstance(entry, dict) and "own" in entry and "comma" in entry else None
        if not isinstance(own, list):
            return None
        found[f"{name}"] = ({float(each) for each in own}, entry["comma"] is True)
    return found


def band_values(zones: object, name: str) -> "set[float]":
    """The values the bands zone of a record writes in a column in place of those it joined; none for any other."""
    zone = zones[BANDS_ZONE] if isinstance(zones, dict) and BANDS_ZONE in zones else None
    columns = zone["columns"] if isinstance(zone, dict) and "columns" in zone else None
    entry = columns[name] if isinstance(columns, dict) and name in columns else None
    pairs = entry["joined"] if isinstance(entry, dict) and "joined" in entry else []
    values = [parsing.parse_number(f"{pair[1]}") for pair in pairs if isinstance(pair, list) and len(pair) == 2]
    return {value for value in values if value is not None}


def _figures_written(cell: str) -> "tuple[int, int, int]":
    """How many figures a number writes before any exponent, how many noughts open them and how many end them."""
    width = 0
    opening = 0
    ending = 0
    for each in cell:
        if each in ("e", "E"):
            break
        if "0" <= each <= "9":
            opening = opening + 1 if each == "0" and opening == width else opening
            ending = ending + 1 if each == "0" else 0
            width = width + 1
    return width, opening, ending


def _with_figures(cell: str, figures: str) -> str:
    """A number with its figures before any exponent written again, place for place; its sign, marks and exponent
    stand."""
    out = ""
    at = 0
    for each in cell:
        if at < len(figures) and "0" <= each <= "9":
            out = out + figures[at]
            at = at + 1
        else:
            out = out + each
    return out


def _figures_at(figures: int, power: int, place: int) -> int:
    """A whole number of steps of ten to the ``power`` as steps of ten to the ``place``, any figure past it cut."""
    if power >= place:
        return figures * int("1" + "0" * (power - place))
    cut = abs(figures) // int("1" + "0" * (place - power))
    return -cut if figures < 0 else cut


def _down_to(number: float, place: int) -> int:
    """A number's figures down to a place, as one signed whole number, any past it cut."""
    found = _figures_of(f"{number!r}")
    return 0 if found is None else _figures_at(found[0], found[1], place)


def _as_computed(target: int, place: int) -> "tuple[int, bool]":
    """The figures a computer writes, down to a place, for the number it keeps nearest to the figures ``target`` there,
    and whether they are that number's shortest spelling: past the fifteenth figure most runs of figures are neither,
    and one that ends in a nought never is its shortest."""
    near = float(f"{target}e{place}")
    found = _figures_of(f"{near:.{len(f'{abs(target)}') - 1}e}")
    figures = target if found is None else _figures_at(found[0], found[1], place)
    return figures, _figures_of(f"{near!r}") == (figures, place)


# One way a column writes a long number: the whole cell, the text before the number, the number, the text after it, the
# place of its last figure, its count of figures and whether a nought opens them.
_LongForm = tuple[str, str, str, str, int, int, bool]


def _long_forms(cells: "list[str]", comma: bool) -> "tuple[int, int, list[_LongForm]]":
    """The cells that write one long number: its figures at the coarsest place any of them writes, that place, and each
    cell's form."""
    forms: "list[_LongForm]" = []
    figures = 0
    coarsest = 0
    for cell in cells:
        ahead, number, after = _long_parts(cell, comma)
        found = _figures_of(_long_read(number, comma))
        if found is None:
            continue
        width, opening, ending = _figures_written(number)
        if not forms or found[1] - ending > coarsest:
            figures, coarsest = _figures_at(found[0], ending, 0), found[1] - ending
        forms += [(cell, ahead, number, after, found[1] - ending, width, opening > 0)]
    return figures, coarsest, forms


def _long_offer(target: int, coarsest: int, forms: "list[_LongForm]", comma: bool) -> "tuple[float, dict[str, str]] | None":
    """The number of the figures ``target`` at the place ``coarsest``, and what each cell of the old one becomes, its
    count of figures kept, so its form stands; None where one of them cannot be written so."""
    value: "float | None" = None
    written: "dict[str, str]" = {}
    for cell, ahead, number, after, power, width, opened in forms:
        own = f"{abs(_figures_at(target, coarsest, power)):0{width}d}"
        if len(own) != width or (own[0] == "0" and not opened):
            return None
        moved = _with_figures(number, own)
        value = parsing.parse_number(_long_read(moved, comma))
        written[cell] = ahead + moved + after
    return None if value is None else (value, written)


def _long_step(figures: int, spread: int) -> int:
    """The least a long number moves by, in steps of its last figure: one of its seventh figure; one of its last where
    every number of the column has its first figures, their whole ``spread`` less than twenty of its seventh."""
    step = _figures_at(1, max(len(f"{abs(figures)}") - LONG_FIGURES, 0), 0)
    return step if spread >= _LONG_PARTS * step else 1


def _long_beside(figures: int, step: int, low: int, high: int) -> "list[int]":
    """The places nearest to a long number between the ends of its column, from the least it moves by on, and the first
    ones past either end: looked at where cells hold every place `_long_targets` offered."""
    near = [figures + side * (step + at) for at in range(_LONG_BESIDE) for side in (1, -1)]
    past = [end + side * step * (at + 1) for at in range(_LONG_PAST) for end, side in ((high, 1), (low, -1))]
    return [target for target in near if low <= target <= high] + past


def _long_targets(figures: int, coarsest: int, ordered: "list[float]", at_place: int, ends: "tuple[float, float]",
                  empty: "list[tuple[float, float]]", wider: int, state: "list[int]") -> "list[int]":
    """Where a long number may move to, as figures at the place ``coarsest``: `_LONG_OFFERED` numbers on either side of
    it, the side tried first drawn, a stretch the column holds nothing in tried last.

    ``ordered`` holds the marks, lowest first, the number itself at ``at_place``; those past the ``ends`` of the
    column, its lowest number and its highest, are none of its own. It moves by at least one of its seventh figure, or
    of its last (`_long_step`): a next mark nearer than twenty of those is passed over. Past the outermost number the
    way is as long as on its other side. ``wider`` is how many times over the way to the next mark is taken: once, and
    more only where the places offered were marks or another cell's. Each place is a number as a computer writes it
    (`_as_computed`), in its shortest spelling where the one that moves is."""
    spread = _down_to(ends[1], coarsest) - _down_to(ends[0], coarsest)
    least = _LONG_PARTS * _long_step(figures, spread)
    apart = {1: 0, -1: 0}
    for side in apart:
        at = at_place + side
        while apart[side] == 0 and 0 <= at < len(ordered) and ends[0] <= ordered[at] <= ends[1]:
            way = abs(_down_to(ordered[at], coarsest) - figures)
            apart[side] = way if way >= least else 0
            at = at + side
    ways: "list[tuple[bool, int, int]]" = []
    for side in ((1, -1) if _uniform(state) < 0.5 else (-1, 1)):
        reach = min(max(abs(figures) // _LONG_PARTS, least), apart[side] or apart[-side] or max(spread, least))
        at = at_place + side
        nearby = ordered[at] if 0 <= at < len(ordered) else ordered[at_place]
        ways += [((min(ordered[at_place], nearby), max(ordered[at_place], nearby)) in empty, side, reach * wider)]
    drawn: "list[tuple[bool, bool, int]]" = []
    as_short = _as_computed(figures, coarsest) == (figures, True)
    for into_empty, side, reach in ways:
        nearest = reach * _LONG_NEAREST // _LONG_PARTS
        for _try in range(_LONG_OFFERED):
            target, shortest = figures, False
            for _again in range(_LONG_REDRAWN if as_short else 1):
                step = nearest + int(_uniform(state) * (reach * _LONG_FARTHEST // _LONG_PARTS - nearest + 1))
                target, shortest = _as_computed(figures + side * step, coarsest)
                if shortest:
                    break
            drawn += [(into_empty, as_short and not shortest, target)]
    # ...a stretch the column holds nothing in last, and before that a spelling longer than the shortest.
    return [each[2] for last in ((False, False), (False, True), (True, False), (True, True))
            for each in drawn if each[:2] == last]


def long_numbers_moved(cells: "list[str]", marks: "set[float]", own: "set[float]", empty: "list[tuple[float, float]]",
                       given: "dict[float, tuple[int, int]]", seed: int, comma: bool = False,
                       codes: "frozenset[float]" = frozenset()) -> "list[str] | None":
    """A finished twin column with each cell holding one of ``own`` -- long numbers of the real table that few people
    hold -- written as a number part of the way to the next of its ``marks`` (`_long_targets`), every cell of that
    number the same, in its own form and with what stands beside it; None where no cell holds one.

    NONE OF THEM STAYS. The number taken is no mark and none of ``own``; where nearly every place offered is one, as
    among numbers that follow each other, places are drawn farther off, twice as far each time, and there are far
    fewer marks than numbers of seven figures. It is the first offered that no cell holds and no other number took,
    so the column keeps its count of different values. Where the column has few places for its rows, as many more are
    looked at, those between its ends alone, and where cells hold them all, the nearest ones and the first past either
    end (`_long_beside`); a number that finds none of them free shares the first offered.

    ``given`` holds the figures and the place earlier columns of the table wrote each number with, and takes this
    column's: a number copied into two columns stays one. ``empty`` names the stretches the column is described to
    hold nothing in. ``codes`` are the numbers that stand for an empty cell (`-9999.000000`): they measure nobody, so
    each stays as it is written, no number is written as one, and the column does not reach to them. Determinism: a
    function of the arguments (a stream of the seed and the number itself). One reading of the cells and two looks at
    them or three, a few steps a number; no more is held than the marks and what they move to. Raises TypeError for a cell
    that is not text; no I/O."""
    holding: "dict[float, list[str]]" = {}
    ends: "tuple[float, float] | None" = None
    for cell in cells:
        number = _long_value(cell, comma)
        if number is None or number in codes:
            continue
        if ends is None:
            ends = (number, number)
        elif number < ends[0] or number > ends[1]:
            ends = (min(number, ends[0]), max(number, ends[1]))
        if number not in own:
            continue
        if number not in holding:
            holding[number] = []
        if cell not in holding[number]:
            holding[number] += [cell]
    if ends is None:
        return None
    kept = marks | own | codes
    ordered = sorted(kept)
    offers: "dict[float, list[tuple[float, dict[str, str], int, int]]]" = {}
    beside: "dict[float, list[int]]" = {}
    for at_place, number in enumerate(ordered):
        figures, coarsest, forms = _long_forms(holding[number] if number in holding else [], comma)
        if not forms:
            continue
        state = _stream(seed, f"{number!r}", "a long number")
        offers[number] = []
        wider = 1
        low, high = _down_to(ends[0], coarsest), _down_to(ends[1], coarsest)
        wanted = _LONG_OFFERED_CROWDED if high - low < _LONG_ROOM * len(cells) else _LONG_OFFERED
        beside[number] = [figures, _long_step(figures, high - low), low, high, coarsest]
        inside = False
        while len(offers[number]) < wanted and wider <= len(kept) * _LONG_PARTS:
            targets = _long_targets(figures, coarsest, ordered, at_place, ends, empty, wider, state)
            if number in given:
                targets = [_figures_at(given[number][0], given[number][1], coarsest)] + targets
            for target in targets:
                offer = _long_offer(target, coarsest, forms, comma)
                if offer is not None and offer[0] not in kept and (not inside or ends[0] <= offer[0] <= ends[1]):
                    offers[number] += [(offer[0], offer[1], target, coarsest)]
            # ...where the marks stand so close, the other numbers beside it look for a place in the same stretch.
            if wider == 1 and len(offers[number]) < _LONG_OFFERED:
                wanted = _LONG_OFFERED_CROWDED
            elif wider == 1:
                inside = True
            wider = wider * 2
    gone: "set[float]" = set()
    renamed: "dict[str, str]" = {}
    waiting = list(offers)
    for last in (False, True):
        offered = {offer[1][cell] for number in waiting for offer in offers[number] for cell in offer[1]}
        taken = {cell for cell in cells if cell in offered}
        stuck: "list[float]" = []
        for number in waiting:
            free = [offer for offer in offers[number] if offer[0] not in gone
                    and not any(offer[1][cell] in taken for cell in offer[1])]
            if not free and not last:
                stuck += [number]
                continue
            for value, written, target, coarsest in (free or offers[number])[:1]:
                gone |= {value}
                given[number] = (target, coarsest)
                for cell in written:
                    renamed[cell] = written[cell]
        if not stuck:
            break
        waiting = stuck
        for number in stuck:
            figures, step, low, high, coarsest = beside[number]
            forms = _long_forms(holding[number], comma)[2]
            for target in _long_beside(figures, step, low, high):
                offer = _long_offer(target, coarsest, forms, comma)
                if offer is not None and offer[0] not in kept:
                    offers[number] += [(offer[0], offer[1], target, coarsest)]
    return [renamed[cell] if cell in renamed else cell for cell in cells] if renamed else None
