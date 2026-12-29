#!/usr/bin/env python3
"""Build /playlist-names/ (hub + name generator) and /playlist-names/punjabi/.

Manual build, like build_guides.py. Name lists live here; the "names already
in use" evidence is computed from data/playlist_insights.json at build time.
Run: python3 scripts/build_playlist_names.py
"""
import html
import json
import re
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "data" / "playlist_insights.json"
MODIFIED = "2026-12-29"
YEAR = 2026


def floor10(n):
    return n // 10 * 10


def esc(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- name lists
# Each category: (id, label, blurb, [names]). Kept original, short, and
# readable at a glance. No em dashes anywhere.
HUB = [
    ("good", "Good Spotify playlist names", "Safe, clean names that work for almost any mix.", [
        "Songs I Can't Skip", "On Repeat, Again", "Main Character Energy", "Background Noise (Good Kind)",
        "Certified Bangers Only", "No Skips Allowed", "Music for Doing Nothing", "Hold This Thought",
        "Songs That Live Rent Free", "The Good Stuff", "Everything Hits Different", "Soundtrack to My Week",
        "Tracks I'd Defend in Court", "Volume Up", "Ear Candy", "Things I Hum", "Daily Dose",
        "Instant Mood Fix", "The Keepers", "Before It Was Cool",
    ]),
    ("aesthetic", "Aesthetic playlist names", "Soft, lowercase, a little dreamy.", [
        "golden hour", "soft focus", "pastel skies", "film camera summer", "lavender haze days",
        "slow mornings", "cloud watching", "polaroid memories", "sunday light", "velvet evenings",
        "linen and coffee", "faded postcards", "moonlit window", "rose tinted", "dreamcore drive",
        "honey hour", "quiet bloom", "after the rain", "petals & static", "blue hour thoughts",
    ]),
    ("sad", "Sad playlist names", "For crying in the shower, or pretending you're fine.", [
        "Crying in the Uber", "It's Not You, It's Everything", "Sad but Make It Pretty", "Overthinking Hours",
        "Texts I Never Sent", "Healing (Slowly)", "3am Feelings", "Songs to Stare at the Ceiling To",
        "Pillow Soaked", "Missing Someone", "Rainy Window Seat", "Hurts So Good",
        "Not Over It Yet", "The Long Way Home", "Empty Room Echoes", "Grey Skies Club",
        "Heartbreak Hotel Lobby", "Low Battery Heart", "Cried at a Song Again", "Letting Go, Badly",
    ]),
    ("love", "Love and romantic playlist names", "For crushes, couples and slow dances.", [
        "Butterflies", "You, Me and This Song", "Falling Slowly", "Heart Eyes", "Slow Dance in the Kitchen",
        "Love Notes", "Ours", "Two Coffees, One Table", "Holding Hands Energy", "Every Song Is About You",
        "Date Night", "Soft Spot", "Crush Hours", "Stay a Little Longer", "Head Over Heels",
        "Forever Feels Short", "Moonlight Duet", "Lovesick (Happily)", "Sweet Nothings", "Pyaar Wali Playlist",
    ]),
    ("chill", "Chill and lo-fi playlist names", "For studying, working or switching off.", [
        "Low Key, High Vibes", "Do Not Disturb", "Deep Focus Mode", "Lo-fi and Laundry", "Chai and Chill",
        "Study Session Fuel", "Unwind", "Slow Down", "Calm Before Coffee", "Easy Like Sunday",
        "Headphones On, World Off", "Lazy Afternoon", "Breathe Out", "Background for Brainwork",
        "Soft Reset", "Window Seat Daydreams", "Hammock Hours", "Mellow Yellow", "Late Study Nights", "Zone Out",
    ]),
    ("party", "Party playlist names", "Loud, short and easy to shout across a room.", [
        "Turn It Up", "Dance Floor Emergency", "Pregame Playlist", "After Party Only", "Nobody Sits Down",
        "Main Stage Energy", "Bass in Your Face", "Friday Feeling", "Party Starter Pack", "Up All Night",
        "Hands in the Air", "House Party Classics", "Sangeet Night Bangers", "Last Song, Promise",
        "Neighbours Will Complain", "Weekend Mode", "Big Night Out", "Shots and Shuffles",
        "Dance Like Nobody's Watching", "Aux Cord Approved",
    ]),
    ("gym", "Gym and workout playlist names", "For leg day and the last set.", [
        "Beast Mode", "No Pain, No Gain", "One More Rep", "Leg Day Survival", "Sweat It Out",
        "Pre-Workout in Audio Form", "PR Energy", "Lift Heavy", "Cardio Is Hard", "Run It Back",
        "Gym Rat Anthems", "Do Not Stop Now", "Iron Paradise", "Morning Run", "Push Day",
        "Grind Season", "Built Different", "Last Set Fire", "Stronger Than Yesterday", "Desi Beast Mode",
    ]),
    ("roadtrip", "Road trip and drive playlist names", "For long drives and highway dhabas.", [
        "Windows Down", "Highway Hymns", "Are We There Yet", "Long Drive Tunes", "Dhaba Stop",
        "Open Road", "Passenger Princess Picks", "Shotgun Selections", "Night Drive", "Mountain Bound",
        "Goa or Bust", "Miles and Melodies", "Petrol Pump Singalongs", "Sunroof Sessions", "Detour",
        "Road Trip Rotation", "Cruise Control", "Leh Ladakh Loop", "Weekend Getaway", "Into the Hills",
    ]),
    ("night", "Late night playlist names", "For the hours after everyone else has slept.", [
        "Midnight Thoughts", "After Hours", "Can't Sleep Club", "City Lights", "Neon Nights",
        "2am Playlist", "Insomnia Sessions", "Moon Shift", "Dark Mode", "Night Owl Notes",
        "Streetlight Serenade", "Lights Off", "Graveyard Shift", "Starry Ceiling", "Quiet Hours",
        "Late Night Talks", "Velvet Midnight", "Out Past Curfew", "Dreams Loading", "Still Awake",
    ]),
    ("rap", "Hip hop and rap playlist names", "For bars, beats and desi hip hop.", [
        "Bars Only", "Head Nod Hours", "Boom Bap Heaven", "Gully Anthems", "Mic Check",
        "Trap Garden", "808s and Chai", "Verse of the Day", "Cypher Season", "Underground Kings",
        "Rap Daily Dose", "Bass Drop Daily", "Street Poets", "Desi Hip Hop Daily", "Hard Hitters",
        "Flow State", "Spit Fire", "Beats and Rhymes", "Old School Cool", "Next Up Rappers",
    ]),
    ("throwback", "90s and throwback playlist names", "For Indipop, cassettes and old crushes.", [
        "Cassette Era", "90s Kid Forever", "Indipop Nostalgia", "Rewind", "Throwback Thursday",
        "Back When MTV Played Music", "Walkman Memories", "Old Is Gold", "Doordarshan Days",
        "Mixtape Memories", "Y2K Hangover", "Retro Rewind", "Childhood Car Rides", "Antakshari Classics",
        "Before Smartphones", "Burned CD Vibes", "Golden Oldies", "Timeless", "Vintage Feels", "Born in the Wrong Decade",
    ]),
    ("sleep", "Sleep playlist names", "For winding down.", [
        "Lullabies for Adults", "Sleep Mode", "Drift Off", "Counting Sheep", "Goodnight World",
        "Pillow Talk", "Dream Sequence", "Bedtime Stories", "Soft Landing", "Snooze Button",
        "Rain on the Roof", "Lights Out, Mind Off", "Into the Clouds", "Sleepy Sunday", "Deep Sleep",
    ]),
    ("funny", "Funny playlist names", "For friends who judge your music anyway.", [
        "Songs My Mom Would Hate", "Don't Judge Me", "Shower Concert", "Certified Bathroom Singer",
        "I Can't Sing But I Will", "Emotional Damage", "Not a Phase, Mom", "Bops for Flops",
        "Songs to Ignore My Responsibilities To", "Aux Cord Hostage", "Tone Deaf and Proud",
        "Main Character (Supporting Role)", "This Playlist Is a Cry for Help", "Mentally on Vacation",
        "Running on Chai", "Monday Can Wait", "Skip at Your Own Risk", "Overpriced Coffee Music",
        "Office Chair Spins", "Songs I Pretend to Know the Words To",
    ]),
    ("indian", "Indian, Hindi and Bollywood playlist names", "For desi playlists in Hindi and Hinglish.", [
        "Dil Se", "Bollywood Bangers", "Chai Pe Charcha", "Filmi Feels", "Indie Hindi Hits",
        "Desi Beats Daily", "Shaadi Season", "Baarish Aur Chai", "Dil Ki Baatein", "Mehfil",
        "Purani Yaadein", "Masala Mix", "Sukoon", "Rooh Ki Awaaz", "Monsoon Melodies",
        "Ishq Wala Love", "Apna Time", "Bollywood Throwbacks", "Hindi Indie Finds", "Yaariyan",
    ]),
]

# Punjabi page categories. Romanised Punjabi, the way most people type it.
PUNJABI = [
    ("bhangra", "Bhangra and party", "For dhol, dance floors and Lohri nights.", [
        "Bhangra Pao", "Dhol Te Dance", "Nach Punjaban", "Balle Balle Beats", "Giddha Night",
        "Pind Di Party", "Dhol Wajda", "Lohri Di Raat", "Vaisakhi Vibes", "Mittran Di Party",
        "Shava Shava Squad", "Boliyan On Loop", "Floor Tod Bhangra", "Punjabi Party Starter", "Sangeet Bangers",
    ]),
    ("love", "Love and romantic", "For pyaar, ishq and slow songs.", [
        "Ishq Punjabi", "Tere Naal", "Sohneya", "Dil Da Mamla", "Pyaar Wale Gaane",
        "Chann Varga", "Rooh Naal", "Mahiya Ve", "Tu Hi Tu", "Akhiyan Akhiyan",
        "Heer Di Playlist", "Sajna Ve", "Mittran Da Pyaar", "Love Wala Punjabi", "Soft Punjabi Evenings",
    ]),
    ("sad", "Sad and heartbreak", "For dard, judaai and late nights.", [
        "Dard Punjabi", "Tutte Dil Di Playlist", "Judaai", "Yaadan Teriyan", "Kalla Kalla",
        "Ro Ro Ke", "Bewafa Beats", "Sad Punjabi Raatan", "Dil Tutteya", "Hanju",
        "Akhri Gall", "Gham Wale Gaane", "Raatan Lammiyan", "Teri Yaad", "Bin Tere",
    ]),
    ("gym", "Gym and attitude", "For lifting heavy and walking tall.", [
        "Jatt Mode", "Gabru Gym Mix", "Sher Di Taakat", "Attitude Punjabi", "Dand Pel Reps",
        "Desi Muscle", "Pehalwan Power", "Gym Ch Punjabi", "No Velly Days", "Takkar",
        "Kade Nahi Haarde", "Shera Workout", "Sidhe Pange", "Beast Mode Punjabi", "Gabru Grind",
    ]),
    ("drive", "Drive and road trip", "For gaddi, highways and night drives.", [
        "Gaddi Ch Gaane", "Long Drive Punjabi", "Highway Punjabi", "Thar Diaries", "Night Drive Punjabi",
        "Pind Nu Jaandi Sadak", "Dhaba Te Chai", "Windows Down Punjabi", "Yaaran Naal Safar", "GT Road Beats",
        "Chandigarh Cruise", "Manali Via Ropar", "Raatan Di Drive", "Bass Wali Gaddi", "Sunroof Punjabi",
    ]),
    ("hiphop", "Punjabi hip hop and drill", "For bars, beats and Punjabi rap.", [
        "Urban Punjabi", "Desi Drill", "Gully Te Pind", "Punjabi Bars", "Brown Boy Anthems",
        "Bass Te Bol", "Punjabi Trap House", "Mic Te Munda", "Underground Punjab", "Bars Punjabi Ch",
        "Desi Flow", "Gabru Bars", "Hood Te Pind", "Rap Punjabi Daily", "Next Gen Punjabi",
    ]),
    ("oldschool", "Old school Punjabi", "For the classics your parents still play.", [
        "Purane Punjabi Gaane", "Old Is Gold Punjabi", "Akhada Classics", "Tumbi Tunes", "Cassette Wale Din",
        "Retro Punjab", "Bebe Di Pasand", "Lok Geet", "Purani Yaadan", "Vintage Punjab",
        "90s Punjabi Pop", "Classic Kalakaar", "Tappe Te Boliyan", "Mela Memories", "Desi Throwbacks",
    ]),
    ("sufi", "Sufi, folk and soulful", "For rooh, mitti and quiet evenings.", [
        "Rooh Da Sukoon", "Mitti Di Khushboo", "Sufi Punjab", "Rabb Da Naam", "Lok Rang",
        "Darbar Di Shaam", "Saanjh", "Fakiri", "Waris Shah Vibes", "Soulful Punjabi",
        "Dargah Diaries", "Chup Di Awaaz", "Sukoon Sessions", "Folk Di Rooh", "Punjab Di Mitti",
    ]),
    ("wedding", "Wedding, mehndi and sangeet", "For every function from roka to vidaai.", [
        "Shaadi Wala Punjabi", "Mehndi Di Raat", "Jaago Night", "Sangeet Squad", "Doli Songs",
        "Baraat Bangers", "Haldi Te Bhangra", "Roka Ready", "Vatna Vibes", "Shagna Di Raat",
        "Giddha Te Boliyan", "Mama Ji Dance Floor", "Kudi Di Shaadi", "Munde Di Baraat", "Wedding Wale Gaane",
    ]),
    ("funny", "Funny and desi", "For yaar groups who roast each other.", [
        "Velly Playlist", "Bebe Nu Na Dasso", "Yaaran Di Mehfil", "Pange Lene Aa", "Nakhre Wali Playlist",
        "Chill Kar Mittra", "Fukri Sessions", "Bakwaas Beats", "Yaar Velly Ne", "Gallan Hi Gallan",
        "Shaam Di Gossip", "Chai Te Chugliyan", "Ghar Wale Busy Ne", "Lassi Te Lo-fi", "Mummy Ji Approved",
    ]),
]

# Gurmukhi names. Only common, high-confidence words.
GURMUKHI = [
    ("ਪਿਆਰ", "Pyaar", "love"), ("ਦਿਲ", "Dil", "heart"), ("ਇਸ਼ਕ", "Ishq", "deep love"),
    ("ਯਾਰ", "Yaar", "friend"), ("ਰੂਹ", "Rooh", "soul"), ("ਮਿੱਟੀ", "Mitti", "soil, home"),
    ("ਪੰਜਾਬੀ", "Punjabi", "the language"), ("ਸੁਕੂਨ", "Sukoon", "peace"),
]

# Words that make good building blocks, with plain meanings.
GLOSSARY = [
    ("Yaar / Yaaran", "friend, friends"), ("Jatt", "a landowning farming community; common as a pride word in Punjabi pop"),
    ("Gabru", "young man"), ("Pind", "village"),
    ("Mitti", "soil, home"), ("Rooh", "soul"), ("Ishq", "deep love"), ("Chann", "moon, beloved"),
    ("Sohneya", "beautiful one"), ("Akhiyan", "eyes"), ("Nakhra", "attitude, playful tantrums"),
    ("Velly", "idle, jobless (slang)"), ("Gaddi", "car"), ("Dhol", "the big drum"),
    ("Giddha", "women's folk dance"), ("Boliyan", "folk couplets sung at weddings"), ("Saanjh", "dusk"),
]

HINDI = [
    ("romantic", "Romantic and love", "For ishq, pyaar and slow evenings.", [
        "Ishq Wala Love", "Tum Hi Ho Playlist", "Dil Se Dil Tak", "Pyaar Ke Pal", "Mohabbat Mode",
        "Tere Liye", "Rang De Mujhe", "Saath Saath", "Ishqiya Evenings", "Chand Sifarish",
        "Baarish Aur Tum", "Hum Tum Aur Gaane", "Soft Hindi Love", "Pehli Nazar", "Dil Ki Baat",
    ]),
    ("sad", "Sad and heartbreak", "For dard, yaadein and 3am thoughts.", [
        "Dard Bhare Gaane", "Toota Dil", "Yaadein", "Raat Ke Teen Baje", "Akela Hoon Main",
        "Khamoshi", "Adhoori Baatein", "Bewafa Playlist", "Aansu Aur Gaane", "Dil Ka Haal",
        "Judaai", "Kuch Toh Hai", "Sad Hindi Nights", "Bheegi Palkein", "Woh Purane Din",
    ]),
    ("bollywood", "Bollywood party", "For sangeet, house parties and the drive back.", [
        "Bollywood Bangers", "Nachle Bhai", "Desi Dance Floor", "Sangeet Night", "Baraat Ready",
        "Filmy Party", "Item Number Hits", "Dance Pe Chance", "Shaadi Season", "Bollywood Throwbacks",
        "Full Volume Desi", "Dhinchak Mode", "Party Abhi Baaki Hai", "Thumka Time", "Bollywood Gym Pump",
    ]),
    ("chill", "Chill and indie", "For chai, rain and slow Sundays.", [
        "Chai Aur Gaane", "Baarish Wale Gaane", "Sukoon", "Itminaan", "Hindi Indie Chill",
        "Lofi Hindi Nights", "Shaam Ki Chai", "Aaram Se", "Dhoop Chaon", "Sunday Sukoon",
        "Balcony Sessions", "Hindi Acoustic", "Khidki Ke Paas", "Thehraav", "Halki Phulki",
    ]),
    ("drive", "Road trip and drive", "For highways, chai stops and windows down.", [
        "Safar", "Lambi Drive", "Road Trip Desi", "Highway Pe Gaane", "Musafir",
        "Raste Aur Gaane", "Chalte Chalte", "Gaadi Mein Gaane", "Manali Wali Drive", "Pahadon Ki Taraf",
        "Dhaba Stop", "Window Seat", "Raat Ka Safar", "Goa Road Trip", "Yaari Wali Drive",
    ]),
    ("retro", "Old Hindi songs and retro", "For Kishore, Lata, Rafi and family car rides.", [
        "Purane Gaane", "Golden Era Hindi", "Kishore Da Forever", "Radio Ke Din", "Vividh Bharati Vibes",
        "Mummy Papa Ke Gaane", "Black and White Hits", "Evergreen Hindi", "Rafi Saab Classics", "Old Is Gold",
        "Retro Bollywood", "Doordarshan Days", "Cassette Wale Gaane", "Purani Jeans", "Sunday Morning Classics",
    ]),
    ("friends", "Friends and yaari", "For the group chat, college and reunions.", [
        "Yaari Dosti", "Dost Aur Gaane", "College Ke Din", "Hostel Nights", "Squad Desi",
        "Bhai Log", "Yaaron Ki Playlist", "Canteen Wale Gaane", "Dil Chahta Hai Vibes", "Gang Ka Gaana",
    ]),
    ("devotional", "Devotional and Sufi", "For mornings, Sufi nights and calm.", [
        "Sufi Raatein", "Bhakti Subah", "Rooh Ka Sukoon", "Qawwali Nights", "Kun Faya Kun Mood",
        "Subah Ki Prarthana", "Sufi Soul", "Ibaadat", "Mann Ki Shanti", "Dargah Nights",
    ]),
]

HINDI_GLOSSARY = [
    ("Sukoon", "peace, calm"), ("Safar", "journey"), ("Yaadein", "memories"), ("Ishq", "love"),
    ("Dard", "pain"), ("Musafir", "traveller"), ("Thehraav", "stillness"), ("Itminaan", "ease, contentment"),
    ("Rooh", "soul"), ("Khamoshi", "silence"), ("Shaam", "evening"), ("Baarish", "rain"),
]

PUNJABI_PATTERNS = [
    ("Mood + Punjabi", "Sad Punjabi Raatan, Soft Punjabi Evenings"),
    ("Moment + Punjabi", "Long Drive Punjabi, Shaadi Wala Punjabi"),
    ("Punjabi word + English word", "Jatt Mode, Gabru Grind, Thar Diaries"),
    ("A line people sing along to", "Tere Naal, Mahiya Ve, Balle Balle Beats"),
    ("Year or season", f"Punjabi Hits {YEAR}, Lohri Di Raat"),
]


# ---------------------------------------------------------------- data
def taken_names():
    """Count how often generic desi/Punjabi names repeat, from our playlist data."""
    try:
        d = json.loads(SRC.read_text())
    except Exception:
        return None
    pl = d.get("playlists") or []
    norm = lambda n: re.sub(r"[^a-z ]", "", re.sub(r"[-_/&+]", " ", n.lower())).split()
    generic = Counter()
    generic_followers = []
    pun = []
    for p in pl:
        n = (p.get("name") or "").strip()
        f = p.get("followers") or 0
        words = norm(n)
        key = " ".join(sorted(set(words)))
        if key in ("desi indie", "indie punjabi"):
            generic[key] += 1
            generic_followers.append(f)
        if re.search(r"punjab", n, re.I) and len(n) <= 40:
            pun.append((f, n))
    pun.sort(key=lambda x: -x[0])
    under10_all = sum(1 for p in pl if (p.get("followers") or 0) < 10)
    return {
        "all_under10_pct": round(100 * under10_all / max(len(pl), 1)),
        "generic_under10_pct": round(100 * sum(1 for f in generic_followers if f < 10) / max(len(generic_followers), 1)),
        "desi_indie": generic["desi indie"],
        "indie_punjabi": generic["indie punjabi"],
        "generic_under10": sum(1 for f in generic_followers if f < 10),
        "generic_total": len(generic_followers),
        "top_pun": [x for x in pun if x[0] >= 100][:4],
        "total": len(pl),
    }


# ---------------------------------------------------------------- shell
def head(title, desc, path, og_title, ld):
    url = f"https://indiemusicindia.com{path}"
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-R7EYMGZEJZ"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-R7EYMGZEJZ');</script>
  <meta charset="UTF-8" /><meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <link rel="canonical" href="{url}" />
  <meta property="og:title" content="{esc(og_title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:type" content="article" />
  <meta property="og:image" content="https://indiemusicindia.com/og-image.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(og_title)}" />
  <meta name="twitter:description" content="{esc(desc)}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>{CSS}</style>{MNAV_CSS}
  <link rel="stylesheet" href="/assets/poppy.css?v=20261001">
{ld}
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
</head>
<body>
<button class="mnav-burger" aria-label="Menu" aria-expanded="false" onclick="var o=document.body.classList.toggle('mnav-open');this.setAttribute('aria-expanded',o)"><span></span><span></span><span></span></button>
<header><div class="logo"><a href="/">◉ Indie Music India</a><span style="display:block;font-weight:400;font-size:11px;letter-spacing:0;color:var(--muted);margin-top:2px;">Free tools &amp; data for India's independent music scene</span></div></header>
<nav class="js-primnav">
  <a class="tab" href="/">Home</a>
  <a class="tab" href="/programme/">Programme</a>
  <a class="tab" href="/about/">About</a>
  <a class="tab" href="/radar.html">Radar</a>
  <a class="tab" href="/artists/">Featured Artists</a>
  <a class="tab" href="/reviewers/">Reviewers</a>
  <a class="tab" href="/industry/">Industry</a>
  <a class="tab" href="/resources/">Resources</a>
  <a class="tab" href="/answers/">Answers</a>
  <a class="tab" href="/tools/royalty-calculator/">Calculator</a>
</nav>
<div class="page">
"""


FOOT = """</div>
<footer>
  <div class="footer-logo">◉ Indie Music India</div>
  <div class="footer-links">
    <a href="/">Home</a><a href="/programme/">Programme</a><a href="/about/">About</a>
    <a href="/radar.html">Radar</a><a href="/reviewers/">Reviewers</a><a href="/industry/">Industry</a>
    <a href="/resources/">Resources</a><a href="/answers/">Answers</a>
  </div>
  <div>Built by Siby John and Karishma Changroth · Free to read</div>
<div class="footer-copy" style="font-size:12px;opacity:.75;margin-top:6px">&copy; 2026 Indie Music India. All rights reserved. <a href="/terms/">Terms</a> &middot; <a href="/privacy/">Privacy</a></div>
</footer>
<script>document.addEventListener('click',function(e){var a=e.target.closest('nav.js-primnav a');if(a)document.body.classList.remove('mnav-open');});document.addEventListener('keydown',function(e){if(e.key==='Escape')document.body.classList.remove('mnav-open');});</script>
<script>
// Tap a name to copy it.
document.addEventListener('click',function(e){
  var b=e.target.closest('.pn-name');if(!b)return;
  var t=b.getAttribute('data-n');
  function done(){b.classList.add('copied');setTimeout(function(){b.classList.remove('copied')},1100);}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done,done);}else{done();}
});
</script>
  <script src="/assets/analytics.js" defer></script>
  <script src="/assets/nav.js?v=20261030" defer></script>
  <script src="/assets/player.js?v=20261026" defer></script>
</body>
</html>
"""

CSS = """*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d0d0f;--surface:#141418;--surface2:#1c1c24;--border:#242430;--accent:#e94560;--text:#e8e8f0;--muted:#6b6b85}
body{font-family:'Inter',-apple-system,sans-serif;background:var(--bg);color:var(--text);line-height:1.7;overflow-x:hidden}
a{color:inherit;text-decoration:none}
header{display:flex;align-items:center;padding:0 32px;height:52px;background:rgba(13,13,15,.96);border-bottom:1px solid var(--border);position:sticky;top:0;z-index:100}
.logo{font-size:15px;font-weight:700}
nav{display:flex;padding:0 24px;background:var(--surface);border-bottom:1px solid var(--border);overflow-x:auto;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
.tab{color:#999;font:13px/1 'Inter',sans-serif;padding:0 16px;height:44px;display:flex;align-items:center;white-space:nowrap;flex-shrink:0;font-weight:500;border-bottom:2px solid transparent}
.page{max-width:760px;margin:0 auto;padding:34px 32px 90px}
.crumb{font-size:12px;color:var(--muted);margin-bottom:18px}
.crumb a{color:var(--muted)} .crumb a:hover{color:var(--text)}
.g-eyebrow{font-size:12px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:var(--pink-text)}
h1{font-size:clamp(26px,4.5vw,40px);font-weight:800;letter-spacing:-1px;line-height:1.14;margin:12px 0 0}
.g-lead{font-size:17px;color:#574C63;margin-top:16px}
.tldr{border:1px solid var(--border);border-left:3px solid var(--accent);border-radius:12px;padding:18px 20px;margin:26px 0;background:var(--surface)}
.tldr b{color:var(--text)} .tldr p{font-size:15px;color:#574C63;margin-top:4px}
article h2{font-size:22px;font-weight:800;letter-spacing:-.3px;margin:38px 0 8px;scroll-margin-top:70px}
article h3{font-size:17px;font-weight:800;margin:20px 0 6px}
article p{font-size:16px;color:#574C63;margin-bottom:14px}
article a{color:var(--pink-text);font-weight:600}
article ul,article ol{margin:0 0 14px 20px;color:#574C63;font-size:16px} article li{margin-bottom:6px}
.pn-toc{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 4px}
.pn-toc a{display:inline-flex;align-items:center;min-height:40px;font-size:13px;font-weight:600;padding:6px 14px;border:1px solid var(--border);border-radius:999px;background:var(--surface);color:var(--text)}
.pn-blurb{font-size:14px!important;color:var(--muted)!important;margin-bottom:10px!important}
ul.pn-list{list-style:none;margin:0 0 8px;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,210px),1fr));gap:8px}
ul.pn-list li{margin:0}
.pn-name{display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;min-height:44px;text-align:left;font:600 14px/1.3 'Inter',sans-serif;color:var(--text);background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:9px 12px;cursor:pointer}
.pn-name::after{content:"copy";font-size:11px;font-weight:600;color:var(--muted);flex-shrink:0}
.pn-name.copied::after{content:"copied ✓";color:var(--pink-text)}
.pn-name small{display:block;font-weight:500;font-size:12px;color:var(--muted)}
.pn-gen{border:1px solid var(--border);border-radius:16px;padding:20px;margin:26px 0;background:var(--surface)}
.pn-gen h2{margin:0 0 4px!important}
.pn-chips{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.pn-chip{font:600 13px/1 'Inter',sans-serif;padding:10px 14px;border-radius:999px;border:1px solid var(--border);background:var(--bg);color:var(--text);cursor:pointer;min-height:40px}
.pn-chip[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:#fff}
.pn-shuffle{display:inline-block;margin-top:12px;background:var(--accent);color:#fff;font:700 14px/1 'Inter',sans-serif;padding:13px 20px;border-radius:10px;border:0;cursor:pointer;min-height:44px}
.pn-table{width:100%;border-collapse:collapse;font-size:15px;margin:8px 0 14px}
.pn-table td,.pn-table th{padding:9px 12px;border-top:1px solid rgba(36,27,46,.12);text-align:left;vertical-align:top;color:#574C63}
.pn-table th{font-weight:800;color:var(--text);border-top:0;border-bottom:2px solid var(--border)}
.g-softcta{margin-top:38px;font-size:14px;color:var(--muted);line-height:1.65;border-left:3px solid var(--accent);padding:2px 0 2px 15px}.g-softcta a{color:var(--pink-text);font-weight:600}
.g-updated{font-size:12px;color:var(--muted);margin-top:30px}
footer{display:flex;flex-direction:column;gap:12px;padding:26px 32px;border-top:1px solid var(--border);font-size:12px;color:var(--muted)}
.footer-logo{font-weight:800;font-size:13px}.footer-links{display:flex;gap:16px;flex-wrap:wrap}
@media(max-width:640px){.page{padding:24px 16px 64px}header,nav{padding-left:16px;padding-right:16px}.pn-gen{padding:16px}}"""

MNAV_CSS = """<style id="mnav-css">.mnav-burger{display:none;flex-direction:column;justify-content:center;gap:5px;width:44px;height:44px;background:rgba(19,19,26,.72);border:1px solid var(--border);border-radius:11px;cursor:pointer;padding:0 11px}
.mnav-burger span{display:block;height:2px;width:22px;background:var(--text);border-radius:2px}
@media(max-width:640px){.mnav-burger{display:flex;position:fixed;top:9px;right:14px;z-index:300}
nav.js-primnav{position:fixed!important;inset:0!important;height:100dvh!important;width:100%!important;flex-direction:column!important;justify-content:center!important;align-items:center!important;gap:4px!important;background:rgba(10,10,15,.98)!important;transform:translateX(100%);transition:transform .34s;z-index:290!important;border:0!important}
body.mnav-open nav.js-primnav{transform:translateX(0)!important}
nav.js-primnav a{font-size:22px!important;font-weight:700!important;padding:14px 30px!important;height:auto!important;border:0!important}}</style>"""

BYLINE = ('<div style="font-size:13px;color:var(--muted);margin-top:14px">By <a href="/about/" style="color:var(--pink-text);font-weight:600">Siby John</a>, '
          'ex-YouTube India music marketing, who tracks Indian indie Spotify playlists for this site for this site. Updated 11 December 2026.</div>')


def ld_block(headline, desc, path, crumbs, faqs):
    url = f"https://indiemusicindia.com{path}"
    art = {"@context": "https://schema.org", "@type": "Article", "headline": headline, "description": desc,
           "image": "https://indiemusicindia.com/og-image.png", "datePublished": MODIFIED, "dateModified": MODIFIED,
           "author": {"@type": "Person", "name": "Siby John", "url": "https://indiemusicindia.com/about/",
                      "sameAs": ["https://linkedin.com/in/sibyjohn"]},
           "publisher": {"@type": "Organization", "name": "Indie Music India",
                         "logo": {"@type": "ImageObject", "url": "https://indiemusicindia.com/logo.png", "width": 512, "height": 512}},
           "mainEntityOfPage": url}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": f"https://indiemusicindia.com{p}"}
        for i, (n, p) in enumerate(crumbs)]}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
        for q, a in faqs]}
    dump = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    return "\n".join(f'  <script type="application/ld+json">{dump(o)}</script>' for o in (art, bc, fq))


def name_list(names, sub=None):
    items = []
    for i, n in enumerate(names):
        extra = f"<small>{esc(sub[i])}</small>" if sub else ""
        items.append(f'<li><button type="button" class="pn-name" data-n="{esc(n)}"><span>{esc(n)}{extra}</span></button></li>')
    return '<ul class="pn-list">' + "".join(items) + "</ul>"


def faq_html(faqs):
    return "\n".join(f"<h3>{esc(q)}</h3>\n<p>{a}</p>" for q, a in faqs)


# ---------------------------------------------------------------- hub page
def build_hub(stats):
    n_hub = sum(len(c[3]) for c in HUB)
    n_hub = floor10(n_hub)
    title = f"Playlist Names: {n_hub}+ Good Spotify Playlist Ideas, Desi to Aesthetic ({YEAR})"
    og = "Playlist names: ideas for every mood, and how to name a playlist"
    desc = (f"{n_hub}+ playlist names for Spotify by mood: aesthetic, sad, love, chill, party, gym, desi. "
            "Tap to copy, use the generator, and learn how to name a playlist.")
    path = "/playlist-names/"
    faqs = [
        ("What are some good playlist names?",
         "Good playlist names say the mood or moment in a few words: Windows Down, Songs I Can't Skip, 3am Feelings, "
         "Chai and Chill. Short names read fully in the app, and a mood word makes the playlist easy to pick out later."),
        ("How do you name a playlist?",
         "Start with when you will play it (a drive, the gym, a bad day), add one mood or genre word, and keep it short. "
         "If the playlist is public and you want strangers to find it, use the words they would search, like Punjabi Sad Songs "
         f"or Hindi Indie {YEAR}, instead of an inside joke."),
        ("How do I change a playlist name on Spotify?",
         "On your phone, open the playlist, tap the three dots, choose Edit, tap the name and type the new one, then save. "
         "On desktop or the web player, click the playlist name at the top (or right-click it and choose Edit details), type, and save. "
         "You can only rename playlists you created."),
        ("Should I use emojis in a playlist name?",
         "One emoji can add personality to a private playlist. For a public playlist you want found, keep the words first and "
         "emojis few, since people search with words."),
        ("Do playlist names help a playlist get found on Spotify?",
         "Yes. Spotify search matches the playlist name, so a public playlist called Punjabi Romantic Hits can show up for that search, "
         "while one called vibes probably will not."),
        ("Where can I find Punjabi playlist names?",
         'We have a separate list of <a href="/playlist-names/punjabi/">Punjabi playlist names</a>, '
         "sorted by vibe, with Gurmukhi options and the meaning of each word."),
    ]
    crumbs = [("Home", "/"), ("Playlists", "/playlists/"), ("Playlist names", path)]
    ld = ld_block(og, desc, path, crumbs, faqs)

    gen_data = {cid: names for cid, _, _, names in HUB}
    gen_data["punjabi"] = [n for c in PUNJABI for n in c[3]]
    labels = [(cid, lab.replace(" playlist names", "").replace("Good Spotify", "Any mood")
               .replace("Indian, Hindi and Bollywood", "Desi")) for cid, lab, _, _ in HUB]
    labels.insert(len(labels) - 1, ("punjabi", "Punjabi"))
    chips = "".join(
        f'<button type="button" class="pn-chip" data-c="{cid}" aria-pressed="{"true" if i == 0 else "false"}">{esc(lab)}</button>'
        for i, (cid, lab) in enumerate(labels))

    toc = "".join(f'<a href="#{cid}">{esc(lab.replace(" playlist names", "").replace("Good Spotify", "Any mood"))}</a>' for cid, lab, _, _ in HUB)
    toc += '<a href="/playlist-names/hindi/">Hindi →</a><a href="/playlist-names/punjabi/">Punjabi →</a>'

    sections = []
    for cid, lab, blurb, names in HUB:
        s = f'<h2 id="{cid}">{esc(lab)}</h2>\n<p class="pn-blurb">{esc(blurb)}</p>\n{name_list(names)}'
        if cid == "indian":
            s += ('\n<p>Want Punjabi names? There is a whole page of '
                  '<a href="/playlist-names/punjabi/">Punjabi playlist names</a>, from bhangra to sad songs to wedding playlists, and one of '
                  '<a href="/playlist-names/hindi/">Hindi playlist names</a> for Bollywood, romantic and retro mixes.</p>')
        sections.append(s)

    evidence = ""
    if stats:
        evidence = (
            f"<p>Among the Indian indie playlists we track on Spotify, <em>Desi Indie</em> and <em>Indie Punjabi</em> are two of the most repeated names, and "
            f"{stats['generic_under10_pct']}% of those have fewer than 10 followers, against {stats['all_under10_pct']}% across every playlist we track. "
            "A generic name is one more copy in a long list. Many of the playlists with real audiences say exactly what is inside, like "
            "<em>Punjabi Romantic Hits</em> or <em>Hindi Indie | New Music Every Week</em>.</p>")

    body = f"""  <div class="crumb"><a href="/">Home</a> › <a href="/playlists/">Playlists</a> › Playlist names</div>
  <div class="g-eyebrow">Ideas · Playlists</div>
  <h1>Playlist names: {n_hub}+ ideas, and how to name a playlist</h1>
  <p class="g-lead">Names for every mood, tap any one to copy it. Below the lists: how to name a playlist so it fits, and so people can find it.</p>
  {BYLINE}
  <div class="pn-gen" id="generator">
    <h2 style="font-size:20px;font-weight:800">Playlist name generator</h2>
    <p class="pn-blurb" style="font-size:14px;color:var(--muted)">Tap shuffle until one fits, tap a name to copy it.</p>
    <div id="pn-out" aria-live="polite"></div>
    <button type="button" class="pn-shuffle" id="pn-go">Shuffle names ↻</button>
    <p class="pn-blurb" style="font-size:13px;font-weight:700;color:var(--text);margin:18px 0 0!important">Change the mood</p>
    <div class="pn-chips" role="group" aria-label="Mood">{chips}</div>
  </div>
  <div class="pn-toc">{toc}</div>
  <article>
{chr(10).join(sections)}
<h2 id="how-to-name">How to name a playlist</h2>
<p>A good name tells you, in a second, when to press play. Five rules that work for almost any playlist:</p>
<ol>
<li><b>Name the moment, not the songs.</b> <em>Windows Down</em> beats <em>Mix 4</em>. You will remember when it fits.</li>
<li><b>Add one mood or genre word.</b> Sad, chill, bhangra, lo-fi. It sorts your library for you.</li>
<li><b>Keep it short.</b> Long names get cut off in lists and on the lock screen. Two to four words is the sweet spot.</li>
<li><b>Go easy on emojis.</b> One is personality. Five is hard to read and impossible to search.</li>
<li><b>Public playlist? Use search words.</b> If you want strangers to find it, put what they would type into the name: the language, the genre, the year.</li>
</ol>
<h2 id="names-that-get-found">Playlist names that get found</h2>
<p>For a private playlist, be as weird as you like. For a public one, the name is how Spotify search finds you. Pattern that works: <b>language or genre + mood or moment + optional year</b>, like <em>Punjabi Sad Songs</em>, <em>Hindi Indie {YEAR}</em> or <em>Lo-fi for Late Night Study</em>.</p>
{evidence}
<p>If you make music, the same logic applies the other way round: the playlists worth pitching to are the ones with names that match what listeners search. We keep a list of <a href="/playlists/">Indian indie playlists with 1,000+ followers</a> you can pitch, sorted by language.</p>
<h2 id="change-name-spotify">How to change a playlist name on Spotify</h2>
<h3>On your phone (Android or iPhone)</h3>
<ol><li>Open the playlist in Your Library.</li><li>Tap the three dots (⋯).</li><li>Tap <b>Edit</b>, then tap the name.</li><li>Type the new name and tap <b>Save</b>.</li></ol>
<h3>On desktop or the web player</h3>
<ol><li>Open the playlist.</li><li>Click its name at the top, or right-click the playlist and pick <b>Edit details</b>.</li><li>Type the new name and click <b>Save</b>.</li></ol>
<p>You can only rename playlists you made. Spotify's own playlists, like Daily Mix, can't be renamed. Menu labels shift a little between app versions, but the three-dots menu is always where to start.</p>
<h2 id="faq">Questions people ask</h2>
{faq_html(faqs)}
  </article>
  <div class="g-softcta">Made a playlist of Indian indie? Pitch it, or find curators for your own music, through <a href="/playlists/">our playlist list</a> and the guide to <a href="/guides/submit-music-spotify-playlists-india/">submitting music to Spotify playlists</a>.</div>
  <div class="g-updated">Last updated {MODIFIED}. Free to read. Part of <a href="/playlists/" style="color:var(--pink-text)">Playlists</a> by Indie Music India.</div>
<script>
(function(){{
  var D={json.dumps(gen_data, ensure_ascii=False)};
  var cur='good', out=document.getElementById('pn-out');
  function esc(s){{return s.replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
  function draw(){{
    var a=D[cur].slice(), pick=[];
    while(pick.length<6&&a.length){{pick.push(a.splice(Math.floor(Math.random()*a.length),1)[0]);}}
    out.innerHTML='<ul class="pn-list">'+pick.map(function(n){{return '<li><button type="button" class="pn-name" data-n="'+esc(n)+'"><span>'+esc(n)+'</span></button></li>'}}).join('')+'</ul>';
  }}
  document.querySelectorAll('.pn-chip').forEach(function(b){{
    b.addEventListener('click',function(){{
      document.querySelectorAll('.pn-chip').forEach(function(x){{x.setAttribute('aria-pressed','false')}});
      b.setAttribute('aria-pressed','true'); cur=b.getAttribute('data-c'); draw();
      var r=out.getBoundingClientRect(); if(r.top<60||r.top>innerHeight-120){{out.scrollIntoView({{behavior:'smooth',block:'center'}});}}
    }});
  }});
  document.getElementById('pn-go').addEventListener('click',draw);
  draw();
}})();
</script>
"""
    return head(title, desc, path, og, ld) + body + FOOT


# ---------------------------------------------------------------- punjabi page
def build_punjabi(stats):
    n = floor10(sum(len(c[3]) for c in PUNJABI) + len(GURMUKHI))
    title = f"Punjabi Playlist Names: {n}+ Ideas for Spotify ({YEAR})"
    og = "Punjabi playlist names: ideas for every vibe"
    desc = (f"{n}+ Punjabi playlist names: bhangra, love, sad, gym, drive, wedding and Sufi, "
            "plus Gurmukhi names and word meanings. Tap any name to copy it.")
    path = "/playlist-names/punjabi/"
    faqs = [
        ("What are good Punjabi playlist names?",
         "Short ones that mix a Punjabi word with a mood or moment: Gabru Grind for the gym, Gaddi Ch Gaane for drives, "
         "Dard Punjabi for heartbreak, Mehndi Di Raat for weddings. They are easy to read and easy to find again in your library."),
        ("Can I write a Spotify playlist name in Gurmukhi?",
         "Yes. Spotify shows Gurmukhi names fine, for example ਦਿਲ (Dil) or ਰੂਹ (Rooh). If the playlist is public, consider adding "
         "the romanised word too, because most people search Spotify in English letters."),
        ("What is a good Punjabi name for a sad playlist?",
         "Try Dard Punjabi, Tutte Dil Di Playlist, Yaadan Teriyan, Raatan Lammiyan or Hanju (tears)."),
        ("What should I name a Punjabi gym playlist?",
         "Gabru Grind, Jatt Mode, Sher Di Taakat, Kade Nahi Haarde (never lose) or Beast Mode Punjabi."),
        ("What is a good name for a Punjabi wedding playlist?",
         "Name it for the function: Mehndi Di Raat, Jaago Night, Sangeet Squad, Baraat Bangers or Doli Songs for the vidaai."),
        ("How do I make my Punjabi playlist show up in Spotify search?",
         "Put the words people search into the name: Punjabi, plus a mood or genre, plus a year if it is a hits list. "
         "Punjabi Romantic Hits will be found; a name made only of emojis will not."),
    ]
    crumbs = [("Home", "/"), ("Playlists", "/playlists/"), ("Playlist names", "/playlist-names/"), ("Punjabi", path)]
    ld = ld_block(og, desc, path, crumbs, faqs)

    toc = "".join(f'<a href="#{cid}">{esc(lab)}</a>' for cid, lab, _, _ in PUNJABI)
    toc += '<a href="#gurmukhi">Gurmukhi</a><a href="#words">Word meanings</a>'
    sections = [f'<h2 id="{cid}">{esc(lab)} playlist names</h2>\n<p class="pn-blurb">{esc(blurb)}</p>\n{name_list(names)}'
                for cid, lab, blurb, names in PUNJABI]
    gm = name_list([g for g, _, _ in GURMUKHI], [f"{r}, {m}" for _, r, m in GURMUKHI])
    gloss = "".join(f"<tr><td><b>{esc(w)}</b></td><td>{esc(m)}</td></tr>" for w, m in GLOSSARY)
    pats = "".join(f"<tr><td><b>{esc(p)}</b></td><td>{esc(e)}</td></tr>" for p, e in PUNJABI_PATTERNS)

    evidence = ""
    if stats:
        f, nm = stats["top_pun"][0]
        evidence = (
            f"<p>Among the Indian indie playlists we track on Spotify, <em>Desi Indie</em> or <em>Indie Punjabi</em> "
            f"(in some spelling) is one of the most repeated names, and {stats['generic_under10_pct']}% of those have fewer than 10 followers, "
            f"against {stats['all_under10_pct']}% across all of them. The biggest Punjabi playlist in our data says exactly what is inside: "
            f"<em>{esc(nm)}</em>, with {f:,} followers.</p>")

    body = f"""  <div class="crumb"><a href="/">Home</a> › <a href="/playlists/">Playlists</a> › <a href="/playlist-names/">Playlist names</a> › Punjabi</div>
  <div class="g-eyebrow">Ideas · Punjabi playlists</div>
  <h1>Punjabi playlist names: {n}+ ideas for every vibe</h1>
  <p class="g-lead">Bhangra, love, sad, gym, drive, desi hip hop, Sufi and wedding names, written the way people actually type Punjabi. Tap any name to copy it.</p>
  {BYLINE}
  <div class="tldr"><b>Quick pick</b><p>Gym: <em>Gabru Grind</em>. Drive: <em>Gaddi Ch Gaane</em>. Love: <em>Tere Naal</em>. Sad: <em>Dard Punjabi</em>. Party: <em>Bhangra Pao</em>. Wedding: <em>Mehndi Di Raat</em>. Want more moods in English? See the full list of <a href="/playlist-names/" style="color:var(--pink-text);font-weight:600">playlist names</a>.</p></div>
  <div class="pn-toc">{toc}</div>
  <article>
{chr(10).join(sections)}
<h2 id="gurmukhi">Punjabi playlist names in Gurmukhi</h2>
<p class="pn-blurb">One-word names in Gurmukhi script look great on a cover. Romanised spelling and meaning underneath.</p>
{gm}
<h2 id="words">Punjabi words that make good playlist names</h2>
<p>Mix any of these with a mood or an English word and you have a name.</p>
<div style="overflow-x:auto"><table class="pn-table"><thead><tr><th>Word</th><th>Meaning</th></tr></thead><tbody>{gloss}</tbody></table></div>
<h2 id="patterns">How to make your own Punjabi playlist name</h2>
<div style="overflow-x:auto"><table class="pn-table"><thead><tr><th>Pattern</th><th>Examples</th></tr></thead><tbody>{pats}</tbody></table></div>
<h2 id="get-found">Want people to find your Punjabi playlist?</h2>
<p>For a public playlist, the name is what Spotify search reads. Put <b>Punjabi</b> in it, plus the mood or genre, plus the year if it is a hits list.</p>
{evidence}
<p>Making Punjabi music yourself? See which <a href="/playlists/punjabi/">Punjabi indie playlists on Spotify</a> are worth pitching, and how to <a href="/guides/how-to-release-and-promote-punjabi-music-india/">release and promote Punjabi music</a>.</p>
<h2 id="faq">Questions people ask</h2>
{faq_html(faqs)}
  </article>
  <div class="g-softcta">More ideas in English, Hindi and Hinglish, plus a name generator: <a href="/playlist-names/">playlist names for every mood</a>.</div>
  <div class="g-updated">Last updated {MODIFIED}. Free to read. Part of <a href="/playlists/" style="color:var(--pink-text)">Playlists</a> by Indie Music India.</div>
"""
    return head(title, desc, path, og, ld) + body + FOOT


# ---------------------------------------------------------------- hindi page
def build_hindi(stats):
    n = floor10(sum(len(c[3]) for c in HINDI))
    title = f"Hindi Playlist Names: {n}+ Bollywood & Desi Ideas for Spotify ({YEAR})"
    og = "Hindi playlist names: Bollywood and desi ideas for every mood"
    desc = (f"{n}+ Hindi playlist names for Spotify: romantic, sad, Bollywood party, chill, road trip, retro and Sufi, "
            "plus Hindi words that make good names. Tap any name to copy it.")
    path = "/playlist-names/hindi/"
    faqs = [
        ("What are good Hindi playlist names?",
         "Short names that pair a Hindi word with a mood or moment: Chai Aur Gaane for slow evenings, Safar for drives, "
         "Dard Bhare Gaane for heartbreak, Bollywood Bangers for parties. They are easy to read and easy to find again."),
        ("What is a good name for a Bollywood playlist?",
         "Name it for the moment: Bollywood Bangers or Party Abhi Baaki Hai for parties, Sangeet Night for weddings, "
         "Bollywood Throwbacks or Purane Gaane for older songs."),
        ("What should I name a sad Hindi playlist?",
         "Try Dard Bhare Gaane, Toota Dil, Yaadein, Raat Ke Teen Baje or Adhoori Baatein."),
        ("What is a good name for an old Hindi songs playlist?",
         "Purane Gaane, Golden Era Hindi, Kishore Da Forever, Radio Ke Din or Mummy Papa Ke Gaane."),
        ("Can I write a Spotify playlist name in Devanagari?",
         "Yes, Spotify shows Devanagari names fine, for example सुकून (Sukoon). For a public playlist, add the romanised word too, "
         "because most people search Spotify in English letters."),
        ("How do I make my Hindi playlist show up in Spotify search?",
         "Put the words people search into the name: Hindi or Bollywood, plus a mood, plus a year if it is a hits list. "
         "Hindi Romantic Hits will be found; a name made only of emojis will not."),
    ]
    crumbs = [("Home", "/"), ("Playlists", "/playlists/"), ("Playlist names", "/playlist-names/"), ("Hindi", path)]
    ld = ld_block(og, desc, path, crumbs, faqs)
    toc = "".join(f'<a href="#{cid}">{esc(lab)}</a>' for cid, lab, _, _ in HINDI) + '<a href="#words">Word meanings</a>'
    sections = [f'<h2 id="{cid}">{esc(lab)} Hindi playlist names</h2>\n<p class="pn-blurb">{esc(blurb)}</p>\n{name_list(names)}'
                for cid, lab, blurb, names in HINDI]
    gloss = "".join(f"<tr><td><b>{esc(w)}</b></td><td>{esc(m)}</td></tr>" for w, m in HINDI_GLOSSARY)
    body = f"""  <div class="crumb"><a href="/">Home</a> › <a href="/playlists/">Playlists</a> › <a href="/playlist-names/">Playlist names</a> › Hindi</div>
  <div class="g-eyebrow">Ideas · Hindi and Bollywood playlists</div>
  <h1>Hindi playlist names: {n}+ Bollywood and desi ideas</h1>
  <p class="g-lead">Romantic, sad, Bollywood party, chill, road trip, retro and Sufi names, written the way people actually type Hindi. Tap any name to copy it.</p>
  {BYLINE}
  <div class="tldr"><b>Quick pick</b><p>Love: <em>Ishq Wala Love</em>. Sad: <em>Dard Bhare Gaane</em>. Party: <em>Bollywood Bangers</em>. Chill: <em>Chai Aur Gaane</em>. Drive: <em>Safar</em>. Old songs: <em>Purane Gaane</em>. Want Punjabi or English names? See <a href="/playlist-names/punjabi/" style="color:var(--pink-text);font-weight:600">Punjabi playlist names</a> and the full list of <a href="/playlist-names/" style="color:var(--pink-text);font-weight:600">playlist names</a>.</p></div>
  <div class="pn-toc">{toc}</div>
  <article>
{chr(10).join(sections)}
<h2 id="words">Hindi words that make good playlist names</h2>
<p>Mix any of these with a mood or an English word and you have a name.</p>
<div style="overflow-x:auto"><table class="pn-table"><thead><tr><th>Word</th><th>Meaning</th></tr></thead><tbody>{gloss}</tbody></table></div>
<h2 id="get-found">Want people to find your Hindi playlist?</h2>
<p>For a public playlist, the name is what Spotify search reads. Put <b>Hindi</b> or <b>Bollywood</b> in it, plus the mood, plus the year if it is a hits list.</p>
<p>Making Hindi music yourself? See which <a href="/playlists/hindi/">Hindi indie playlists on Spotify</a> are worth pitching, or <a href="/submit/">submit your song</a> to be featured on Indie Music India.</p>
<h2 id="faq">Questions people ask</h2>
{faq_html(faqs)}
  </article>
  <div class="g-softcta">More ideas in English and Hinglish, plus a name generator: <a href="/playlist-names/">playlist names for every mood</a>.</div>
  <div class="g-updated">Last updated {MODIFIED}. Free to read. Part of <a href="/playlists/" style="color:var(--pink-text)">Playlists</a> by Indie Music India.</div>
"""
    return head(title, desc, path, og, ld) + body + FOOT


def main():
    stats = taken_names()
    for path, page in (("playlist-names", build_hub(stats)), ("playlist-names/punjabi", build_punjabi(stats)),
                       ("playlist-names/hindi", build_hindi(stats))):
        out = REPO / path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page)
        print("wrote", out.relative_to(REPO))
    if stats:
        print("stats:", {k: v for k, v in stats.items() if k != "top_pun"}, stats["top_pun"])


if __name__ == "__main__":
    main()
