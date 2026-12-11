import random
import re
import tkinter as tk
from tkinter import scrolledtext
 
# ----------------------------------------------------------------------
# DATA: menu items with price and a grumpy comment for each
# ----------------------------------------------------------------------
MENU = {
    "espresso":        (2.50, "Finally, someone with taste. Don't ruin it with sugar."),
    "latte":           (4.00, "A latte. Milk with a hint of coffee. Bold."),
    "cappuccino":      (4.25, "Foam. You want foam. Fine."),
    "americano":       (3.00, "Hot water with attitude. Respect."),
    "mocha":           (4.75, "So you want dessert pretending to be coffee."),
    "pumpkin spice":   (5.50, "*long, tired sigh* ...Seasonal drinks. Of course."),
    "frappuccino":     (5.75, "That's not coffee, that's a milkshake with ambition."),
    "tea":             (2.00, "Tea? In MY coffee shop? ...Fine. Teabag's in the cup."),
    "cold brew":       (4.50, "Patience and ice. Okay, you might be alright."),
}
 
GREETINGS = [
    "What do you want? Make it quick, the line is... just you, but still.",
    "Ugh, a customer. Welcome. What'll it be?",
    "Hi. I'm Barry. I'm not paid enough for small talk. Order?",
]
 
DEFAULTS = [
    "I don't understand that, and honestly I don't have the energy to try.",
    "Speak coffee or speak nothing. Try 'menu'.",
    "...What? Type 'help' if you're lost.",
    "Is that a drink? No? Then why are you telling me?",
]
 
 
# ----------------------------------------------------------------------
# THE BOT BRAIN
# ----------------------------------------------------------------------
class BaristaBot:
    def __init__(self):
        self.order = []          # list of drink names the user has ordered
        self.name = None         # remembered customer name
        self.paid = False
 
    # -- helpers -------------------------------------------------------
    def _total(self):
        return sum(MENU[d][0] for d in self.order)
 
    def _find_drinks(self, text):
        """Return every menu item mentioned in text (longest names first)."""
        found = []
        for drink in sorted(MENU, key=len, reverse=True):
            if re.search(r"\b" + re.escape(drink) + r"s?\b", text):
                found.append(drink)
                text = text.replace(drink, "")  # avoid double-matching "cold brew" etc.
        return found
 
    def _who(self):
        return f", {self.name}" if self.name else ""
 
    # -- main entry point ----------------------------------------------
    def reply(self, user_text):
        text = user_text.lower().strip()
 
        if not text:
            return "Silence. My favorite customer so far."
 
        # 1. Name introduction: "my name is Sam" / "I'm Sam" / "call me Sam"
        m = re.search(r"(?:my name is|call me|i am|i'm)\s+([a-z]+)", text)
        if m and m.group(1) not in ("hungry", "thirsty", "tired", "fine", "good", "ok"):
            self.name = m.group(1).capitalize()
            return f"{self.name}. Great. I'll forget it by lunch. Anyway, what do you want?"
 
        # 2. Goodbye
        if re.search(r"\b(bye|goodbye|see you|exit|quit|leave)\b", text):
            return "Finally. Don't let the door hit you on the way out."
 
        # 3. Greeting
        if re.search(r"\b(hi|hello|hey|yo|good (morning|afternoon|evening))\b", text):
            return random.choice(GREETINGS)
 
        # 4. Help
        if re.search(r"\b(help|what can you do|commands)\b", text):
            return ("Try: 'menu', 'I want a latte', 'remove latte', "
                    "'my order', 'how much', 'pay', or tell me your name.")
 
        # 5. Menu
        if re.search(r"\b(menu|what do you (have|serve)|options)\b", text):
            lines = [f"  - {d.title()}: ${p:.2f}" for d, (p, _) in MENU.items()]
            return "Here's what we've got:\n" + "\n".join(lines)
 
        # 6. Remove / cancel items
        if re.search(r"\b(remove|cancel|delete|undo|nevermind|never mind)\b", text):
            drinks = self._find_drinks(text)
            if "cancel" in text and not drinks or "never mind" in text or "nevermind" in text:
                self.order.clear()
                return "Wow. Made me stand here for nothing. Order cleared."
            for d in drinks:
                if d in self.order:
                    self.order.remove(d)
                    return f"Removed your {d}. Indecisive, much?"
            return "That's not even in your order. Pay attention."
 
        # 7. Show order / total
        if re.search(r"\b(my order|what did i order|total|how much|bill|price|cost)\b", text) \
                and not self._find_drinks(text):
            if not self.order:
                return "You haven't ordered anything. Total: $0.00. Impressive."
            items = ", ".join(self.order)
            return f"You have: {items}.\nTotal: ${self._total():.2f}."
 
        # 8. Pay
        if re.search(r"\b(pay|checkout|check out|card|cash|done|that's all|thats all)\b", text):
            if not self.order:
                return "Pay for what? Air? Order something first."
            total = self._total()
            self.order.clear()
            return (f"That's ${total:.2f}. Tip jar is right there{self._who()}. "
                    "It's not decoration. Enjoy your drink.")
 
        # 9. Thanks
        if re.search(r"\b(thanks|thank you|thx)\b", text):
            return "Yeah, yeah. Don't mention it. Seriously, don't."
 
        # 10. How are you
        if re.search(r"how are you|how's it going|how are things", text):
            return "I've been on my feet since 5 a.m. and someone asked for oat milk. How do YOU think?"
 
        # 11. Ordering drinks (checked late so 'remove latte' etc. is handled above)
        drinks = self._find_drinks(text)
        if drinks:
            replies = []
            for d in drinks:
                self.order.append(d)
                replies.append(f"{d.title()} added. {MENU[d][1]}")
            replies.append(f"Running total: ${self._total():.2f}.")
            return "\n".join(replies)
 
        # 12. Wants something but didn't name a valid drink
        if re.search(r"\b(want|order|get|give|have|can i)\b", text):
            return "We don't make that. Type 'menu' and pick something that exists."
 
        return random.choice(DEFAULTS)
 
 
# ----------------------------------------------------------------------
# THE GUI
# ----------------------------------------------------------------------
class ChatApp:
    BG = "#2b1d14"       # dark coffee
    PANEL = "#3d2a1d"
    USER_COLOR = "#f5d6a8"
    BOT_COLOR = "#ffb86b"
    TEXT = "#fff4e6"
 
    def __init__(self, root):
        self.root = root
        self.bot = BaristaBot()
 
        root.title("Grumpy Barista Chatbot")
        root.geometry("480x600")
        root.configure(bg=self.BG)
        root.minsize(380, 400)
 
        # Header
        tk.Label(root, text="Barry the Grumpy Barista", font=("Helvetica", 16, "bold"),
                 bg=self.BG, fg=self.BOT_COLOR, pady=10).pack(fill="x")
 
        # Chat display (read-only)
        self.chat = scrolledtext.ScrolledText(
            root, wrap="word", state="disabled", bg=self.PANEL, fg=self.TEXT,
            font=("Helvetica", 11), bd=0, padx=10, pady=10)
        self.chat.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.chat.tag_config("user", foreground=self.USER_COLOR, justify="right",
                             spacing1=6, rmargin=6)
        self.chat.tag_config("bot", foreground=self.BOT_COLOR, spacing1=6, lmargin1=6, lmargin2=6)
 
        # Input row
        row = tk.Frame(root, bg=self.BG)
        row.pack(fill="x", padx=10, pady=(0, 10))
 
        self.entry = tk.Entry(row, font=("Helvetica", 12), bg=self.PANEL, fg=self.TEXT,
                              insertbackground=self.TEXT, relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.entry.bind("<Return>", self.send)   # Enter key sends too
        self.entry.focus()
 
        tk.Button(row, text="Send", command=self.send, bg=self.BOT_COLOR, fg="#2b1d14",
                  font=("Helvetica", 11, "bold"), relief="flat", padx=14, pady=6).pack(side="right")
 
        # Opening line
        self.add_message("Barry", "Welcome. Type 'menu' to see what I grudgingly serve.", "bot")
 
    def add_message(self, sender, message, tag):
        self.chat.config(state="normal")
        self.chat.insert("end", f"{sender}: {message}\n", tag)
        self.chat.config(state="disabled")
        self.chat.see("end")                      # auto-scroll
 
    def send(self, event=None):
        user_text = self.entry.get().strip()
        if not user_text:
            return
        self.entry.delete(0, "end")
        self.add_message("You", user_text, "user")
 
        reply = self.bot.reply(user_text)
        # Small delay so it feels like the bot is "thinking"
        self.root.after(500, lambda: self.add_message("Barry", reply, "bot"))
 
        # Close the window shortly after a goodbye
        if reply.startswith("Finally. Don't let"):
            self.root.after(2000, self.root.destroy)
 
 
if __name__ == "__main__":
    root = tk.Tk()
    ChatApp(root)
    root.mainloop()