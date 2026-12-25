"""Central registry mapping all 521 AudioSet / YAMNet classes to OLED labels.

This module is the single Python source of truth for:
- OLED sound labels (short uppercase names, <= 7 chars for 128x64 display)
- Per-label thresholds, streak requirements, frame aggregation, and EMA smoothing
- Per-class weights (down-weighting broad parent classes to reduce false alarms)
- Urgent / priority ordering and RGB color hints (kept in sync with ESP32_Firmware/sound_animations.h)
- Explicit IGNORED_CLASSES for room acoustics, static, and non-actionable classes

Every class in Backend/models/yamnet_class_map.csv is accounted for in either
CATEGORIES or IGNORED_CLASSES. Run this file directly to validate 521/521 coverage:
    python -m ml.sound_categories
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class SoundCategory:
    threshold: float
    needed: int
    classes: Tuple[str, ...]
    # "max" preserves brief transients; "sustained" blends mean & max to cut spikes.
    agg: str = "sustained"
    # EMA smoothing factor (0..1): higher reacts faster, lower smooths dips more.
    ema_alpha: float = 0.6
    # Optional per-class multipliers (default 1.0). Lower values dampen broad/noisy classes.
    weights: Tuple[Tuple[str, float], ...] = ()
    rgb: Tuple[int, int, int] = (150, 80, 0)
    urgent: bool = False

    def weight_for(self, class_name: str) -> float:
        for name, weight in self.weights:
            if name == class_name:
                return weight
        return 1.0


# Priority order: urgent labels interrupt Speech mode and always win ties.
URGENT: Tuple[str, ...] = ("ALARM", "SIREN", "GLASS", "BANG", "SCREAM", "HORN")

# Shown ahead of normal labels in Sound mode without interrupting Speech mode.
HIGH_PRIORITY: Tuple[str, ...] = ("THUNDER",)

# Combined tie-break order.
PRIORITY: Tuple[str, ...] = URGENT + HIGH_PRIORITY

# A specific label wins over its generic parent when both pass their thresholds.
CHILDREN: Dict[str, Tuple[str, ...]] = {
    "MUSIC": ("DRUMS", "GUITAR", "PIANO", "SINGING"),
    "ANIMAL": ("HORSE", "PIG", "SHEEP", "DUCK", "FROG"),
    "PLANE": ("HELI",),
}

# If any of these dominate the model output, suppress weak non-urgent detections.
SUPPRESSION_CLASSES: Tuple[str, ...] = (
    "Silence",
    "White noise",
    "Pink noise",
    "Static",
    "Mains hum",
)

# All 55 OLED sound categories (every label <= 7 chars).
CATEGORIES: Dict[str, SoundCategory] = {
    # --- Urgent safety alerts (interrupt Speech mode) ---
    "ALARM": SoundCategory(
        threshold=0.28,
        needed=1,
        agg="max",
        ema_alpha=0.85,
        rgb=(255, 0, 0),
        urgent=True,
        classes=(
            "Fire alarm",
            "Smoke detector, smoke alarm",
            "Alarm",
            "Alarm clock",
            "Car alarm",
        ),
        weights=(
            ("Alarm", 0.90),
        ),
    ),
    "GLASS": SoundCategory(
        threshold=0.32,
        needed=1,
        agg="max",
        ema_alpha=0.90,
        rgb=(255, 0, 0),
        urgent=True,
        classes=(
            "Shatter",
            "Smash, crash",
            "Breaking",
            "Glass",
        ),
        weights=(
            ("Glass", 0.60),
            ("Smash, crash", 0.90),
        ),
    ),
    "BANG": SoundCategory(
        threshold=0.32,
        needed=1,
        agg="max",
        ema_alpha=0.90,
        rgb=(255, 0, 0),
        urgent=True,
        classes=(
            "Explosion",
            "Gunshot, gunfire",
            "Machine gun",
            "Fusillade",
            "Artillery fire",
            "Cap gun",
            "Fireworks",
            "Firecracker",
            "Burst, pop",
            "Eruption",
            "Boom",
            "Bang",
        ),
        weights=(
            ("Burst, pop", 0.75),
            ("Boom", 0.80),
            ("Bang", 0.85),
        ),
    ),
    "SCREAM": SoundCategory(
        threshold=0.34,
        needed=1,
        agg="max",
        ema_alpha=0.85,
        rgb=(255, 0, 0),
        urgent=True,
        classes=(
            "Screaming",
            "Shout",
            "Yell",
            "Bellow",
            "Children shouting",
        ),
        weights=(
            ("Children shouting", 0.65),
        ),
    ),
    "HORN": SoundCategory(
        threshold=0.28,
        needed=1,
        agg="max",
        ema_alpha=0.85,
        rgb=(255, 0, 0),
        urgent=True,
        classes=(
            "Vehicle horn, car horn, honking",
            "Air horn, truck horn",
            "Toot",
            "Foghorn",
        ),
        weights=(
            ("Toot", 0.80),
            ("Foghorn", 0.85),
        ),
    ),

    "SIREN": SoundCategory(
        threshold=0.28,
        needed=1,
        agg="max",
        rgb=(255, 0, 0),
        urgent=True,
        classes=(
            "Siren",
            "Civil defense siren",
            "Emergency vehicle",
            "Ambulance (siren)",
            "Fire engine, fire truck (siren)",
            "Police car (siren)",
        ),
    ),
    "HORSE": SoundCategory(
        threshold=0.3,
        needed=1,
        agg="max",
        rgb=(150, 90, 40),
        classes=(
            "Horse",
            "Clip-clop",
            "Neigh, whinny",
        ),
    ),
    "PIG": SoundCategory(
        threshold=0.3,
        needed=1,
        agg="max",
        rgb=(200, 100, 120),
        classes=(
            "Pig",
            "Oink",
        ),
    ),
    "SHEEP": SoundCategory(
        threshold=0.3,
        needed=1,
        agg="max",
        rgb=(160, 160, 120),
        classes=(
            "Goat",
            "Bleat",
            "Sheep",
        ),
    ),
    "DUCK": SoundCategory(
        threshold=0.3,
        needed=1,
        agg="max",
        rgb=(200, 160, 0),
        classes=(
            "Duck",
            "Quack",
            "Goose",
            "Honk",
        ),
    ),
    "FROG": SoundCategory(
        threshold=0.3,
        needed=1,
        agg="max",
        rgb=(0, 160, 40),
        classes=(
            "Frog",
            "Croak",
        ),
    ),
    "HELI": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        rgb=(80, 120, 180),
        classes=(
            "Helicopter",
        ),
    ),
    "DRUMS": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        rgb=(180, 40, 120),
        classes=(
            "Drum kit",
            "Drum machine",
            "Drum",
            "Snare drum",
            "Rimshot",
            "Drum roll",
            "Bass drum",
            "Cymbal",
            "Hi-hat",
            "Tabla",
        ),
    ),
    "GUITAR": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        rgb=(160, 90, 30),
        classes=(
            "Guitar",
            "Electric guitar",
            "Acoustic guitar",
            "Bass guitar",
            "Strum",
            "Ukulele",
        ),
    ),
    "PIANO": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        rgb=(120, 120, 160),
        classes=(
            "Piano",
            "Electric piano",
        ),
    ),
    "SINGING": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        rgb=(200, 40, 160),
        classes=(
            "Singing",
            "Choir",
            "Child singing",
            "Rapping",
            "Humming",
            "A capella",
        ),
    ),

    # --- Weather & nature ---
    "THUNDER": SoundCategory(
        threshold=0.18,
        needed=1,
        agg="max",
        ema_alpha=0.80,
        rgb=(150, 0, 150),
        classes=(
            "Thunder",
            "Thunderstorm",
        ),
    ),
    "RAIN": SoundCategory(
        threshold=0.33,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(0, 0, 150),
        classes=(
            "Rain",
            "Raindrop",
            "Rain on surface",
        ),
        weights=(
            ("Raindrop", 0.80),
        ),
    ),
    "WATER": SoundCategory(
        threshold=0.36,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(0, 0, 150),
        classes=(
            "Water",
            "Stream",
            "Waterfall",
            "Ocean",
            "Waves, surf",
            "Steam",
            "Gurgling",
            "Water tap, faucet",
            "Sink (filling or washing)",
            "Bathtub (filling or washing)",
            "Toilet flush",
            "Liquid",
            "Splash, splatter",
            "Slosh",
            "Squish",
            "Drip",
            "Pour",
            "Trickle, dribble",
            "Gush",
            "Fill (with liquid)",
            "Spray",
            "Pump (liquid)",
            "Plop",
        ),
        weights=(
            ("Water", 0.80),
            ("Liquid", 0.65),
            ("Steam", 0.70),
            ("Squish", 0.65),
            ("Spray", 0.70),
        ),
    ),
    "WIND": SoundCategory(
        threshold=0.38,
        needed=2,
        agg="sustained",
        ema_alpha=0.50,
        rgb=(0, 120, 40),
        classes=(
            "Wind",
            "Rustling leaves",
            "Wind noise (microphone)",
            "Rustle",
        ),
        weights=(
            ("Wind noise (microphone)", 0.55),
            ("Rustle", 0.65),
        ),
    ),
    "FIRE": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(255, 60, 0),
        classes=(
            "Fire",
            "Crackle",
        ),
    ),

    # --- Home, doors & alerts ---
    "DOOR": SoundCategory(
        threshold=0.28,
        needed=1,
        agg="max",
        ema_alpha=0.85,
        rgb=(255, 140, 0),
        classes=(
            "Doorbell",
            "Ding-dong",
        ),
    ),
    "KNOCK": SoundCategory(
        threshold=0.28,
        needed=1,
        agg="max",
        ema_alpha=0.85,
        rgb=(255, 140, 0),
        classes=(
            "Knock",
            "Tap",
        ),
        weights=(
            ("Tap", 0.65),
        ),
    ),
    "PHONE": SoundCategory(
        threshold=0.32,
        needed=1,
        agg="max",
        ema_alpha=0.80,
        rgb=(0, 150, 150),
        classes=(
            "Telephone",
            "Telephone bell ringing",
            "Ringtone",
            "Telephone dialing, DTMF",
            "Dial tone",
            "Busy signal",
        ),
        weights=(
            ("Telephone", 0.75),
            ("Dial tone", 0.80),
            ("Busy signal", 0.80),
        ),
    ),
    "BEEP": SoundCategory(
        threshold=0.33,
        needed=1,
        agg="max",
        ema_alpha=0.80,
        rgb=(255, 160, 0),
        classes=(
            "Buzzer",
            "Reversing beeps",
            "Beep, bleep",
            "Ping",
            "Ding",
            "Chirp tone",
            "Cash register",
            "Camera",
            "Single-lens reflex camera",
            "Electronic tuner",
            "Pulse",
            "Sonar",
            "Zing",
            "Boing",
        ),
        weights=(
            ("Sonar", 0.65),
            ("Pulse", 0.60),
            ("Zing", 0.65),
            ("Boing", 0.65),
        ),
    ),
    "BELL": SoundCategory(
        threshold=0.34,
        needed=1,
        agg="max",
        ema_alpha=0.75,
        rgb=(200, 160, 0),
        classes=(
            "Bell",
            "Church bell",
            "Jingle bell",
            "Bicycle bell",
            "Chime",
            "Wind chime",
            "Change ringing (campanology)",
            "Cowbell",
            "Tubular bells",
            "Gong",
            "Jingle, tinkle",
            "Tuning fork",
            "Singing bowl",
        ),
        weights=(
            ("Jingle, tinkle", 0.75),
            ("Bell", 0.90),
        ),
    ),
    "CLOCK": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(140, 120, 60),
        classes=(
            "Clock",
            "Tick",
            "Tick-tock",
        ),
    ),
    "WHISTLE": SoundCategory(
        threshold=0.34,
        needed=1,
        agg="max",
        ema_alpha=0.75,
        rgb=(0, 180, 120),
        classes=(
            "Whistle",
            "Whistling",
            "Steam whistle",
        ),
    ),
    "IMPACT": SoundCategory(
        threshold=0.38,
        needed=1,
        agg="max",
        ema_alpha=0.70,
        rgb=(180, 90, 20),
        classes=(
            "Door",
            "Sliding door",
            "Slam",
            "Cupboard open or close",
            "Drawer open or close",
            "Thump, thud",
            "Thunk",
            "Slap, smack",
            "Whack, thwack",
            "Whip",
            "Clatter",
            "Clang",
            "Wood",
            "Chop",
            "Splinter",
            "Crack",
            "Crushing",
            "Crunch",
            "Crumpling, crinkling",
            "Tearing",
            "Squeak",
            "Creak",
            "Scrape",
            "Scratch",
            "Bouncing",
            "Basketball bounce",
            "Coin (dropping)",
            "Keys jangling",
            "Clickety-clack",
            "Clicking",
        ),
        weights=(
            ("Wood", 0.60),
            ("Door", 0.75),
            ("Clicking", 0.65),
            ("Scratch", 0.70),
            ("Scrape", 0.70),
            ("Tearing", 0.75),
        ),
    ),
    "KITCHEN": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(180, 100, 30),
        classes=(
            "Dishes, pots, and pans",
            "Cutlery, silverware",
            "Chink, clink",
            "Chopping (food)",
            "Frying (food)",
            "Microwave oven",
            "Blender",
            "Boiling",
            "Sizzle",
            "Stir",
        ),
    ),
    "MACHINE": SoundCategory(
        threshold=0.38,
        needed=2,
        agg="sustained",
        ema_alpha=0.50,
        rgb=(100, 100, 140),
        classes=(
            "Hair dryer",
            "Toothbrush",
            "Electric toothbrush",
            "Vacuum cleaner",
            "Electric shaver, electric razor",
            "Mechanisms",
            "Ratchet, pawl",
            "Gears",
            "Pulleys",
            "Sewing machine",
            "Mechanical fan",
            "Air conditioning",
            "Printer",
            "Whir",
            "Scissors",
            "Zipper (clothing)",
        ),
        weights=(
            ("Mechanisms", 0.65),
            ("Whir", 0.60),
            ("Zipper (clothing)", 0.75),
            ("Scissors", 0.75),
        ),
    ),
    "TOOLS": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        ema_alpha=0.60,
        rgb=(200, 100, 0),
        classes=(
            "Tools",
            "Hammer",
            "Jackhammer",
            "Sawing",
            "Filing (rasp)",
            "Sanding",
            "Power tool",
            "Drill",
            "Dental drill, dentist's drill",
            "Lawn mower",
            "Chainsaw",
        ),
        weights=(
            ("Tools", 0.70),
        ),
    ),

    # --- Human sounds ---
    "SPEECH": SoundCategory(
        threshold=0.45,
        needed=1,
        agg="max",
        ema_alpha=0.75,
        rgb=(150, 120, 60),
        classes=(
            "Speech",
            "Child speech, kid speaking",
            "Conversation",
            "Narration, monologue",
            "Babbling",
            "Speech synthesizer",
            "Whispering",
        ),
        weights=(
            ("Whispering", 0.80),
        ),
    ),
    "CROWD": SoundCategory(
        threshold=0.40,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(150, 100, 40),
        classes=(
            "Chatter",
            "Crowd",
            "Hubbub, speech noise, speech babble",
            "Children playing",
            "Cheering",
            "Whoop",
        ),
    ),
    "BABY": SoundCategory(
        threshold=0.33,
        needed=2,
        agg="max",
        ema_alpha=0.70,
        rgb=(255, 80, 120),
        classes=(
            "Baby cry, infant cry",
        ),
    ),
    "CRY": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        ema_alpha=0.65,
        rgb=(200, 80, 140),
        classes=(
            "Crying, sobbing",
            "Whimper",
            "Wail, moan",
            "Groan",
        ),
        weights=(
            ("Groan", 0.70),
        ),
    ),
    "LAUGH": SoundCategory(
        threshold=0.32,
        needed=1,
        agg="max",
        ema_alpha=0.75,
        rgb=(220, 180, 0),
        classes=(
            "Laughter",
            "Baby laughter",
            "Giggle",
            "Snicker",
            "Belly laugh",
            "Chuckle, chortle",
        ),
    ),
    "COUGH": SoundCategory(
        threshold=0.33,
        needed=1,
        agg="max",
        ema_alpha=0.80,
        rgb=(180, 100, 60),
        classes=(
            "Cough",
            "Throat clearing",
        ),
        weights=(
            ("Throat clearing", 0.80),
        ),
    ),
    "SNEEZE": SoundCategory(
        threshold=0.33,
        needed=1,
        agg="max",
        ema_alpha=0.85,
        rgb=(180, 100, 60),
        classes=(
            "Sneeze",
        ),
    ),
    "SNORE": SoundCategory(
        threshold=0.38,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(100, 80, 150),
        classes=(
            "Snoring",
        ),
    ),
    "CLAP": SoundCategory(
        threshold=0.32,
        needed=1,
        agg="max",
        ema_alpha=0.80,
        rgb=(200, 140, 0),
        classes=(
            "Clapping",
            "Applause",
            "Hands",
            "Finger snapping",
        ),
        weights=(
            ("Hands", 0.75),
        ),
    ),
    "STEPS": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(120, 100, 80),
        classes=(
            "Walk, footsteps",
            "Run",
            "Shuffle",
            "Patter",
        ),
        weights=(
            ("Shuffle", 0.75),
            ("Patter", 0.70),
        ),
    ),
    "TYPING": SoundCategory(
        threshold=0.33,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(80, 120, 160),
        classes=(
            "Typing",
            "Typewriter",
            "Computer keyboard",
            "Writing",
        ),
        weights=(
            ("Writing", 0.70),
        ),
    ),

    # --- Animals ---
    "DOG": SoundCategory(
        threshold=0.32,
        needed=1,
        agg="max",
        ema_alpha=0.80,
        rgb=(180, 100, 20),
        classes=(
            "Dog",
            "Bark",
            "Yip",
            "Howl",
            "Bow-wow",
            "Growling",
            "Whimper (dog)",
            "Canidae, dogs, wolves",
        ),
        weights=(
            ("Dog", 0.90),
            ("Canidae, dogs, wolves", 0.80),
        ),
    ),
    "CAT": SoundCategory(
        threshold=0.32,
        needed=1,
        agg="max",
        ema_alpha=0.80,
        rgb=(180, 100, 60),
        classes=(
            "Cat",
            "Purr",
            "Meow",
            "Hiss",
            "Caterwaul",
        ),
        weights=(
            ("Cat", 0.90),
        ),
    ),
    "BIRD": SoundCategory(
        threshold=0.33,
        needed=2,
        agg="max",
        ema_alpha=0.65,
        rgb=(0, 120, 40),
        classes=(
            "Bird",
            "Bird vocalization, bird call, bird song",
            "Chirp, tweet",
            "Squawk",
            "Pigeon, dove",
            "Coo",
            "Crow",
            "Caw",
            "Owl",
            "Hoot",
            "Bird flight, flapping wings",
        ),
    ),
    "COW": SoundCategory(
        threshold=0.33,
        needed=1,
        agg="max",
        ema_alpha=0.75,
        rgb=(150, 100, 50),
        classes=(
            "Cattle, bovinae",
            "Moo",
        ),
    ),
    "ROOSTER": SoundCategory(
        threshold=0.33,
        needed=1,
        agg="max",
        ema_alpha=0.75,
        rgb=(200, 90, 20),
        classes=(
            "Fowl",
            "Chicken, rooster",
            "Cluck",
            "Crowing, cock-a-doodle-doo",
        ),
        weights=(
            ("Fowl", 0.80),
        ),
    ),
    "INSECT": SoundCategory(
        threshold=0.33,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(0, 120, 40),
        classes=(
            "Insect",
            "Cricket",
            "Mosquito",
            "Fly, housefly",
            "Buzz",
            "Bee, wasp, etc.",
        ),
        weights=(
            ("Buzz", 0.70),
        ),
    ),
    "ANIMAL": SoundCategory(
        threshold=0.36,
        needed=1,
        agg="max",
        ema_alpha=0.70,
        rgb=(40, 140, 60),
        classes=(
            "Animal",
            "Domestic animals, pets",
            "Livestock, farm animals, working animals",
            "Turkey",
            "Gobble",
            "Wild animals",
            "Roaring cats (lions, tigers)",
            "Roar",
            "Rodents, rats, mice",
            "Mouse",
            "Snake",
            "Rattle",
            "Whale vocalization",
        ),
        weights=(
            ("Animal", 0.70),
            ("Domestic animals, pets", 0.70),
            ("Livestock, farm animals, working animals", 0.70),
            ("Wild animals", 0.70),
            ("Rattle", 0.65),
        ),
    ),

    # --- Vehicles & transport ---
    "VEHICLE": SoundCategory(
        threshold=0.38,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(150, 80, 0),
        classes=(
            "Vehicle",
            "Boat, Water vehicle",
            "Sailboat, sailing ship",
            "Rowboat, canoe, kayak",
            "Motorboat, speedboat",
            "Ship",
            "Motor vehicle (road)",
            "Car",
            "Power windows, electric windows",
            "Skidding",
            "Tire squeal",
            "Car passing by",
            "Race car, auto racing",
            "Truck",
            "Air brake",
            "Ice cream truck, ice cream van",
            "Bus",
            "Traffic noise, roadway noise",
            "Engine",
            "Light engine (high frequency)",
            "Medium engine (mid frequency)",
            "Heavy engine (low frequency)",
            "Engine knocking",
            "Engine starting",
            "Idling",
            "Accelerating, revving, vroom",
            "Squeal",
            "Skateboard",
        ),
        weights=(
            ("Vehicle", 0.80),
            ("Engine", 0.85),
            ("Squeal", 0.60),
            ("Skateboard", 0.75),
        ),
    ),
    "BIKE": SoundCategory(
        threshold=0.35,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(160, 90, 0),
        classes=(
            "Motorcycle",
            "Bicycle",
        ),
        weights=(
            ("Bicycle", 0.80),
        ),
    ),
    "TRAIN": SoundCategory(
        threshold=0.38,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(140, 80, 20),
        classes=(
            "Rail transport",
            "Train",
            "Train whistle",
            "Train horn",
            "Railroad car, train wagon",
            "Train wheels squealing",
            "Subway, metro, underground",
        ),
    ),
    "PLANE": SoundCategory(
        threshold=0.38,
        needed=2,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(80, 120, 180),
        classes=(
            "Aircraft",
            "Aircraft engine",
            "Jet engine",
            "Propeller, airscrew",
            "Fixed-wing aircraft, airplane",
        ),
    ),

    # --- Music & singing ---
    "MUSIC": SoundCategory(
        threshold=0.52,
        needed=3,
        agg="sustained",
        ema_alpha=0.55,
        rgb=(120, 40, 180),
        classes=(
            "Music",
            "Yodeling",
            "Chant",
            "Mantra",
            "Synthetic singing",
            "Musical instrument",
            "Plucked string instrument",
            "Steel guitar, slide guitar",
            "Tapping (guitar technique)",
            "Banjo",
            "Sitar",
            "Mandolin",
            "Zither",
            "Keyboard (musical)",
            "Organ",
            "Electronic organ",
            "Hammond organ",
            "Synthesizer",
            "Sampler",
            "Harpsichord",
            "Percussion",
            "Timpani",
            "Wood block",
            "Tambourine",
            "Rattle (instrument)",
            "Maraca",
            "Mallet percussion",
            "Marimba, xylophone",
            "Glockenspiel",
            "Vibraphone",
            "Steelpan",
            "Orchestra",
            "Brass instrument",
            "French horn",
            "Trumpet",
            "Trombone",
            "Bowed string instrument",
            "String section",
            "Violin, fiddle",
            "Pizzicato",
            "Cello",
            "Double bass",
            "Wind instrument, woodwind instrument",
            "Flute",
            "Saxophone",
            "Clarinet",
            "Harp",
            "Harmonica",
            "Accordion",
            "Bagpipes",
            "Didgeridoo",
            "Shofar",
            "Theremin",
            "Scratching (performance technique)",
            "Pop music",
            "Hip hop music",
            "Beatboxing",
            "Rock music",
            "Heavy metal",
            "Punk rock",
            "Grunge",
            "Progressive rock",
            "Rock and roll",
            "Psychedelic rock",
            "Rhythm and blues",
            "Soul music",
            "Reggae",
            "Country",
            "Swing music",
            "Bluegrass",
            "Funk",
            "Folk music",
            "Middle Eastern music",
            "Jazz",
            "Disco",
            "Classical music",
            "Opera",
            "Electronic music",
            "House music",
            "Techno",
            "Dubstep",
            "Drum and bass",
            "Electronica",
            "Electronic dance music",
            "Ambient music",
            "Trance music",
            "Music of Latin America",
            "Salsa music",
            "Flamenco",
            "Blues",
            "Music for children",
            "New-age music",
            "Vocal music",
            "Music of Africa",
            "Afrobeat",
            "Christian music",
            "Gospel music",
            "Music of Asia",
            "Carnatic music",
            "Music of Bollywood",
            "Ska",
            "Traditional music",
            "Independent music",
            "Song",
            "Background music",
            "Theme music",
            "Jingle (music)",
            "Soundtrack music",
            "Lullaby",
            "Video game music",
            "Christmas music",
            "Dance music",
            "Wedding music",
            "Happy music",
            "Sad music",
            "Tender music",
            "Exciting music",
            "Angry music",
            "Scary music",
        ),
    ),
}

# Intentionally ignored classes: room acoustics, static/noise, subtle body sounds,
# media/meta tags, and non-actionable generic AudioSet classes.
IGNORED_CLASSES: frozenset[str] = frozenset({
    # Pure silence / noise / electrical hum
    "Silence",
    "Noise",
    "Environmental noise",
    "Static",
    "Mains hum",
    "Distortion",
    "Sidetone",
    "Cacophony",
    "White noise",
    "Pink noise",
    "Hum",
    "Rumble",
    "Throbbing",
    "Vibration",
    # Acoustic environment / recording meta tags
    "Inside, small room",
    "Inside, large room or hall",
    "Inside, public space",
    "Outside, urban or manmade",
    "Outside, rural or natural",
    "Reverberation",
    "Echo",
    "Field recording",
    "Sound effect",
    "Television",
    "Radio",
    # Subtle body / mouth sounds (prone to false triggers on close mic)
    "Sigh",
    "Grunt",
    "Breathing",
    "Wheeze",
    "Gasp",
    "Pant",
    "Snort",
    "Sniff",
    "Chewing, mastication",
    "Biting",
    "Gargling",
    "Stomach rumble",
    "Burping, eructation",
    "Hiccup",
    "Fart",
    "Heart sounds, heartbeat",
    "Heart murmur",
    # Misc subtle / ambiguous foley / synthetic tones
    "Arrow",
    "Whoosh, swoosh, swish",
    "Effects unit",
    "Chorus effect",
    "Rub",
    "Roll",
    "Flap",
    "Sine wave",
    "Harmonic",
    "Shuffling cards",
})

# Backward-compatible dict: {label: (threshold, needed, list_of_class_names)}
LABELS: Dict[str, Tuple[float, int, List[str]]] = {
    label: (cfg.threshold, cfg.needed, list(cfg.classes))
    for label, cfg in CATEGORIES.items()
}


def validate_coverage(all_class_names: List[str]) -> Tuple[List[str], List[str], List[str]]:
    """Checks a model's class list against CATEGORIES and IGNORED_CLASSES.

    Returns (unmapped, unknown, overlapping) lists of class names.
    """
    model_set = set(all_class_names)
    seen: Dict[str, str] = {}
    overlapping: List[str] = []
    for label, cfg in CATEGORIES.items():
        for name in cfg.classes:
            if name in seen:
                overlapping.append(f"{name} ({seen[name]} & {label})")
            seen[name] = label
    for name in IGNORED_CLASSES:
        if name in seen:
            overlapping.append(f"{name} ({seen[name]} & IGNORED)")
        seen[name] = "IGNORED"

    unmapped = sorted(model_set - seen.keys())
    unknown = sorted(seen.keys() - model_set)
    return unmapped, unknown, overlapping


def main() -> None:
    import csv

    csv_path = Path(__file__).resolve().parent.parent / "models" / "yamnet_class_map.csv"
    with open(csv_path, newline="", encoding="utf-8") as f:
        names = [row["display_name"] for row in csv.DictReader(f)]
    unmapped, unknown, overlapping = validate_coverage(names)
    mapped_count = sum(len(cfg.classes) for cfg in CATEGORIES.values())
    print(f"Total model classes : {len(names)}")
    print(f"Categories          : {len(CATEGORIES)}")
    print(f"Mapped classes      : {mapped_count}")
    print(f"Ignored classes     : {len(IGNORED_CLASSES)}")
    print(f"Unmapped            : {len(unmapped)} {unmapped}")
    print(f"Unknown             : {len(unknown)} {unknown}")
    print(f"Overlapping         : {len(overlapping)} {overlapping}")
    if unmapped or unknown or overlapping:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
