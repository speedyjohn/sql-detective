"""Names and lists the town is made of. All of them are invented."""

STOPS = {
    1: (
        "Lighthouse Road",
        "Fish Quay",
        "Harbour Square",
        "Market Square",
        "Town Hall",
        "Mill Lane",
        "School Hill",
        "North Gate",
    ),
    2: (
        "Cannery Row",
        "Chapel Street",
        "Market Square",
        "Library Street",
        "Linden Park",
        "Station",
        "Tin Street",
    ),
}
STREETS = tuple(dict.fromkeys(STOPS[1] + STOPS[2]))
PHONE_BOXES = ("Fish Quay", "Market Square", "Mill Lane", "Station")

# name, kind, street, jobs with the number of people
PLACES = (
    ("Nord Bakery", "shop", "Market Square", {"baker": 3, "shop assistant": 2}),
    ("Crumb and Sons", "shop", "Chapel Street", {"baker": 2, "shop assistant": 1}),
    ("Cafe Pelican", "shop", "Harbour Square", {"waiter": 4, "cook": 2}),
    ("Cafe Tramway", "shop", "Station", {"waiter": 3, "cook": 1}),
    ("Gill the Fishmonger", "shop", "Fish Quay", {"fishmonger": 3}),
    ("Appel Groceries", "shop", "Linden Park", {"grocer": 2, "shop assistant": 3}),
    ("Marginalia Books", "shop", "Library Street", {"bookseller": 3}),
    ("Swan Pharmacy", "shop", "Town Hall", {"pharmacist": 3}),
    ("Bolt Hardware", "shop", "Tin Street", {"shop assistant": 3}),
    ("Station Kiosk", "shop", "Station", {"newsagent": 3}),
    ("Thistle Flowers", "shop", "North Gate", {"florist": 3}),
    ("Button and Thread", "shop", "School Hill", {"tailor": 3}),
    (
        "Saltmere School",
        "school",
        "School Hill",
        {
            "maths teacher": 3,
            "music teacher": 2,
            "swimming teacher": 2,
            "history teacher": 2,
            "school cook": 2,
            "caretaker": 1,
        },
    ),
    ("Herring Cannery", "factory", "Cannery Row", {"cannery worker": 44, "accountant": 3, "mechanic": 4}),
    ("Harbour Office", "office", "Fish Quay", {"harbour master": 1, "clerk": 3}),
    ("Saltmere Library", "library", "Library Street", {"librarian": 4}),
    ("Museum of Knots", "museum", "Harbour Square", {"museum guard": 4, "curator": 1}),
    ("Rialto Cinema", "cinema", "Market Square", {"projectionist": 2, "usher": 3}),
    ("Tidal Baths", "pool", "Lighthouse Road", {"lifeguard": 4}),
    ("Town Hall", "office", "Town Hall", {"clerk": 9, "mayor": 1}),
    ("Lighthouse", "lighthouse", "Lighthouse Road", {"lighthouse keeper": 2}),
    ("Tram Depot", "depot", "Tin Street", {"tram driver": 16, "mechanic": 5}),
    ("Saint Brine Hospital", "hospital", "North Gate", {"nurse": 18, "doctor": 7, "cook": 2}),
)
FREELANCE = {"fisher": 26, "piano teacher": 3, "painter": 5, "electrician": 5, "writer": 2, "retired": 64}
PUPILS = 60

SHOP_PRICES = {
    "Nord Bakery": (2, 14),
    "Crumb and Sons": (2, 12),
    "Cafe Pelican": (4, 28),
    "Cafe Tramway": (3, 18),
    "Gill the Fishmonger": (6, 45),
    "Appel Groceries": (4, 70),
    "Marginalia Books": (5, 48),
    "Swan Pharmacy": (4, 40),
    "Bolt Hardware": (3, 80),
    "Station Kiosk": (1, 12),
    "Thistle Flowers": (5, 35),
    "Button and Thread": (3, 90),
}

HAIR = {"brown": 38, "black": 22, "blond": 20, "grey": 0, "red": 6, "bald": 6}
COATS = {"navy": 26, "grey": 22, "brown": 16, "green": 14, "yellow": 9, "red": 7, "white": 6}

FIRST_NAMES = (
    "Ada Agnes Alma Anton Arvid Astrid Axel Beata Bertil Bo Bruno Carla Cato Clara Cosmo Dagny Dario Edda "
    "Edgar Elias Elsa Emil Esme Fabian Felix Fiona Flora Frida Gideon Greta Gustav Hanna Hector Hedda Hugo "
    "Ida Igor Ines Ingrid Iris Ivo Jasper Jonas Josef June Kaspar Klara Lars Lea Leo Linus Lotte Lydia Mabel "
    "Magda Marek Marta Matilda Milo Mira Moritz Nadia Nell Nils Nina Olga Oskar Pavel Petra Pia Ralf Rosa "
    "Rufus Runa Selma Sigrid Silas Simon Sofia Stella Sven Tessa Theo Tilda Tobias Tove Ulla Vera Viggo "
    "Viola Walter Yusuf Zelda"
).split()
LAST_NAMES = (
    "Abel Alder Ashdown Barley Beck Birch Bloom Brask Brook Bramble Carp Cask Clay Cobb Cork Crane Dahl "
    "Dell Dorn Drake Eberly Elm Fane Fell Fenn Finch Flint Frost Garn Glass Gorse Grebe Hale Harrow Hask "
    "Heath Heron Holm Hull Ibsen Jarl Juniper Kelp Kestrel Kiln Knapp Kron Lark Lind Loft Lund Marsh Mast "
    "Moss Nettle Nord Oakes Orr Osier Peat Pell Pike Plover Quill Rask Reed Rook Rusk Sand Sedge Shaw Skov "
    "Sloe Sorrel Stork Strand Tarn Teal Thorn Tide Urban Vale Vik Wader Weld Wick Wren Yarrow"
).split()

TITLES = (
    "Knots for Beginners",
    "More Knots",
    "The Herring and Its Enemies",
    "A Pocket Atlas of Fog",
    "The Great Atlas of the North",
    "School Atlas, 1961",
    "Atlas of Harbours",
    "Star Atlas for Sailors",
    "The Lighthouse at the End",
    "Murder on the Night Tram",
    "Seven Ways to Boil an Egg",
    "Bees in Winter",
    "How to Win at Dominoes",
    "Letters to a Dentist",
    "The Quiet Accordion",
    "Moss: a History",
    "Repair Your Own Radio",
    "The Duchess Takes a Bath",
    "Soup",
    "Twenty Walks in the Rain",
)

BOAT_NAMES = (
    "Patience, Second Wind, Marigold, Old Argument, Herring Aid, Lucky Button, Grey Gull, The Invoice, "
    "Sea Biscuit, Aunt Edna, Pickle, North Star, Wet Dog, Good Enough, Slow Motion, Petunia, Tin Fish, "
    "Late Again, Blue Monday, Small Change, Cold Soup, Dignity, Moonraker, The Other Woman, Sprat, Barnacle"
).split(", ")
