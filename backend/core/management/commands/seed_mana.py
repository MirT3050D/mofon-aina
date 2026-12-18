"""Seed realistic Malagasy Mana Isan'andro devotionals for local development."""
from __future__ import annotations

from datetime import date, timedelta

from django.core.management.base import BaseCommand

from core.models import DailyMana
from core.services.scraper import compute_content_hash, fetch_and_ingest_mana

SAMPLE_DEVOTIONALS = [
    {
        "offset_days": 0,
        "reference": "Salamo 23:1-3",
        "verse_text": (
            "Jehovah no Mpiandry ahy, tsy hanan-java-mahory aho. "
            "Mampandry ahy amin'ny ahi-maitso Izy; mitondra ahy eo amoron'ny rano fialan-tsasatra Izy. "
            "Mamelombelona ny fanahiko Izy; mitarika ahy amin'ny lalan'ny fahamarinana noho ny anarany Izy."
        ),
        "mana_explanation": (
            "Eo anivon'ny rotorotom-piainana sy ny tebiteby isan'andro, dia mampahatsiahy antsika i Davida "
            "fa tsy irery isika fa manana Mpiandry mahatoky. Ny fialan-tsasatra marina dia tsy miankina "
            "amin'ny tsy fisian'ny olana, fa amin'ny fahatokiana fa mitantana ny diantsika eo amoron'ny "
            "rano milamina Andriamanitra.\n\n"
            "Anio, apetraho eo an-tanan'ny Tompo izay mavesatra ao am-ponao. Rehefa manaraka ny feon'ilay "
            "Mpiandry tsara ianao, dia mamelombelona ny fanahinao Izy ary manome fahendrena amin'ny "
            "fanapahan-kevitra rehetra horaisinao."
        ),
    },
    {
        "offset_days": 1,
        "reference": "Filipiana 4:6-7",
        "verse_text": (
            "Aza manahy na inona na inona; fa aoka ny fivavahana sy ny fifonana mbamin'ny fisaorana "
            "no ho entinareo manambara ny fangatahanareo amin'Andriamanitra amin'ny zavatra rehetra. "
            "Ary ny fiadanan'Andriamanitra, izay mihoatra noho ny fahalalana rehetra, "
            "hiaro ny fonareo sy ny hevitrareo ao amin'i Kristy Jesosy."
        ),
        "mana_explanation": (
            "Matetika ny fanahiana no maka ny toerana tokony ho an'ny vavaka. Ny tenin'i Paoly dia "
            "manasa antsika hanova ny tebiteby tsirairay ho resaka mivantana amin'Andriamanitra, "
            "miaraka amin'ny fo feno fisaorana.\n\n"
            "Tsy fampanantenana tsy misy fotony ny fiadanan'Andriamanitra: toy ny mpiambina mahatoky "
            "miaro ny fo sy ny saina izany rehefa manapa-kevitra isika ny hatoky Azy."
        ),
    },
    {
        "offset_days": 2,
        "reference": "Ohabolana 3:5-6",
        "verse_text": (
            "Matokia an'i Jehovah amin'ny fonao rehetra, fa aza miankina amin'ny fahalalanao; "
            "maneke Azy amin'ny alehanao rehetra, fa Izy handamina ny lalanao."
        ),
        "mana_explanation": (
            "Mahafinaritra ny manao drafitra sy mampiasa ny saina nomen'Andriamanitra antsika, "
            "kanefa misy fetra ny fahalalan'olombelona. Ny fahendrena marina dia ny fanekena "
            "an'Andriamanitra amin'ny dingana kely sy lehibe rehetra.\n\n"
            "Alohan'ny hanombohanao ny asanao anio, anontanio ny Tompo hoe ahoana no ahafahanao "
            "manome voninahitra Azy amin'ny fahitsiana sy ny fitiavana."
        ),
    },
    {
        "offset_days": 3,
        "reference": "Jaona 3:16",
        "verse_text": (
            "Fa toy izao no nitiavan'Andriamanitra izao tontolo izao: nomeny ny Zanani-lahy Tokana, "
            "mba tsy ho very izay rehetra mino Azy, fa hanana fiainana mandrakizay."
        ),
        "mana_explanation": (
            "Tsy teny fotsiny ny fitiavan'Andriamanitra fa fanomezana lehibe indrindra teo amin'ny "
            "tantara. Na inona na inona fahadisoana na fahalemena tsapanao, dia misokatra hatrany ny "
            "varavaran'ny fahasoavana ao amin'i Jesosy Kristy.\n\n"
            "Raiso am-pifaliana io fitiavana io anio ary aoka ho taratra eo amin'ny fomba itondranao "
            "ny fianakavianao sy ny mpiara-monina aminao."
        ),
    },
    {
        "offset_days": 4,
        "reference": "Romana 8:28",
        "verse_text": (
            "Ary fantatsika fa ny zavatra rehetra dia miara-miasa hahasoa izay tia an'Andriamanitra, "
            "dia izay voantso araka ny fikasany rahateo."
        ),
        "mana_explanation": (
            "Tsy hoe tsara daholo akory ny zava-mitranga rehetra eo amin'ny fiainana, fa mahay "
            "mampifandray sy manova ny zava-tsarotra ho fitaovana hanefena antsika Andriamanitra. "
            "Ny faharetana amin'ny finoana no mahita ny tanany miasa na ao anatin'ny fitsapana aza."
        ),
    },
]


class Command(BaseCommand):
    help = "Seed sample Mana Isan'andro devotionals for local development."

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Only seed if DailyMana table currently has no rows.",
        )

    def handle(self, *args, **options):
        if options.get("if_empty") and DailyMana.objects.exists():
            self.stdout.write("DailyMana already populated; skipping --if-empty seed.")
            return
        today = date.today()
        live_ingested = False
        try:
            result = fetch_and_ingest_mana(target_date=today)
            if result.mana is not None:
                live_ingested = True
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Ingested live Mana Isan'andro for {today}: {result.mana.reference}"
                    )
                )
        except Exception as exc:
            self.stdout.write(
                self.style.WARNING(
                    f"Live Mana scrape unavailable ({exc}); using fallback seed for today."
                )
            )

        created_count = 0
        today_exists = live_ingested or DailyMana.objects.filter(date=today).exists()
        for item in SAMPLE_DEVOTIONALS:
            if item["offset_days"] == 0 and today_exists:
                continue
            target_date = today - timedelta(days=item["offset_days"])
            content_hash = compute_content_hash(item["reference"], item["verse_text"])
            if DailyMana.objects.filter(content_hash=content_hash).exists():
                continue
            _, created = DailyMana.objects.update_or_create(
                date=target_date,
                defaults={
                    "reference": item["reference"],
                    "verse_text": item["verse_text"],
                    "mana_explanation": item["mana_explanation"],
                    "adapted_explanations": {},
                    "source_url": "https://www.mana-isanandro.fr/mana-anio/",
                    "content_hash": content_hash,
                },
            )
            if created:
                created_count += 1
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded DailyMana history ({created_count} newly created)."
            )
        )
