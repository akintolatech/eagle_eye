
from django.core.management.base import BaseCommand
from django.db import transaction

from report.models import LGA, Ward


ADAMAWA_DATA = {
    "Demsa": [
        "Bille", "Borrong", "Demsa", "Dilli", "Dong",
        "Dwam", "Gwamba", "Kpasham", "Mbula-Kuli",
        "Nassarawo Demsa",
    ],

    "Fufore": [
        "Beti", "Farang", "Fufore", "Gurin", "Karlahi",
        "Mayo-Ine", "Pariya", "Ribadu", "Uki Tuki",
        "Wuro Bokki", "Yadim",
    ],

    "Ganye": [
        "Bakari Guso", "Gamu", "Ganye I", "Ganye II",
        "Gurum", "Jaggu", "Sagasumi", "Sugu",
        "Timdore", "Yebbi",
    ],

    "Gerei": [
        "Dakri", "Damare", "Gerei I", "Gerei II",
        "Gereng", "Jera Bakari", "Jera Bonyo",
        "Modire/Vinikilang", "Tambo", "Wuro Dole",
    ],

    "Gombi": [
        "Boga", "Duwa", "Ga’anda", "Gabun", "Garkida",
        "Gombi North", "Gombi South", "Guyaku",
        "Tawa", "Yang",
    ],

    "Guyuk": [
        "Banjiram", "Bobini", "Bodeno", "Chikila",
        "Dukul", "Dumna", "Guyuk", "Kola",
        "Lokoro", "Purokayo",
    ],

    "Hong": [
        "Bangshika", "Daksiri", "Garaha", "Gaya Silkami",
        "Hildi", "Hong", "Husherazum", "Kwarhi",
        "Mayo Lope", "Shangui", "Thilbang", "Uba",
    ],

    "Jada": [
        "Danaba", "Jada I", "Jada II", "Koma I",
        "Koma II", "Leko", "Mapeo", "Mayokalaye",
        "Mbulo", "Nyibango", "Yelli",
    ],

    "Lamurde": [
        "Dubwangun", "Gywana", "Lafiya", "Lamurde",
        "Ngbakowo", "Ngbebongun", "Opalo", "Rigange",
        "Suwa", "Waduku",
    ],

    "Madagali": [
        "Bebel", "Duhu/Shuwa", "Gulak", "Hyambula",
        "K/Wuro Ngayandi", "Madagali", "Pallam",
        "Shelm/Vapara", "Wagga", "Wula",
    ],

    "Maiha": [
        "Bebel", "Humbutudi", "Konkol", "Maiha Gari",
        "Manjekin", "Mayo Nguli", "Pakka", "Sorau ‘A’",
        "Sorau ‘B’", "Tambajam",
    ],

    "Mayo-Belwa": [
        "Bajama", "Binyeri", "Gangfada", "Gengle",
        "Gorobi", "Mayo-Belwa", "Mayo-Farang",
        "Nassarawo Jereng", "Ndikong", "Ribadu",
        "Tola", "Yoffo",
    ],

    "Michika": [
        "Bazza Margi", "Futudou/Futules", "Garta/Ghunchi",
        "Jigalambu", "Madzi", "Michika I", "Michika II",
        "Minkisi/Wuro Ngiki", "Moda/Dlaka/Ghenjuwa",
        "Munka Vicita", "Sina Kwande",
        "Thukudou/Sufuku/Zah", "Tsukumu/Tillijo",
        "Tumbara Ngabili", "Vi/Boka", "Wamblimi/Tilli",
    ],

    "Mubi North": [
        "Bahuli", "Betso", "Digil", "Kolere", "Lokuwa",
        "Mayo-Bani", "Mijilu", "Muchala", "Sabon-Layi",
        "Vitim", "Yelwa",
    ],

    "Mubi South": [
        "Dirbishi/Gandira", "Duyu/Chaba/Girburum",
        "Gella", "Gude", "Kwaja", "Lamorde", "Mujara",
        "Mugulbu/Yadafa", "Nassarawo", "Nduku",
    ],

    "Numan": [
        "Bare", "Bolki", "Gamadio", "Imburu", "Kodomti",
        "Numan I", "Numan II", "Numan III",
        "Sabon Pegi", "Vulpi",
    ],

    "Shelleng": [
        "Bakta", "Bodwai", "Gundo", "Gwapopolok",
        "Jumbul", "Ketembere", "Kiri", "Libbo",
        "Shelleng", "Tallum",
    ],

    "Song": [
        "Dirma", "Dumne", "Gudu Mboi", "Kilange Funa",
        "Kilange Hirna", "Sigire", "Suktu", "Song Gari",
        "Song Waje", "Waltandi", "Zumo",
    ],

    "Toungo": [
        "Dawo I", "Dawo II", "Gumti", "Kiri I", "Kiri II",
        "Kogin Baba I", "Kogin Baba II", "Toungo I",
        "Toungo II", "Toungo III",
    ],

    "Yola North": [
        "Alkaliwa", "Ajiya", "Doube", "Gwadabawa",
        "Jambutu", "Karewa", "Limawa", "Lugger",
        "Nassarawo", "Rumde", "Yelwa",
    ],

    "Yola South": [
        "Adarawo", "Bako", "Bole/Yolde Pate", "Namtari",
        "Ngurore", "Makama ‘A’", "Makama ‘B’",
        "Mbamba", "Mbamboi", "Toungo", "Yolde Kohi",
    ],
}


class Command(BaseCommand):

    help = "Load all Adamawa State LGAs and their wards"

    def handle(self, *args, **options):

        total_lgas = 0
        total_wards = 0

        expected_wards = sum(
            len(wards) for wards in ADAMAWA_DATA.values()
        )

        self.stdout.write(
            self.style.NOTICE(
                "Starting Adamawa State location import..."
            )
        )

        with transaction.atomic():

            for lga_name, ward_names in ADAMAWA_DATA.items():

                lga, created = LGA.objects.get_or_create(
                    name=lga_name,
                    defaults={"is_active": True},
                )

                if not lga.is_active:
                    lga.is_active = True
                    lga.save(update_fields=["is_active"])

                if created:
                    total_lgas += 1

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Created LGA: {lga_name}"
                        )
                    )

                else:
                    self.stdout.write(
                        f"Existing LGA: {lga_name}"
                    )

                for ward_name in ward_names:

                    ward, ward_created = Ward.objects.get_or_create(
                        lga=lga,
                        name=ward_name,
                        defaults={"is_active": True},
                    )

                    if not ward.is_active:
                        ward.is_active = True
                        ward.save(update_fields=["is_active"])

                    if ward_created:
                        total_wards += 1

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                "Adamawa State import completed successfully!"
            )
        )

        self.stdout.write(
            f"LGAs in dataset: {len(ADAMAWA_DATA)}"
        )

        self.stdout.write(
            f"Wards in dataset: {expected_wards}"
        )

        self.stdout.write(
            f"New LGAs created: {total_lgas}"
        )

        self.stdout.write(
            f"New wards created: {total_wards}"
        )
