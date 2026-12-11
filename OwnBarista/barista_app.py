import difflib
import math
import random
import re
import shutil
import tkinter as tk
import unicodedata
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk
 
from drinks_data import CATEGORIES, CURRENCY, DRINKS
 
IMAGE_DIR = Path(__file__).resolve().parent / "images"
 
# ------------------------------------------------------------------ colours
BG = "#f3e9dc"        # page background (latte foam)
PANEL = "#fffaf3"     # cards
DARK = "#3b2a20"      # header
ACCENT = "#6f4e37"    # coffee brown
HILITE = "#c8793a"    # orange accent
MUTED = "#8a7767"
 
 
# ====================================================================
#  SMALL HELPERS
# ====================================================================
def normalize(text):
    """lowercase, strip accents and punctuation: "Café Bombón!" -> "cafe bombon" """
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()
 
 
def slugify(name):
    return normalize(name).replace(" ", "_")
 
 
def price_str(d):
    return f"{CURRENCY}{d['price']:.2f}"
 
 
def is_cold(d):
    return d["temp"] != "Hot"
 
 
def singular(word):
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("ches", "shes")):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        return word[:-1]
    return word
 
 
def recipe_text(d):
    """Plain-text recipe card, used by the chatbot."""
    lines = [f"{d['name']}  ({d['category']} | {d['temp']} | caffeine: "
             f"{d['caffeine'].lower()} | {price_str(d)})", "", "Ingredients:"]
    lines += [f"  - {i}" for i in d["ingredients"]]
    lines += ["", "Steps:"]
    lines += [f"  {n}. {s}" for n, s in enumerate(d["steps"], 1)]
    lines += ["", f"Barista tip: {d['tip']}"]
    return "\n".join(lines)
 
 
# ====================================================================
#  PICTURES  (real photo if available, otherwise a drawing)
# ====================================================================
def load_photo(d, max_size):
    """Return a tk.PhotoImage from images/<slug>.png|gif, or None."""
    slug = slugify(d["name"])
    for ext in (".png", ".gif"):
        path = IMAGE_DIR / f"{slug}{ext}"
        if path.exists():
            try:
                img = tk.PhotoImage(file=str(path))
            except tk.TclError:
                return None
            factor = max(1, math.ceil(max(img.width(), img.height()) / max_size))
            return img.subsample(factor) if factor > 1 else img
    return None
 
 
COLOR_RULES = [
    ("matcha", "#8fb86a"), ("green", "#9cc47a"), ("avocado", "#a8c66c"), ("blue", "#35b8e8"),
    ("strawberry", "#f08aa4"), ("berry", "#b0507a"), ("hibiscus", "#c0304f"),
    ("watermelon", "#f2606e"), ("mango", "#ffb52e"), ("passion", "#ffc233"),
    ("orange", "#ffa534"), ("peach", "#ffb27a"), ("pineapple", "#ffd966"),
    ("lemon tea", "#d9962b"), ("lemon", "#f7e27a"), ("lime", "#cfe8a0"), ("mojito", "#cfe8a0"),
    ("coconut", "#f0ebd8"), ("wood apple", "#b0814a"), ("thai", "#ee8a2f"), ("chai", "#c58f58"),
    ("golden", "#e8b021"), ("pumpkin", "#d9822b"), ("gingerbread", "#a0602c"),
    ("lavender", "#b9a3d8"), ("pistachio", "#b5cc8e"), ("flat white", "#b58a62"),
    ("white", "#f6ead5"), ("chocolate", "#5a3320"), ("mocha", "#6a4030"), ("oreo", "#6b5448"),
    ("java", "#6a4a3a"), ("caramel", "#b9824a"), ("hazelnut", "#a9764a"), ("honey", "#c8923b"),
    ("spanish", "#a97a50"), ("vanilla", "#f3e2c2"), ("cold brew", "#3a2418"),
    ("espresso", "#3b2314"), ("americano", "#4a2c1a"), ("long black", "#3f2515"),
    ("latte", "#b98a5e"), ("cappuccino", "#a97b52"), ("tea", "#c4762a"), ("lassi", "#fbd27a"),
    ("juice", "#ffb347"), ("lemonade", "#f5e27a"), ("coffee", "#5a3a25"),
]
CATEGORY_COLORS = {
    "Espresso": "#3b2314", "Milk Coffee": "#b98a5e", "Iced Coffee": "#7a5236",
    "Tea": "#c4762a", "Iced Tea": "#c4762a", "Chocolate & Warm": "#6a4030",
    "Blended & Shakes": "#e0b98a", "Smoothies & Fresh": "#ffb347",
    "Coolers & Sodas": "#cfe8a0", "Specialty Lattes": "#b98a5e",
}
MILKY_WORDS = ("latte", "cappuccino", "flat white", "macchiato", "cortado", "breve", "mocha",
               "chocolate", "steamer", "milk", "au lait", "gibraltar", "piccolo", "bombon",
               "babyccino", "chai", "golden", "fog")
 
 
def liquid_color(d):
    name = normalize(d["name"])
    for key, color in COLOR_RULES:
        if key in name:
            return color
    return CATEGORY_COLORS.get(d["category"], "#b98a5e")
 
 
def draw_drink(cv, d, size=230):
    """Draw a simple cup or glass on a canvas (used when there is no photo)."""
    cv.delete("all")
    k = size / 240.0
 
    def c(*v):
        return [x * k for x in v]
 
    name = normalize(d["name"])
    liquid = liquid_color(d)
    cv.create_rectangle(*c(0, 0, 240, 240), fill="#f6ede3", outline="")
    cv.create_rectangle(*c(0, 200, 240, 240), fill="#dcc7a8", outline="")
 
    if d["temp"] == "Hot":                                    # ---- mug
        cv.create_oval(*c(45, 192, 195, 214), fill="#ffffff", outline="#d6cbbd")
        cv.create_arc(*c(136, 118, 194, 176), start=270, extent=180, style="arc",
                      outline="#cfc3b3", width=12 * k)
        cv.create_arc(*c(136, 118, 194, 176), start=270, extent=180, style="arc",
                      outline="#ffffff", width=8 * k)
        cv.create_polygon(*c(64, 104, 176, 104, 166, 192, 74, 192),
                          fill="#ffffff", outline="#d6cbbd", width=2)
        cv.create_oval(*c(64, 94, 176, 118), fill="#ffffff", outline="#d6cbbd", width=2)
        cv.create_oval(*c(70, 98, 170, 114), fill=liquid, outline="")
        if any(w in name for w in MILKY_WORDS):
            cv.create_oval(*c(80, 100, 160, 112), fill="#f4e7d3", outline="")
        for x in (100, 120, 140):                              # steam
            cv.create_line(*c(x, 90, x - 8, 78, x + 8, 64, x, 50), smooth=True,
                           fill="#cbbfb0", width=3 * k)
    else:                                                      # ---- tall glass
        cv.create_oval(*c(62, 190, 178, 208), fill="#cdb894", outline="")
        cv.create_polygon(*c(68, 58, 172, 58, 162, 196, 78, 196),
                          fill="#eef6fb", outline="#9db4c0", width=2)
        cv.create_polygon(*c(71, 92, 169, 92, 162, 193, 78, 193), fill=liquid, outline="")
        if d["temp"] == "Iced":
            for x, y in ((88, 98), (122, 108), (100, 138), (135, 150)):
                cv.create_rectangle(*c(x, y, x + 24, y + 24), fill="#e8f4fb",
                                    outline="#b7d3e0", width=2)
        if "affogato" in name:
            cv.create_oval(*c(92, 66, 148, 112), fill="#fff8e7", outline="#e6dccf", width=2)
        if d["category"] == "Blended & Shakes" and ("frappe" in name or "shake" in name):
            cv.create_oval(*c(78, 64, 162, 96), fill="#ffffff", outline="#e6dccf")
            cv.create_oval(*c(92, 46, 148, 76), fill="#ffffff", outline="#e6dccf")
            cv.create_oval(*c(108, 34, 132, 54), fill="#ffffff", outline="#e6dccf")
            cv.create_line(*c(95, 68, 110, 60, 125, 70, 140, 60, 150, 68), smooth=True,
                           fill="#5a3320", width=3 * k)
        cv.create_line(*c(128, 20, 112, 175), fill="#e4572e", width=7 * k)   # straw
        cv.create_line(*c(76, 66, 84, 184), fill="#ffffff", width=4 * k)      # highlight
        if d["category"] == "Coolers & Sodas" or any(w in name for w in ("lemon", "lime", "orange")):
            cv.create_oval(*c(158, 48, 188, 78), fill="#f9e04b", outline="#d9b800", width=2)
            cv.create_line(*c(173, 48, 173, 78), fill="#d9b800")
            cv.create_line(*c(158, 63, 188, 63), fill="#d9b800")
 
 

#  THE CHATBOT BRAIN  (rule-based: regular expressions + the drink data)

ALIASES = {
    "boba": "Bubble Milk Tea", "bubble tea": "Bubble Milk Tea", "macchiato": "Espresso Macchiato",
    "thambili": "King Coconut Water", "king coconut": "King Coconut Water",
    "divul": "Wood Apple Juice", "wood apple": "Wood Apple Juice", "dalgona": "Dalgona Coffee",
    "psl": "Pumpkin Spice Latte", "pumpkin spice": "Pumpkin Spice Latte",
    "mojito": "Virgin Mojito", "lassi": "Mango Lassi", "turmeric latte": "Golden Milk",
    "matcha": "Matcha Latte", "chai": "Chai Latte", "black coffee": "Americano",
    "milk tea": "Ceylon Milk Tea", "flat white": "Flat White", "cafe latte": "Latte",
}
 
STOP = set("""what whats with that this have make recipe recipes drink drinks show tell about price
much cost does give please want would like some need menu list which from your how can you the for and
ingredients ingredient steps step instructions made contain contains caffeine served more info details
detail know when there where they them then than just also into over here been were will today
something anything best good nice cold iced hot warm""".split())
 
SWEET_WORDS = ("syrup", "sugar", "chocolate", "caramel", "honey", "condensed", "ice cream",
               "whipped", "jaggery", "molasses", "cocoa", "oreo")
FRUIT_WORDS = ("mango", "strawberr", "berr", "banana", "pineapple", "watermelon", "orange",
               "lemon", "lime", "passion", "peach", "papaya", "avocado", "apple", "coconut")
 
CATEGORY_RX = [
    (re.compile(r"\bteas?\b"), ["Tea", "Iced Tea"], "tea"),
    (re.compile(r"\bcoffees?\b"), ["Espresso", "Milk Coffee", "Iced Coffee", "Specialty Lattes"], "coffee"),
    (re.compile(r"\b(smoothies?|juices?|fresh)\b"), ["Smoothies & Fresh"], "smoothie/juice"),
    (re.compile(r"\b(shakes?|frappes?|blended)\b"), ["Blended & Shakes"], "shake/frappe"),
    (re.compile(r"\b(sodas?|coolers?|mocktails?|lemonades?)\b"), ["Coolers & Sodas"], "cooler/soda"),
    (re.compile(r"\bespressos?\b"), ["Espresso"], "espresso"),
]
 
GREET_RE = re.compile(r"\b(hi|hello|hey|yo|howdy|good (?:morning|afternoon|evening))\b")
BYE_RE = re.compile(r"\b(bye|goodbye|see you|cya|quit|exit)\b")
THANKS_RE = re.compile(r"\b(thanks|thank you|thx|cheers)\b")
HELP_RE = re.compile(r"\b(help|what can you do|commands|how do you work)\b")
MENU_RE = re.compile(r"\b(menu|what do you (?:have|serve|offer|sell)|all drinks)\b")
CATS_RE = re.compile(r"\b(categories|category|types of drinks|kinds of drinks|sections)\b")
COUNT_RE = re.compile(r"\bhow many (?:drinks|recipes|items)\b")
RANDOM_RE = re.compile(r"\b(surprise me|random|you choose|choose for me|pick for me|anything)\b")
LISTY_RE = re.compile(r"\b(which|what drinks|drinks|list|show me|any|something|recommend|suggest|"
                      r"ideas?|menu|surprise|random|cheapest|cheap|expensive|best)\b")
RECOMMEND_RE = re.compile(r"\b(recommend|suggest|suggestion|what should i|something|ideas?|best|"
                          r"popular|favou?rite|try)\b")
ALL_RE = re.compile(r"\b(list|all|which)\b")
 
COLD_RE = re.compile(r"\b(cold|iced|chilled|cool|refreshing|summer)\b")
HOT_RE = re.compile(r"\b(hot|warm|cosy|cozy)\b")
NOCAF_RE = re.compile(r"((no|without|zero|free of|non) caffeine|caffeine free|decaf|kids|children|child)")
STRONG_RE = re.compile(r"\b(strong|stronger|energy|energi[sz]ing|wake|boost)\b")
SWEET_RE = re.compile(r"\b(sweet|dessert|sugary)\b")
FRUIT_RE = re.compile(r"\b(fruit|fruity|fruits)\b")
CHOC_RE = re.compile(r"\bchocolate\b")
MILKY_RE = re.compile(r"\b(milky|creamy)\b")
LATTE_RE = re.compile(r"\blattes\b")
CHEAP_RE = re.compile(r"\b(cheap|cheapest|budget|affordable)\b")
EXPENSIVE_RE = re.compile(r"\b(expensive|priciest|most expensive)\b")
ING_RE = re.compile(r"\b(?:with|contains?|containing|has|have|having|using|includes?)\s+"
                    r"(?:some |any |a |an |the )?([a-z]+(?: (?:and|or) [a-z]+)*)")
 
RECIPE_RE = re.compile(r"\b(recipe|recipes|steps?|instructions?|method|directions|prepare|"
                       r"make|how (?:do|can|would|should) (?:i|you|we)|how to)\b")
INGR_RE = re.compile(r"\b(ingredients?|what(?: ?s| is| are)? (?:in|inside)|made (?:of|from|with)|"
                     r"contains?|what do (?:i|you) need|need for)\b")
PRICE_RE = re.compile(r"\b(price|cost|costs|how much|expensive|cheap|pay|charge)\b")
CAFF_RE = re.compile(r"\b(caffeine|caffeinated|decaf|energy|stimulant)\b")
TEMP_RE = re.compile(r"\b(hot or (?:cold|iced)|cold or hot|temperature|served (?:hot|cold|iced|warm)|"
                     r"is it (?:hot|cold|iced))\b")
TIP_RE = re.compile(r"\b(tip|tips|advice|trick|secret)\b")
 
HELP_TEXT = (
    "I know all 100 drinks on the menu. Try asking me:\n"
    "  - recipe for a cappuccino\n"
    "  - what's in a virgin mojito?\n"
    "  - how much is an iced latte?\n"
    "  - does cold brew have caffeine?\n"
    "  - recommend something cold and sweet\n"
    "  - which drinks have mint?\n"
    "  - show me caffeine-free teas\n"
    "  - what's the cheapest drink?\n"
    "You can also just click a drink on the left!"
)
 
DEFAULTS = [
    "Hmm, I didn't catch that. Try 'recipe for latte' or type 'help'.",
    "Not sure what you mean. Ask me about a drink's recipe, price, ingredients or caffeine.",
    "I only speak coffee (and tea, and smoothies). Type 'help' for examples.",
]
 
 
class BaristaBrain:
    def __init__(self, drinks):
        self.drinks = drinks
        self.last = None                                   # the drink we were last talking about
        self.names = {normalize(d["name"]): d for d in drinks}
        self.by_name = {d["name"]: d for d in drinks}
        self.exact_order = sorted(self.names, key=len, reverse=True)       # longest first
        self.alias_order = sorted(ALIASES, key=len, reverse=True)
        self.ing_text = {d["id"]: normalize(" ".join(d["ingredients"])) for d in drinks}
 
    # ------------------------------------------------------------ finding a drink
    def find_drink(self, norm):
        for key in self.exact_order:                       # 1) exact name (+ optional plural)
            if re.search(rf"\b{re.escape(key)}s?\b", norm):
                return self.names[key]
        if not re.search(r"\b(which|list|drinks)\b", norm):
            for alias in self.alias_order:                 # 2) nicknames: boba, psl, thambili...
                if re.search(rf"\b{re.escape(alias)}\b", norm):
                    return self.by_name[ALIASES[alias]]
        words = norm.split()                               # 3) typos: "capuccino" -> cappuccino
        for n in (4, 3, 2, 1):
            for i in range(len(words) - n + 1):
                gram = " ".join(words[i:i + n])
                if len(gram) < 5:
                    continue
                close = difflib.get_close_matches(gram, self.names, n=1, cutoff=0.82)
                if close:
                    return self.names[close[0]]
        return None
 
    def partial_matches(self, norm):
        words = [w for w in norm.split() if len(w) >= 4 and w not in STOP]
        if not words:
            return []
        scored = []
        for key, d in self.names.items():
            hits = sum(1 for w in words if re.search(rf"\b{re.escape(w)}", key))
            if hits:
                scored.append((hits, d))
        if not scored:
            return []
        best = max(h for h, _ in scored)
        return [d for h, d in scored if h == best]
 
    #filters / lists
    def select(self, norm):
        """Filter the menu using words like cold, sweet, no caffeine, tea, 'with mint'."""
        pool, labels = list(self.drinks), []
 
        def narrow(test, label):
            nonlocal pool
            pool = [d for d in pool if test(d)]
            labels.append(label)
 
        if COLD_RE.search(norm):
            narrow(is_cold, "cold")
        elif HOT_RE.search(norm):
            narrow(lambda d: not is_cold(d), "hot")
        if NOCAF_RE.search(norm):
            narrow(lambda d: d["caffeine"] == "None", "caffeine-free")
        elif STRONG_RE.search(norm):
            narrow(lambda d: d["caffeine"] == "High", "strong")
        if SWEET_RE.search(norm):
            narrow(lambda d: any(w in self.ing_text[d["id"]] for w in SWEET_WORDS), "sweet")
        if FRUIT_RE.search(norm):
            narrow(lambda d: any(w in self.ing_text[d["id"]] for w in FRUIT_WORDS), "fruity")
        if CHOC_RE.search(norm):
            narrow(lambda d: "chocolate" in self.ing_text[d["id"]] or "cocoa" in self.ing_text[d["id"]],
                   "chocolate")
        if MILKY_RE.search(norm):
            narrow(lambda d: "milk" in self.ing_text[d["id"]], "creamy")
        for rx, cats, label in CATEGORY_RX:
            if rx.search(norm):
                narrow(lambda d, cats=cats: d["category"] in cats, label)
                break
        if LATTE_RE.search(norm):
            narrow(lambda d: "latte" in d["name"].lower(), "latte")
 
        m = ING_RE.search(norm)                            # "...with mint and lemon"
        if m:
            words = re.split(r"\s+(?:and|or)\s+", m.group(1))
            terms = [singular(t) for t in words if t not in STOP and len(t) >= 3]
            for t in terms:
                if t == "caffeine":
                    test = lambda d: d["caffeine"] != "None"
                else:
                    stem = t[:-1] if t.endswith("y") else t        # strawberry -> strawberr
                    test = lambda d, stem=stem: re.search(rf"\b{re.escape(stem)}", self.ing_text[d["id"]])
                if any(test(d) for d in pool):
                    narrow(test, f"with {t}")
 
        sort = None
        if CHEAP_RE.search(norm):
            sort = "cheapest"
            pool.sort(key=lambda d: d["price"])
            labels.append("cheapest")
        elif EXPENSIVE_RE.search(norm):
            sort = "priciest"
            pool.sort(key=lambda d: -d["price"])
            labels.append("priciest")
 
        if not labels:
            return None
        label = " + ".join(labels)
 
        if not pool:
            return (f"Hmm, nothing on my menu matches '{label}'. Try loosening one of those words.", None)
 
        if sort:
            lines = [f"  - {d['name']} ({price_str(d)})" for d in pool[:5]]
            return (f"The {label} drinks that fit:\n" + "\n".join(lines), None)
 
        if RECOMMEND_RE.search(norm) and not ALL_RE.search(norm):
            picks = random.sample(pool, min(3, len(pool)))
            lines = [f"  - {d['name']} ({price_str(d)}): {', '.join(d['ingredients'][:3])}..." for d in picks]
            return (f"For {label}, I'd suggest:\n" + "\n".join(lines) +
                    "\nAsk for any recipe, e.g. 'recipe for " + picks[0]["name"] + "'.", None)
 
        shown = pool[:12]
        lines = [f"  - {d['name']} ({price_str(d)})" for d in shown]
        more = f"\n...and {len(pool) - 12} more. Use the search box on the left to browse them all." \
            if len(pool) > 12 else ""
        return (f"I found {len(pool)} drink(s) matching '{label}':\n" + "\n".join(lines) + more, None)
 
    #answers about one drink
    def about_drink(self, d, norm):
        self.last = d
        parts = []
        if RECIPE_RE.search(norm):
            parts.append(recipe_text(d))
        elif INGR_RE.search(norm):
            parts.append(f"{d['name']} is made with:\n" + "\n".join(f"  - {i}" for i in d["ingredients"]))
        if PRICE_RE.search(norm):
            parts.append(f"{d['name']} costs {price_str(d)}.")
        if CAFF_RE.search(norm):
            level = d["caffeine"]
            parts.append(f"{d['name']} is caffeine-free." if level == "None"
                         else f"{d['name']} has {level.lower()} caffeine.")
        if TEMP_RE.search(norm):
            parts.append(f"{d['name']} is served {d['temp'].lower()}.")
        if TIP_RE.search(norm):
            parts.append(f"Barista tip: {d['tip']}")
        if not parts:                                       # just the name, or "tell me about"
            main = ", ".join(d["ingredients"][:3])
            parts.append(f"{d['name']} - {d['category']}, served {d['temp'].lower()}, "
                         f"caffeine: {d['caffeine'].lower()}, {price_str(d)}.\n"
                         f"Main ingredients: {main}...\n"
                         f"Ask me for the 'recipe' to see every step.")
        return "\n\n".join(parts)
 
    # main entry point
    def reply(self, raw):
        """Returns (answer_text, drink_to_show_or_None)."""
        norm = normalize(raw)
        if not norm:
            return "Say something! I'm here all day.", None
 
        drink = self.find_drink(norm)
        if LISTY_RE.search(norm) or not drink:
            res = self.select(norm)
            if res:
                return res
        if drink:
            return self.about_drink(drink, norm), drink
 
        if GREET_RE.search(norm):
            return "Hi, I'm Barry! Pick a drink on the left or ask me anything - try 'help'.", None
        if BYE_RE.search(norm):
            return "Bye! Come back when you need caffeine.", None
        if THANKS_RE.search(norm):
            return "You're welcome! Anything else?", None
        if HELP_RE.search(norm):
            return HELP_TEXT, None
        if COUNT_RE.search(norm):
            return f"I know {len(self.drinks)} drinks in {len(CATEGORIES)} categories.", None
        if CATS_RE.search(norm) or MENU_RE.search(norm):
            lines = []
            for cat in CATEGORIES:
                n = sum(1 for d in self.drinks if d["category"] == cat)
                lines.append(f"  - {cat} ({n})")
            return ("Here's my menu by category:\n" + "\n".join(lines) +
                    "\nAsk e.g. 'show me teas' or use the list on the left."), None
        if RANDOM_RE.search(norm):
            d = random.choice(self.drinks)
            self.last = d
            return f"How about a {d['name']}?\n\n" + recipe_text(d), d
 
        matches = self.partial_matches(norm)
        if len(matches) == 1:
            return self.about_drink(matches[0], norm), matches[0]
        if 1 < len(matches) <= 8:
            names = "\n".join(f"  - {d['name']}" for d in matches)
            return f"Did you mean one of these?\n{names}", None
 
        if self.last and (RECIPE_RE.search(norm) or INGR_RE.search(norm) or PRICE_RE.search(norm)
                          or CAFF_RE.search(norm) or TEMP_RE.search(norm) or TIP_RE.search(norm)):
            return self.about_drink(self.last, norm), self.last
 
        return random.choice(DEFAULTS), None
 
 

#  GUI

class RecipeView(tk.Frame):
    """Picture + title + recipe text. Used in the main window AND the pop-up window."""
 
    def __init__(self, parent, size=230, **kw):
        super().__init__(parent, bg=PANEL, **kw)
        self.size = size
        self.photo = None
        self.canvas = tk.Canvas(self, width=size, height=size, bg="#f6ede3", highlightthickness=0)
        self.canvas.pack(pady=(10, 2))
        self.caption = tk.Label(self, text="", font=("Helvetica", 8), bg=PANEL, fg=MUTED)
        self.caption.pack()
        self.title = tk.Label(self, text="", font=("Helvetica", 17, "bold"), bg=PANEL,
                              fg=ACCENT, wraplength=380)
        self.title.pack(pady=(6, 0))
        self.meta = tk.Label(self, text="", font=("Helvetica", 10), bg=PANEL, fg=MUTED,
                             wraplength=380)
        self.meta.pack(pady=(0, 6))
        self.text = scrolledtext.ScrolledText(self, wrap="word", height=6, bd=0, bg=PANEL,
                                              font=("Helvetica", 11), padx=12, pady=4,
                                              state="disabled", cursor="arrow")
        self.text.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        self.text.tag_config("h", font=("Helvetica", 12, "bold"), foreground=HILITE,
                             spacing1=6, spacing3=2)
        self.text.tag_config("body", lmargin1=6, lmargin2=24, spacing1=2)
        self.text.tag_config("tip", font=("Helvetica", 11, "italic"), foreground=ACCENT, spacing1=4)
        self.show(None)
 
    def show(self, d):
        t = self.text
        t.config(state="normal")
        t.delete("1.0", "end")
        self.canvas.delete("all")
        if d is None:
            self.title.config(text="Choose a drink")
            self.meta.config(text="Pick one from the list on the left to see its recipe.")
            self.caption.config(text="")
            self.canvas.create_text(self.size // 2, self.size // 2, text="(drink picture)",
                                    fill=MUTED, font=("Helvetica", 12))
            t.config(state="disabled")
            return
 
        self.title.config(text=d["name"])
        self.meta.config(text=f"{d['category']}   |   {d['temp']}   |   "
                              f"Caffeine: {d['caffeine']}   |   {price_str(d)}")
        photo = load_photo(d, self.size)
        if photo:
            self.photo = photo                      # keep a reference or tkinter drops the image
            self.canvas.create_image(self.size // 2, self.size // 2, image=photo)
            self.caption.config(text="Photo")
        else:
            self.photo = None
            draw_drink(self.canvas, d, self.size)
            self.caption.config(text=f"Drawing - add a photo as images/{slugify(d['name'])}.png")
 
        t.insert("end", "Ingredients\n", "h")
        for ing in d["ingredients"]:
            t.insert("end", f"\u2022  {ing}\n", "body")
        t.insert("end", "\nSteps\n", "h")
        for n, step in enumerate(d["steps"], 1):
            t.insert("end", f"{n}.  {step}\n", "body")
        t.insert("end", f"\nBarista tip:  {d['tip']}\n", "tip")
        t.config(state="disabled")
        t.yview_moveto(0)
 
 
class BaristaApp:
    def __init__(self, root):
        self.root = root
        self.brain = BaristaBrain(DRINKS)
        self.visible = []
        self.current = None
        self.popup = None
        self.popup_view = None
 
        root.title("Barista Bar - 100 Drinks")
        root.geometry("1200x740")
        root.minsize(1000, 600)
        root.configure(bg=BG)
        try:
            ttk.Style().theme_use("clam")
        except tk.TclError:
            pass
 
        self.build_header()
        self.build_body()
        self.refresh_list()
        self.add_msg("Barry", "Hi, I'm Barry! Pick a drink on the left to see its recipe, "
                              "or ask me anything. Type 'help' for ideas.", "bot")
 
    # ---------------------------------------------------------------- layout
    def build_header(self):
        bar = tk.Frame(self.root, bg=DARK)
        bar.pack(fill="x")
        tk.Label(bar, text="\u2615  Barista Bar", font=("Helvetica", 20, "bold"),
                 bg=DARK, fg="#ffd9a8").pack(side="left", padx=18, pady=10)
        tk.Label(bar, text=f"{len(DRINKS)} drinks  \u2022  recipes  \u2022  ask me anything",
                 font=("Helvetica", 11), bg=DARK, fg="#d9c3a5").pack(side="right", padx=18)
 
    def build_body(self):
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=10, pady=10)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=0, minsize=270)
        body.grid_columnconfigure(1, weight=3, minsize=400)
        body.grid_columnconfigure(2, weight=2, minsize=330)
 
        self.build_chooser(tk.Frame(body, bg=PANEL), body)
        self.build_recipe_panel(body)
        self.build_chat(body)
 
    def section_title(self, parent, text):
        tk.Label(parent, text=text, font=("Helvetica", 13, "bold"), bg=PANEL,
                 fg=ACCENT, anchor="w").pack(fill="x", padx=12, pady=(10, 4))
 
    # ----- 1. chooser
    def build_chooser(self, frame, body):
        frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.section_title(frame, "1.  Choose a drink")
 
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.refresh_list())
        tk.Label(frame, text="Search", bg=PANEL, fg=MUTED, anchor="w").pack(fill="x", padx=12)
        tk.Entry(frame, textvariable=self.search_var, font=("Helvetica", 11), relief="solid",
                 bd=1).pack(fill="x", padx=12, pady=(0, 6), ipady=3)
 
        self.cat_var = tk.StringVar(value="All categories")
        cb = ttk.Combobox(frame, textvariable=self.cat_var, state="readonly",
                          values=["All categories"] + CATEGORIES)
        cb.pack(fill="x", padx=12, pady=2)
        cb.bind("<<ComboboxSelected>>", lambda e: self.refresh_list())
 
        self.temp_var = tk.StringVar(value="Hot or cold")
        tb = ttk.Combobox(frame, textvariable=self.temp_var, state="readonly",
                          values=["Hot or cold", "Hot only", "Cold only"])
        tb.pack(fill="x", padx=12, pady=2)
        tb.bind("<<ComboboxSelected>>", lambda e: self.refresh_list())
 
        self.decaf_var = tk.BooleanVar(value=False)
        tk.Checkbutton(frame, text="Caffeine-free only", variable=self.decaf_var, bg=PANEL,
                       activebackground=PANEL, command=self.refresh_list,
                       anchor="w").pack(fill="x", padx=8)
 
        # bottom items are packed FIRST so they never get squeezed out when the window is small
        self.button(frame, "Surprise me!", self.surprise).pack(side="bottom", fill="x", padx=12, pady=10)
        tk.Label(frame, text="Tip: double-click a drink to open its recipe in a new window.",
                 bg=PANEL, fg=MUTED, font=("Helvetica", 9), wraplength=240,
                 justify="left").pack(side="bottom", anchor="w", padx=12)
        self.count_label = tk.Label(frame, text="", bg=PANEL, fg=MUTED, font=("Helvetica", 9))
        self.count_label.pack(side="bottom", anchor="w", padx=12)
 
        holder = tk.Frame(frame, bg=PANEL)
        holder.pack(fill="both", expand=True, padx=12, pady=(4, 4))
        sb = tk.Scrollbar(holder)
        sb.pack(side="right", fill="y")
        self.listbox = tk.Listbox(holder, font=("Helvetica", 11), bd=0, highlightthickness=1,
                                  highlightbackground="#e3d5c2", activestyle="none",
                                  selectbackground=ACCENT, selectforeground="white", height=5,
                                  exportselection=False, yscrollcommand=sb.set, bg="white")
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.config(command=self.listbox.yview)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        self.listbox.bind("<Double-Button-1>", lambda e: self.open_popup())
 
    # ----- 2. recipe window
    def build_recipe_panel(self, body):
        frame = tk.Frame(body, bg=PANEL)
        frame.grid(row=0, column=1, sticky="nsew", padx=(0, 8))
        self.section_title(frame, "2.  Your recipe")
        row = tk.Frame(frame, bg=PANEL)
        row.pack(side="bottom", fill="x", padx=10, pady=(0, 10))
        self.button(row, "Open in new window", self.open_popup).pack(side="left", padx=(0, 6))
        self.button(row, "Set picture...", self.set_picture, alt=True).pack(side="left", padx=(0, 6))
        self.button(row, "Ask about this", self.ask_about_current, alt=True).pack(side="left")
        self.recipe = RecipeView(frame, size=230)
        self.recipe.pack(fill="both", expand=True)
 
    # ----- 3. chat
    def build_chat(self, body):
        frame = tk.Frame(body, bg=PANEL)
        frame.grid(row=0, column=2, sticky="nsew")
        self.section_title(frame, "3.  Ask me anything")
 
        row = tk.Frame(frame, bg=PANEL)
        row.pack(side="bottom", fill="x", padx=10, pady=(4, 10))
        self.entry = tk.Entry(row, font=("Helvetica", 12), relief="solid", bd=1)
        self.entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 6))
        self.entry.bind("<Return>", self.send)
        self.button(row, "Send", self.send).pack(side="right")
 
        chips = tk.Frame(frame, bg=PANEL)
        chips.pack(side="bottom", fill="x", padx=10)
        for label, question in (("Surprise me", "surprise me"),
                                ("Caffeine-free", "show me caffeine free drinks"),
                                ("Cold & sweet", "recommend something cold and sweet"),
                                ("Cheapest", "what's the cheapest drink")):
            tk.Button(chips, text=label, font=("Helvetica", 9), relief="flat", bg="#efe0cc",
                      fg=ACCENT, activebackground="#e3cfb2", padx=6, pady=2,
                      command=lambda q=question: self.ask(q)).pack(side="left", padx=(0, 4), pady=2)
 
        self.chat = scrolledtext.ScrolledText(frame, wrap="word", state="disabled", bd=0, height=8,
                                              bg="white", font=("Helvetica", 11), padx=10, pady=8)
        self.chat.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        self.chat.tag_config("who_bot", foreground=HILITE, font=("Helvetica", 9, "bold"), spacing1=8)
        self.chat.tag_config("who_user", foreground=ACCENT, font=("Helvetica", 9, "bold"),
                             spacing1=8, justify="right")
        self.chat.tag_config("bot", foreground="#3b2a20", lmargin1=4, lmargin2=4)
        self.chat.tag_config("user", foreground="#1f4e79", justify="right", rmargin=4)
        self.entry.focus()
 
    def button(self, parent, text, command, alt=False):
        return tk.Button(parent, text=text, command=command, relief="flat", cursor="hand2",
                         font=("Helvetica", 10, "bold"), padx=10, pady=6,
                         bg="#efe0cc" if alt else HILITE, fg=ACCENT if alt else "white",
                         activebackground="#e3cfb2" if alt else "#b06a30",
                         activeforeground=ACCENT if alt else "white")
 
    # ---------------------------------------------------------------- choosing drinks
    def filtered(self):
        q = normalize(self.search_var.get())
        cat = self.cat_var.get()
        temp = self.temp_var.get()
        out = []
        for d in DRINKS:
            if q and q not in normalize(d["name"]) and q not in normalize(" ".join(d["ingredients"])):
                continue
            if cat != "All categories" and d["category"] != cat:
                continue
            if temp == "Hot only" and is_cold(d):
                continue
            if temp == "Cold only" and not is_cold(d):
                continue
            if self.decaf_var.get() and d["caffeine"] != "None":
                continue
            out.append(d)
        return out
 
    def refresh_list(self):
        self.visible = self.filtered()
        self.listbox.delete(0, "end")
        for d in self.visible:
            self.listbox.insert("end", d["name"])
        self.count_label.config(text=f"{len(self.visible)} of {len(DRINKS)} drinks")
        if self.current in self.visible:
            i = self.visible.index(self.current)
            self.listbox.selection_set(i)
            self.listbox.see(i)
 
    def on_select(self, event=None):
        sel = self.listbox.curselection()
        if sel:
            self.show(self.visible[sel[0]])
 
    def show(self, drink):
        self.current = drink
        self.brain.last = drink                       # so "how do I make it?" works in the chat
        self.recipe.show(drink)
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.title(drink["name"])
            self.popup_view.show(drink)
 
    def select_in_list(self, drink):
        if drink not in self.visible:                 # clear filters so the drink is visible
            self.search_var.set("")
            self.cat_var.set("All categories")
            self.temp_var.set("Hot or cold")
            self.decaf_var.set(False)
            self.refresh_list()
        i = self.visible.index(drink)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(i)
        self.listbox.see(i)
        self.show(drink)
 
    def surprise(self):
        self.select_in_list(random.choice(DRINKS))
 
    # ---------------------------------------------------------------- pop-up window
    def open_popup(self):
        if self.current is None:
            messagebox.showinfo("Pick a drink", "Choose a drink first.")
            return
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.lift()
            self.popup_view.show(self.current)
            return
        self.popup = tk.Toplevel(self.root)
        self.popup.title(self.current["name"])
        self.popup.geometry("460x720")
        self.popup.configure(bg=PANEL)
        self.popup_view = RecipeView(self.popup, size=260)
        self.popup_view.pack(fill="both", expand=True)
        self.button(self.popup, "Close", self.popup.destroy, alt=True).pack(pady=(0, 10))
        self.popup_view.show(self.current)
 
    # ---------------------------------------------------------------- pictures
    def set_picture(self):
        if self.current is None:
            messagebox.showinfo("Pick a drink", "Choose a drink first.")
            return
        path = filedialog.askopenfilename(
            title=f"Choose a PNG or GIF picture for {self.current['name']}",
            filetypes=[("PNG or GIF", "*.png *.gif"), ("All files", "*.*")])
        if not path:
            return
        ext = Path(path).suffix.lower()
        if ext not in (".png", ".gif"):
            messagebox.showwarning("Unsupported file", "Please choose a .png or .gif file.")
            return
        IMAGE_DIR.mkdir(exist_ok=True)
        slug = slugify(self.current["name"])
        for old in IMAGE_DIR.glob(f"{slug}.*"):
            old.unlink()
        shutil.copy(path, IMAGE_DIR / f"{slug}{ext}")
        if load_photo(self.current, 230) is None:
            messagebox.showwarning("Could not read picture", "That image could not be loaded.")
        self.show(self.current)
 
    # ---------------------------------------------------------------- chat
    def add_msg(self, who, message, tag):
        self.chat.config(state="normal")
        self.chat.insert("end", f"{who}\n", f"who_{tag}")
        self.chat.insert("end", f"{message}\n", tag)
        self.chat.config(state="disabled")
        self.chat.see("end")
 
    def ask_about_current(self):
        if self.current is None:
            messagebox.showinfo("Pick a drink", "Choose a drink first.")
            return
        self.entry.delete(0, "end")
        self.entry.insert(0, f"Tell me about {self.current['name']}")
        self.entry.focus()
        self.entry.icursor("end")
 
    def ask(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        self.send()
 
    def send(self, event=None):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self.add_msg("You", text, "user")
        answer, drink = self.brain.reply(text)
 
        def deliver():
            self.add_msg("Barry", answer, "bot")
            if drink is not None:
                self.select_in_list(drink)           # show the drink's recipe + picture too
 
        self.root.after(300, deliver)                # tiny delay = "Barry is thinking"
 
 
if __name__ == "__main__":
    root = tk.Tk()
    BaristaApp(root)
    root.mainloop()