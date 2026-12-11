"""
Expert Agent — Փորձագիտական համակարգ
Աշխատում է կանոնների հիման վրա (rule-based expert system):
1. Ստանում է օգտատիրոջ ընտրած հոտերի ցուցակը
2. Ճանաչում է հոտային ընտանիքը (floral, woody, fresh, oriental...)
3. Կազմում է "scent profile" — հոտային բնութագրիչ
"""

# Հոտային ընտանիքների կանոնների բազա
# Ամեն ընտանիք կապված է կոնկրետ հոտերի/նոտաների հետ
SCENT_FAMILIES = {
    "floral": {
        "keywords": ["rose", "jasmine", "violet", "lily", "peony", "iris",
                     "ylang", "lavender", "orchid", "magnolia", "tuberose",
                     "cherry blossom", "freesia", "gardenia", "geranium"],
        "description": "Ծաղկային — նուրբ, ռոմանտիկ, կանացի",
        "occasion": "Ամենօրյա, ռոմանտիկ երեկոներ",
        "season": "Գարուն, Ամառ"
    },
    "woody": {
        "keywords": ["cedar", "sandalwood", "vetiver", "oak", "pine",
                     "patchouli", "oud", "birch", "ebony", "driftwood",
                     "guaiac", "agarwood"],
        "description": "Փայտային — խորը, ջերմ, ամուր",
        "occasion": "Երեկո, գործնական",
        "season": "Աշուն, Ձմեռ"
    },
    "fresh": {
        "keywords": ["citrus", "lemon", "bergamot", "grapefruit", "orange",
                     "lime", "mint", "green", "aquatic", "marine", "ocean",
                     "water", "cucumber", "grass", "tea"],
        "description": "Թարմ — թեթև, էներգետիկ, մաքուր",
        "occasion": "Ամենօրյա, սպորտ",
        "season": "Գարուն, Ամառ"
    },
    "oriental": {
        "keywords": ["vanilla", "amber", "musk", "incense", "resin",
                     "benzoin", "tonka", "myrrh", "opoponax", "labdanum",
                     "frankincense", "spice", "cinnamon", "cardamom"],
        "description": "Արևելյան — հարուստ, ջերմ, գայթակղիչ",
        "occasion": "Երեկո, հատուկ առիթ",
        "season": "Աշուն, Ձմեռ"
    },
    "gourmand": {
        "keywords": ["chocolate", "caramel", "honey", "coffee", "almond",
                     "coconut", "praline", "sugar", "cream", "milk",
                     "hazelnut", "vanilla bean"],
        "description": "Համեղ — քաղցր, հրուշակեղենային",
        "occasion": "Ամենօրյա, ոչ ֆորմալ",
        "season": "Ձմեռ"
    },
    "fougere": {
        "keywords": ["fern", "coumarin", "oakmoss", "lavender", "basil",
                     "geranium", "bergamot", "vetiver"],
        "description": "Ֆուժեր — դասական, տղամարդկային, ֆրեշ",
        "occasion": "Ամենօրյա, գործնական",
        "season": "Ամբողջ տարի"
    }
}

# Հարցաշարի հոտ-բառեր — ցուցադրվում են օգտատիրոջը
QUIZ_SCENTS = [
    # Ծաղկային
    {"name": "Վարդ", "notes": ["rose"], "emoji": "🌹"},
    {"name": "Կակաչ", "notes": ["rose", "floral"], "emoji": "🌷"},
    {"name": "Ժասմին", "notes": ["jasmine", "violet"], "emoji": "🌸"},
    {"name": "Լավանդա", "notes": ["lavender", "floral"], "emoji": "🪻"},
    {"name": "Շուշան", "notes": ["lily", "floral"], "emoji": "🪷"},
    # Փայտային
    {"name": "Սանտալ", "notes": ["sandalwood", "cedar"], "emoji": "🪵"},
    {"name": "Օուդ", "notes": ["oud", "agarwood"], "emoji": "📜"},
    {"name": "Վետիվեր", "notes": ["vetiver", "cedar"], "emoji": "🌾"},
    # Թարմ
    {"name": "Կիտրոն", "notes": ["lemon", "citrus"], "emoji": "🍋"},
    {"name": "Անանուխ", "notes": ["mint", "green"], "emoji": "🌿"},
    {"name": "Ծով", "notes": ["ocean", "marine", "aquatic"], "emoji": "🌊"},
    {"name": "Բերգամոտ", "notes": ["bergamot", "citrus"], "emoji": "🍊"},
    # Արևելյան
    {"name": "Վանիլին", "notes": ["vanilla", "amber"], "emoji": "🍦"},
    {"name": "Սինամոն", "notes": ["cinnamon", "spice"], "emoji": "🥮"},
    {"name": "Մուսկուս", "notes": ["musk", "amber"], "emoji": "✨"},
    # Gourmand
    {"name": "Շոկոլադ", "notes": ["chocolate", "cocoa"], "emoji": "🍫"},
    {"name": "Կարամել", "notes": ["caramel", "sugar"], "emoji": "🍭"},
    {"name": "Սուրճ", "notes": ["coffee"], "emoji": "☕"},
]


class ExpertAgent:
    """
    Փորձագիտական agent — կանոնների հիման վրա որոշում է հոտային պրոֆիլը
    """

    def __init__(self):
        self.scent_families = SCENT_FAMILIES
        self.quiz_scents = QUIZ_SCENTS

    def get_quiz_scents(self):
        """Վերադարձնում է հարցաշարի հոտերի ցուցակը"""
        return self.quiz_scents

    def analyze_choices(self, chosen_scent_names: list) -> dict:
        """
        Վերլուծում է օգտատիրոջ ընտրությունները
        
        Args:
            chosen_scent_names: ընտրված հոտերի անուններ (հայերեն)
        
        Returns:
            dict: հոտային պրոֆիլ
        """
        # Գտնել ընտրված հոտերի notes-երը
        all_notes = []
        for scent_name in chosen_scent_names:
            for quiz_scent in self.quiz_scents:
                if quiz_scent["name"] == scent_name:
                    all_notes.extend(quiz_scent["notes"])

        # Հաշվել ամեն ընտանիքի score-ը
        family_scores = {}
        for family_name, family_data in self.scent_families.items():
            score = 0
            matched_keywords = []
            for note in all_notes:
                for keyword in family_data["keywords"]:
                    if keyword.lower() in note.lower() or note.lower() in keyword.lower():
                        score += 1
                        matched_keywords.append(keyword)
            if score > 0:
                family_scores[family_name] = {
                    "score": score,
                    "matched": list(set(matched_keywords))
                }

        if not family_scores:
            # Default — floral
            primary_family = "floral"
        else:
            # Ամենաբարձր score-ով ընտանիք
            primary_family = max(family_scores, key=lambda x: family_scores[x]["score"])

        # Secondary family (երկրորդ ամենաբարձր)
        secondary_family = None
        sorted_families = sorted(family_scores.items(), key=lambda x: x[1]["score"], reverse=True)
        if len(sorted_families) > 1:
            secondary_family = sorted_families[1][0]

        family_info = self.scent_families[primary_family]

        profile = {
            "primary_family": primary_family,
            "secondary_family": secondary_family,
            "description": family_info["description"],
            "occasion": family_info["occasion"],
            "season": family_info["season"],
            "family_scores": family_scores,
            "chosen_count": len(chosen_scent_names),
            # ML Agent-ի համար — search query keywords
            "search_keywords": family_info["keywords"][:5]
        }

        return profile

    def get_expert_recommendation_text(self, profile: dict) -> str:
        """
        Փորձագետի եզրակացություն — կարճ մարդկային տեքստ
        """
        primary = profile["primary_family"]
        secondary = profile.get("secondary_family")
        count = profile["chosen_count"]

        lines = [
            f"Ձեր {count} ընտրությունների վերլուծությունից պարզ է, որ",
            f"Ձեզ գրավում են **{profile['description']}** բույրերը։",
            f"",
            f"Հիմնական ընտանիք՝ **{primary.upper()}**",
        ]

        if secondary:
            lines.append(f"Երկրորդական՝ {secondary}")

        lines += [
            f"",
            f"Հարմար առիթ՝ {profile['occasion']}",
            f"Հարմար սեզոն՝ {profile['season']}",
        ]

        return "\n".join(lines)
