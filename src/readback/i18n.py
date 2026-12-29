"""Slovak and English texts.

The English wording is the lookup key, so English needs no table.  The language
is the running Flask app's setting; outside an app (the command line, plain
library calls) texts stay English.
"""

from __future__ import annotations

from datetime import datetime

from flask import current_app, has_app_context
from markupsafe import escape


def current_language() -> str:
    if has_app_context():
        settings = current_app.config.get("READBACK_SETTINGS")
        if settings is not None:
            return settings.lang
    return "en"


def t(text: str, /, **values: object) -> str:
    """``text`` in the current language with ``{placeholders}`` filled in."""
    if current_language() == "sk":
        text = SK.get(text, text)
    if not values:
        return text
    if any(hasattr(value, "__html__") for value in values.values()):
        return escape(text).format(**values)
    return text.format(**values)


def tn(one: str, many: str, n: float) -> str:
    """The word that goes with the number ``n`` (the number is not included)."""
    shown = round(float(n), 1)
    if current_language() != "sk":
        return one if shown == 1 else many
    forms = SK[(one, many)]
    if shown != int(shown):
        return forms[3]
    if shown == 1:
        return forms[0]
    return forms[1] if 2 <= shown <= 4 else forms[2]


def N_(text: str) -> str:
    """Mark a text stored in a table so the completeness test sees it."""
    return text


def format_number(value: object) -> str:
    """Whole numbers as whole numbers, one decimal only when needed."""
    try:
        amount = float(str(value or 0))
    except (TypeError, ValueError):
        return "0"
    if abs(amount - round(amount)) < 0.001:
        return f"{amount:.0f}"
    text = f"{amount:.1f}".rstrip("0").rstrip(".")
    return text.replace(".", ",") if current_language() == "sk" else text


def format_date(value: datetime) -> str:
    if current_language() == "sk":
        return f"{value.day}. {value.month}. {value.year}"
    return f"{value.strftime('%b')} {value.day}, {value.year}"


def format_day(value: datetime) -> str:
    if current_language() == "sk":
        return f"{value.day}. {value.month}."
    return f"{value.strftime('%b')} {value.day}"


SK: dict = {
    # Counted words: exactly 1; 2-4; 0 and 5 or more; fraction.
    ("point", "points"): ("bod", "body", "bodov", "bodu"),
    ("question", "questions"): ("otázka", "otázky", "otázok", "otázky"),
    ("match", "matches"): ("výsledok", "výsledky", "výsledkov", "výsledku"),
    ("title", "titles"): ("titul", "tituly", "titulov", "titulu"),
    ("reader", "readers"): ("čitateľ", "čitatelia", "čitateľov", "čitateľa"),
    ("book", "books"): ("kniha", "knihy", "kníh", "knihy"),
    ("draft to review", "drafts to review"): (
        "koncept na kontrolu", "koncepty na kontrolu",
        "konceptov na kontrolu", "konceptu na kontrolu",
    ),
    ("approved quiz", "approved quizzes"): (
        "schválený kvíz", "schválené kvízy", "schválených kvízov", "schváleného kvízu",
    ),
    ("quiz", "quizzes"): ("kvíz", "kvízy", "kvízov", "kvízu"),
    ("book finished", "books finished"): (
        "prečítaná kniha", "prečítané knihy", "prečítaných kníh", "prečítanej knihy",
    ),
    ("quiz taken", "quizzes taken"): (
        "vyplnený kvíz", "vyplnené kvízy", "vyplnených kvízov", "vyplneného kvízu",
    ),

    # Every page
    "Skip to content": "Preskočiť na obsah",
    "a cozy shelf": "útulná polička",
    "Main": "Hlavná ponuka",
    "Readers": "Čitatelia",
    "Parent area": "Pre rodičov",
    "Everything on this shelf stays on this machine.": "Všetko na tejto poličke zostáva v tomto počítači.",
    "Something went wrong.": "Niečo sa pokazilo.",
    "We couldn't find that page.": "Túto stránku sme nenašli.",
    "Back to the readers": "Späť na čitateľov",

    # Child screens
    "Who's reading today?": "Kto dnes číta?",
    "Pick your name, choose a book, and put a story on your shelf.": "Vyber svoje meno, zvoľ si knihu a pridaj na poličku nový príbeh.",
    "No readers yet. A grown-up can add the first name.": "Zatiaľ tu nikto nie je. Prvé meno môže pridať dospelý.",
    "Add a reader": "Pridať čitateľa",
    "Nib the bookworm waving from an open book": "Knižný červík Nib máva z otvorenej knihy",
    "Pick a reader": "Vyber čitateľa",
    "Choose a reader to open their shelf.": "Vyber čitateľa a otvor jeho poličku.",
    "A brand-new shelf with room for a first book.": "Nová polička, ktorá čaká na prvú knihu.",
    "Open shelf": "Otvoriť poličku",
    "Recently read": "Naposledy čítané",
    "The last few quizzes on every shelf.": "Posledné kvízy zo všetkých poličiek.",
    "logged without a quiz": "zapísané bez kvízu",
    "Logged": "Zapísané",
    "{correct} of {total} right": "správne {correct} z {total}",
    "Passed": "Úspech",
    "Try again": "Skús znova",
    "No quizzes taken yet. Pick a reader above and the first one will show up here.": "Zatiaľ nie sú žiadne kvízy. Vyber čitateľa a prvý sa zobrazí tu.",
    "{name}'s shelf": "Polička: {name}",
    "Reading goal": "Čitateľský cieľ",
    "Goal reached!": "Cieľ splnený!",
    "{n}%": "{n} %",
    "Progress toward your reading goal": "Ako blízko si k svojmu cieľu",
    "{points} of {goal} points": "Body: {points} z {goal}",
    "next stop {points}": "ďalšia zastávka: {points}",
    "{points} to go is behind you": "zostávajúcich {points} máš za sebou",
    "Badges": "Odznaky",
    "Next up": "Čo ťa čaká",
    "One quiz at a time. Take your time and enjoy the story.": "Vždy len jeden kvíz. Neponáhľaj sa a uži si príbeh.",
    "Up next": "Na rade",
    "by {author}": "Autor: {author}",
    "{points} pts when you pass": "{points} b. za úspešný kvíz",
    "{points} pts": "{points} b.",
    "Take quiz": "Spustiť kvíz",
    "Book {id}": "Kniha {id}",
    "Book": "Kniha",
    "Every book on this shelf is finished. That is a lot of reading.": "Všetky knihy na tejto poličke sú prečítané. To je veľa čítania!",
    "No books on the shelf yet. A grown-up can add the first one.": "Na poličke zatiaľ nie sú knihy. Prvú môže pridať dospelý.",
    "Ask a grown-up for a new book": "Popros dospelého o novú knihu",
    "Books you finished": "Prečítané knihy",
    "Finished": "Prečítané",
    "{n} out of 3 stars": "Hviezdičky: {n} z 3",
    "Take it again": "Skúsiť ešte raz",
    "Nothing here yet. Your first finished book lands on this shelf.": "Zatiaľ tu nič nie je. Prvá prečítaná kniha pristane práve tu.",
    "See what's next": "Pozri, čo ťa čaká",
    "Ask a grown-up for a book": "Popros dospelého o knihu",
    "Read a book without a quiz?": "Máš prečítanú knihu bez kvízu?",
    "Some books have no quiz. Log one you finished and its points land right away — once per book.": "Niektoré knihy nemajú kvíz. Zapíš prečítanú knihu a body dostaneš hneď — za každú knihu raz.",
    "Book you finished": "Prečítaná kniha",
    "Log it": "Zapísať",
    "Quiz: {title}": "Kvíz: {title}",
    "Quiz": "Kvíz",
    "Take your time, {name}. Pick one answer for each question.": "Neponáhľaj sa, {name}. Pri každej otázke vyber jednu odpoveď.",
    "Question {n} of {total}": "Otázka {n} z {total}",
    "· all on this page": "· všetky sú na tejto stránke",
    "Every question needs an answer. Skipped ones count as wrong.": "Odpovedz na každú otázku. Vynechaná sa počíta ako nesprávna.",
    "Check my answers": "Skontrolovať odpovede",
    "Result": "Výsledok",
    "score": "skóre",
    "You did it, {name}!": "Výborne, {name}!",
    "Almost there, {name}.": "Už len kúsok, {name}.",
    "{correct} of {total} questions correct": "Správne odpovede: {correct} z {total}",
    "You now have {points} {noun}": "Teraz máš {points} {noun}",
    "Goal reached — {points} {noun} and counting.": "Cieľ {points} {noun} je splnený a body pribúdajú.",
    "{points} {noun} to your {goal}-point goal.": "Do cieľa {goal} ti chýba: {points} {noun}.",
    "Points earned {earned} · Points total {total}": "Získané body: {earned} · Body spolu: {total}",
    "Back to my shelf": "Späť na moju poličku",
    "Nib celebrating": "Nib oslavuje",
    "Review your answers": "Pozri si svoje odpovede",
    "Show": "Ukázať",
    "Hide": "Skryť",
    "Question {n}": "Otázka {n}",
    "· Correct": "· Správne",
    "· Worth another look": "· Pozri sa ešte raz",
    "Your answer": "Tvoja odpoveď",
    "(no answer)": "(bez odpovede)",
    "Correct answer": "Správna odpoveď",
    "This quiz attempt was not submitted.": "Tento kvíz nebol odovzdaný.",
    "Pick a book to log.": "Vyber knihu, ktorú chceš zapísať.",
    "Logged. +{points} {noun}.": "Zapísané. +{points} {noun}.",

    # Badges
    "First finish": "Prvá kniha",
    "Finish your first book.": "Prečítaj svoju prvú knihu.",
    "Bookworm": "Knihomoľ",
    "Finish 3 books.": "Prečítaj 3 knihy.",
    "Shelf hunter": "Lovec poličiek",
    "Finish 10 books.": "Prečítaj 10 kníh.",
    "Century club": "Klub stovkárov",
    "Earn 100 points.": "Získaj 100 bodov.",
    "Week warrior": "Hrdina týždňa",
    "Finish a book this week.": "Prečítaj knihu tento týždeň.",
    "Perfect page": "Dokonalá strana",
    "Score 100% on a quiz.": "Získaj v kvíze 100 %.",
    "Goal getter": "Cieľ v kapse",
    "Reach your {goal} point goal.": "Dosiahni svoj bodový cieľ: {goal}.",

    # Parent: unlock and overview
    "Unlock parent area": "Odomknúť rodičovskú časť",
    "Enter the parent PIN to continue.": "Ak chcete pokračovať, zadajte rodičovský PIN.",
    "PIN": "PIN",
    "Unlock": "Odomknúť",
    "That PIN is not correct.": "Nesprávny PIN.",
    "Review quizzes and manage the shelf": "Kontrola kvízov a správa poličky",
    "Approve drafts before readers see them, add readers, and keep the book list and reading log current.": "Schvaľujte koncepty skôr, než ich uvidia deti, pridávajte čitateľov a udržiavajte zoznam kníh a čitateľský záznam aktuálny.",
    "Drafts to review": "Koncepty na kontrolu",
    "Open a draft, check every question, then approve it for the shelf.": "Otvorte koncept, skontrolujte každú otázku a potom ho schváľte.",
    "{n} waiting": "čaká: {n}",
    "drafted {date}": "vytvorené {date}",
    "Review": "Kontrola",
    "Nothing waiting. Generate a draft from the {link} when a reader is ready for a quiz.": "Nič nečaká. Keď bude dieťa pripravené na kvíz, vytvorte koncept cez {link}.",
    "book list": "zoznam kníh",
    "Library at a glance": "Prehľad knižnice",
    "New reader name": "Meno nového čitateľa",
    "Add reader": "Pridať čitateľa",
    "No activity yet": "Zatiaľ bez aktivity",
    "View shelf": "Zobraziť poličku",
    "No readers yet. Add the first name above.": "Zatiaľ žiadni čitatelia. Pridajte prvé meno vyššie.",
    "Library and reports": "Knižnica a prehľady",
    "Manage books, stickers, and import a CSV": "Spravovať knihy a nálepky, importovať CSV",
    "Look a book up in the AR catalog": "Vyhľadať knihu v katalógu AR",
    "Set reading goals": "Nastaviť čitateľské ciele",
    "Weekly reports and badges": "Týždenné prehľady a odznaky",
    "Download the reading log (CSV)": "Stiahnuť čitateľský záznam (CSV)",
    "A reader name is required.": "Zadajte meno čitateľa.",
    "A reader named {name} already exists.": "Čitateľ s menom {name} už existuje.",
    "Added reader {name}.": "Pridaný čitateľ: {name}.",

    # Parent: books
    "Books": "Knihy",
    "Import the family's book list, then generate a draft quiz for a title when a reader is ready for it.": "Importujte rodinný zoznam kníh a keď bude dieťa pripravené, vytvorte ku knihe koncept kvízu.",
    "Import a CSV": "Import CSV",
    "CSV file": "Súbor CSV",
    "Import books": "Importovať knihy",
    "No file chosen yet.": "Zatiaľ nie je vybraný súbor.",
    "File ready — click Import books.": "Súbor je pripravený — kliknite na Importovať knihy.",
    "Columns: {columns}. Title is required.": "Stĺpce: {columns}. Stĺpec title je povinný.",
    "Book list": "Zoznam kníh",
    "Default": "Predvolene",
    "questions per quiz. Change a row's number to generate a different length.": "otázok na kvíz. Inú dĺžku nastavíte zmenou čísla v riadku.",
    "Title": "Názov",
    "Author": "Autor",
    "Points": "Body",
    "Grade": "Ročník",
    "Latest quiz": "Posledný kvíz",
    "Sticker": "Nálepka",
    "Questions": "Otázky",
    "Remove": "Odstrániť",
    "Not generated": "Nevytvorený",
    "Questions for {title}": "Počet otázok: {title}",
    "Generate": "Vytvoriť",
    "Sticker for {title}": "Nálepka: {title}",
    "Save": "Uložiť",
    "Remove this book and its history": "Odstrániť knihu aj s históriou",
    "No books yet. Import a CSV above.": "Zatiaľ žiadne knihy. Importujte súbor CSV vyššie.",
    "Choose a CSV file to import.": "Vyber súbor CSV na import.",
    "The import file must be a .csv file.": "Importovať sa dá iba súbor .csv.",
    "The import failed: {error}": "Import zlyhal: {error}",
    "Imported {inserted} new, updated {updated}, skipped {skipped}.": "Import: nové {inserted}, aktualizované {updated}, preskočené {skipped}.",
    "row {line}: {error}": "riadok {line}: {error}",
    "points {raw} is not a number": "body {raw} nie sú číslo",
    "points {raw} cannot be negative": "body {raw} nemôžu byť záporné",
    "title is required": "chýba názov",
    "Tick the confirmation box before removing {title}.": "Pred odstránením knihy {title} zaškrtnite potvrdzovacie políčko.",
    "Removed {title} and its quizzes, attempts and points.": "Kniha {title} bola odstránená aj s kvízmi, pokusmi a bodmi.",
    "Sticker updated.": "Nálepka uložená.",
    "Sticker cleared.": "Nálepka odstránená.",
    "a sticker is one emoji, not a sentence": "nálepka je jedno emoji, nie veta",
    "book {id} not found": "kniha {id} sa nenašla",

    # Sticker names
    "lion": "lev", "panda": "panda", "fox": "líška", "frog": "žaba",
    "monkey": "opica", "tiger": "tiger", "koala": "koala", "owl": "sova",
    "turtle": "korytnačka", "unicorn": "jednorožec", "dragon": "drak",
    "octopus": "chobotnica", "whale": "veľryba", "bee": "včela",
    "butterfly": "motýľ", "snail": "slimák", "squirrel": "veverička",
    "hedgehog": "ježko", "sunflower": "slnečnica", "tree": "strom",
    "mushroom": "hríb", "moon": "mesiac", "star": "hviezda", "sun": "slnko",
    "rainbow": "dúha", "snowflake": "snehová vločka", "campfire": "táborák",
    "map": "mapa", "compass": "kompas", "castle": "hrad", "rocket": "raketa",
    "sailboat": "plachetnica", "balloon": "balón", "palette": "paleta",
    "violin": "husle", "apple": "jablko", "cookie": "keksík",
    "teapot": "čajník", "teddy": "medvedík", "books": "knihy",
    "reader's pick": "výber čitateľa",

    # Parent: AR catalog
    "AR catalog": "Katalóg AR",
    "Look a book up": "Vyhľadať knihu",
    "Search the Accelerated Reader catalog for a title. Readback copies the quiz number, book level, interest level and AR point value onto your shelf — the quiz questions are still generated locally and reviewed by you.": "Vyhľadajte titul v katalógu Accelerated Reader. Readback prevezme na vašu poličku číslo kvízu, úroveň knihy, vekovú úroveň a body AR — otázky sa stále vytvárajú u vás a kontrolujete ich vy.",
    "Title, author, or quiz number": "Názov, autor alebo číslo kvízu",
    "The Hunger Games": "Hry o život",
    "Search AR": "Hľadať v AR",
    "Readback asks arbookfind.com directly. Nothing is stored until you add a book, and no quiz content is copied.": "Readback sa pýta priamo stránky arbookfind.com. Kým knihu nepridáte, nič sa neukladá, a obsah kvízov sa nekopíruje.",
    "Results": "Výsledky",
    "(first 20)": "(prvých 20)",
    "Quiz {n}": "Kvíz {n}",
    "On the shelf": "Na poličke",
    "Add to shelf": "Pridať na poličku",
    "No catalog matches for “{query}”. Try the author or a shorter title.": "V katalógu sa pre „{query}“ nič nenašlo. Skúste autora alebo kratší názov.",
    "Pick a book from the search results first.": "Najprv vyberte knihu z výsledkov vyhľadávania.",
    "Could not add that book: {error}": "Knihu sa nepodarilo pridať: {error}",
    "Added {title} (AR quiz {quiz}, {points} pts). Generate a quiz for it from the book list.": "Pridaná kniha {title} (kvíz AR {quiz}, {points} b.). Kvíz vytvoríte v zozname kníh.",
    "an AR catalog entry needs a title": "záznamu z katalógu AR chýba názov",
    "ar_id must be an integer, got {value}": "ar_id musí byť celé číslo, dostali sme {value}",
    "ar_id must be positive, got {value}": "ar_id musí byť kladné, dostali sme {value}",
    "could not reach AR BookFind ({error})": "nepodarilo sa spojiť s AR BookFind ({error})",
    "AR BookFind did not return a form token (the site may have changed)": "AR BookFind nevrátil formulárový token (stránka sa možno zmenila)",
    "AR BookFind refused the teacher session ({error})": "AR BookFind odmietol učiteľský prístup ({error})",
    "AR BookFind search failed ({error})": "vyhľadávanie v AR BookFind zlyhalo ({error})",
    "AR BookFind returned a page Readback could not read (the site may have changed)": "AR BookFind vrátil stránku, ktorú Readback nevie prečítať (stránka sa možno zmenila)",
    "AR BookFind returned a detail page Readback could not read (the site may have changed)": "AR BookFind vrátil detail knihy, ktorý Readback nevie prečítať (stránka sa možno zmenila)",
    "AR BookFind has no book {id} ({status})": "AR BookFind nemá knihu {id} ({status})",
    "could not load book {id} ({error})": "nepodarilo sa načítať knihu {id} ({error})",

    # Parent: goals and reports
    "Goals": "Ciele",
    "Reading goals": "Čitateľské ciele",
    "A goal turns the point total into a finish line. Readers see progress on their shelf and a nudge after each quiz. Leave the box empty to clear a goal.": "Cieľ urobí zo súčtu bodov cieľovú pásku. Dieťa vidí pokrok na svojej poličke a povzbudenie po každom kvíze. Cieľ zrušíte vymazaním poľa.",
    "goal {points}": "cieľ {points}",
    "{name}'s goal progress": "Pokrok k cieľu: {name}",
    "Goal reached. Next milestone {points} {noun}.": "Cieľ splnený. Ďalší míľnik: {points} {noun}.",
    "{points} {noun} to go": "do cieľa chýba: {points} {noun}",
    "Points goal for {name}": "Bodový cieľ: {name}",
    "e.g. 100": "napr. 100",
    "Save goal": "Uložiť cieľ",
    "How the ladder works": "Ako fungujú míľniky",
    "With no personal goal, readers climb the default milestones: {steps} points. A personal goal adds its own 25-point steps and a finish line at the target.": "Bez vlastného cieľa platia predvolené míľniky (v bodoch): {steps}. Vlastný cieľ pridá kroky po 25 bodoch a cieľovú pásku.",
    "No readers yet. Add one from the {link} first.": "Zatiaľ žiadni čitatelia. Najprv niekoho pridajte v časti {link}.",
    "No readers yet. Add one from the {link}.": "Zatiaľ žiadni čitatelia. Pridajte ich v časti {link}.",
    "parent area": "Pre rodičov",
    "Goal cleared.": "Cieľ zrušený.",
    "Goal set to {points} {noun}.": "Cieľ nastavený na {points} {noun}.",
    "goal must be a number, got {value}": "cieľ musí byť číslo, dostali sme {value}",
    "a goal has to be greater than zero": "cieľ musí byť väčší ako nula",
    "Reports": "Prehľady",
    "Five weeks of points, average quiz scores, badge progress and the last few reading events for every reader. Badges are recalculated from history, so a corrected rule never leaves a stale trophy behind.": "Body za päť týždňov, priemerné skóre kvízov, odznaky a posledné čítanie každého dieťaťa. Odznaky sa vždy počítajú z histórie.",
    "{n}% average": "priemer {n} %",
    "{percent}% of the {goal}-point goal": "{percent} % z bodového cieľa {goal}",
    "{points} to go": "chýba: {points}",
    "No goal set yet — {link}.": "Cieľ ešte nie je nastavený — {link}.",
    "add one": "nastaviť",
    "Points by week": "Body po týždňoch",
    "Recent reading": "Posledné čítanie",
    "logged · +{points} pts": "zapísané · +{points} b.",
    "passed": "úspech",
    "try again": "treba zopakovať",
    "No reading events yet.": "Zatiaľ žiadne čítanie.",

    # Parent: quiz review
    "Review quiz": "Kontrola kvízu",
    "· AI draft": "· návrh od AI",
    "Draft": "Koncept",
    "Approved": "Schválený",
    "Rejected": "Zamietnutý",
    "Archived": "Archivovaný",
    "Save keeps the edit on that one question. Approve publishes the whole quiz to every reader's shelf, so read all {n} first.": "Uloženie zmení len jednu otázku. Schválenie zverejní celý kvíz na poličkách všetkých detí, preto si najprv prečítajte všetky otázky (počet: {n}).",
    "Go to the final decision": "Prejsť na rozhodnutie",
    "Not ready to approve": "Zatiaľ sa nedá schváliť",
    "Questions in this draft": "Otázky v tomto koncepte",
    "Final decision": "Rozhodnutie",
    "viewing": "zobrazená",
    "#{n} of {total}": "č. {n} z {total}",
    "Prompt": "Znenie otázky",
    "Choices": "Možnosti",
    "Fill the dot beside the correct answer.": "Označte krúžok pri správnej odpovedi.",
    "(no text yet)": "(zatiaľ bez textu)",
    "Choice {n}": "Možnosť {n}",
    "Choice {n}: {text}": "Možnosť {n}: {text}",
    "is the correct answer": "je správna odpoveď",
    "Readers will see:": "Deti uvidia:",
    "Explanation": "Vysvetlenie",
    "Save question": "Uložiť otázku",
    "Delete question": "Vymazať otázku",
    "Remove question {n} from this quiz? This cannot be undone.": "Odstrániť otázku {n} z kvízu? Toto sa nedá vrátiť.",
    "Yes, delete question {n}": "Áno, vymazať otázku {n}",
    "This quiz has no questions.": "Tento kvíz nemá otázky.",
    "Finish this review": "Dokončenie kontroly",
    "Approving puts the quiz on every reader's shelf. Rejecting keeps it off the shelves and records your note.": "Schválením sa kvíz objaví na poličkách detí. Zamietnutím sa nezobrazí a uloží sa vaša poznámka.",
    "Approve and publish": "Schváliť a zverejniť",
    "Readers can open it as soon as you approve.": "Deti ho môžu otvoriť hneď po schválení.",
    "Reason (optional)": "Dôvod (nepovinné)",
    "What should change?": "Čo treba zmeniť?",
    "Reject quiz": "Zamietnuť kvíz",
    "Back to the parent area": "Späť do rodičovskej časti",
    "Quiz approved. Readers can take it now.": "Kvíz je schválený. Deti ho už môžu vyplniť.",
    "Quiz rejected.": "Kvíz bol zamietnutý.",
    "Question saved.": "Otázka uložená.",
    "Question deleted.": "Otázka vymazaná.",

    # Parent: generation and validation
    "Quiz generation failed: {error}": "Vytvorenie kvízu zlyhalo: {error}",
    "Draft quiz {id} created for {title} with {count} {noun}. Review it before readers can take it.": "Koncept kvízu {id} ku knihe {title} je vytvorený ({count} {noun}). Pred sprístupnením deťom ho skontrolujte.",
    "cannot save an invalid quiz: {problems}": "neplatný kvíz sa nedá uložiť: {problems}",
    "could not reach the LLM endpoint: {error}": "nepodarilo sa spojiť s jazykovým modelom: {error}",
    "LLM endpoint returned HTTP {status}: {body}": "server s modelom vrátil HTTP {status}: {body}",
    "model did not return a usable quiz: {problem} (raw response: {raw})": "model nevrátil použiteľný kvíz: {problem} (pôvodná odpoveď: {raw})",
    "the response was empty": "odpoveď bola prázdna",
    "the response contained no JSON object": "odpoveď neobsahovala objekt JSON",
    "the response was not a JSON object": "odpoveď nebola objekt JSON",
    "the response was not valid JSON ({error})": "odpoveď nebola platný JSON ({error})",
    "the response had no \"questions\" list": "v odpovedi chýbal zoznam \"questions\"",
    "question {n} was not a JSON object": "otázka {n} nebola objekt JSON",
    "question {n} had no prompt text": "otázke {n} chýbalo znenie",
    "question {n} had no choices list": "otázke {n} chýbali možnosti",
    "question {n} had no answer_index": "otázke {n} chýbalo answer_index",
    "question {n} had a non-numeric answer_index": "otázka {n} mala nečíselné answer_index",
    "expected {expected} questions, got {got}": "očakávaný počet otázok: {expected}, dostali sme: {got}",
    "question {n}: prompt is empty": "otázka {n}: chýba znenie",
    "question {n}: choices must be a list of 4 strings": "otázka {n}: možnosti musia byť zoznam 4 textov",
    "question {n}: must have exactly {expected} choices, got {got}": "otázka {n}: počet možností musí byť {expected}, je {got}",
    "question {n}: choice {position} is empty": "otázka {n}: možnosť {position} je prázdna",
    "question {n}: choices must be distinct": "otázka {n}: možnosti sa nesmú opakovať",
    "question {n}: answer_index must be an integer 0-3": "otázka {n}: answer_index musí byť celé číslo 0-3",
    "question {n}: answer_index {value} is outside 0-3": "otázka {n}: answer_index {value} je mimo rozsahu 0-3",
    "quiz has no questions": "kvíz nemá otázky",
    "prompt must not be empty": "znenie otázky nesmie byť prázdne",
    "choices must be a list of four strings": "možnosti musia byť štyri texty",
    "choices must contain exactly {n} entries": "počet možností musí byť presne {n}",
    "choices must all be non-empty": "žiadna možnosť nesmie byť prázdna",
    "choices must be distinct": "možnosti sa nesmú opakovať",
    "answer_index must be an integer between 0 and 3": "answer_index musí byť celé číslo od 0 do 3",
    "answer_index must be between 0 and 3": "answer_index musí byť od 0 do 3",
    "question {id} not found": "otázka {id} sa nenašla",
    "quiz {id} not found": "kvíz {id} sa nenašiel",
    "quiz {id} is not approved": "kvíz {id} nie je schválený",
    "reader {id} not found": "čitateľ {id} sa nenašiel",
    "attempt {id} not found": "pokus {id} sa nenašiel",
    "points for {title} were already earned by this reader": "body za knihu {title} už boli pripísané",
}
