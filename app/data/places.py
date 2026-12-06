"""Sample places so the example runs without a database.

IMPORTANT: coordinates are approximate and ticket prices / opening hours are
illustrative only, NOT real data. In the real app this file is replaced by a
repository that reads the Place table from PostgreSQL / PostGIS.
"""
from app.schemas import Place

H = 60  # minutes per hour, to make opening hours readable


def _p(id, name, city, lat, lon, tags, price, visit, opens, closes, gem=False):
    return Place(
        id=id, name=name, city=city, lat=lat, lon=lon, tags=tags,
        ticket_price_egp=price, visit_minutes=visit,
        opens=opens * H, closes=closes * H, hidden_gem=gem,
    )


PLACES: list[Place] = [
    # ---- Cairo and Giza ----
    _p(1, "Pyramids of Giza", "Cairo", 29.9792, 31.1342, ["history", "pharaonic", "iconic"], 400, 150, 8, 17),
    _p(2, "Grand Egyptian Museum", "Cairo", 29.9947, 31.1180, ["history", "pharaonic", "museum"], 600, 180, 9, 18),
    _p(3, "Egyptian Museum, Tahrir", "Cairo", 30.0478, 31.2336, ["history", "pharaonic", "museum"], 300, 120, 9, 17),
    _p(4, "Khan el-Khalili", "Cairo", 30.0477, 31.2620, ["markets", "culture", "food"], 0, 90, 10, 23),
    _p(5, "Al-Azhar Mosque", "Cairo", 30.0457, 31.2628, ["islamic", "history", "culture"], 0, 45, 8, 20),
    _p(6, "Al-Muizz Street", "Cairo", 30.0516, 31.2610, ["islamic", "history", "culture", "markets"], 0, 90, 9, 22),
    _p(7, "Bayt Al-Suhaymi", "Cairo", 30.0527, 31.2617, ["islamic", "history", "architecture"], 100, 60, 9, 17, True),
    _p(8, "Citadel of Saladin", "Cairo", 30.0287, 31.2599, ["islamic", "history", "views"], 300, 120, 9, 17),
    _p(9, "Sultan Hassan Mosque", "Cairo", 30.0320, 31.2561, ["islamic", "architecture", "history"], 150, 60, 9, 17),
    _p(10, "Ibn Tulun Mosque", "Cairo", 30.0288, 31.2497, ["islamic", "architecture", "history"], 100, 60, 9, 17),
    _p(11, "Gayer-Anderson Museum", "Cairo", 30.0285, 31.2494, ["culture", "museum", "architecture"], 120, 60, 9, 17, True),
    _p(12, "Coptic Cairo (Hanging Church)", "Cairo", 30.0059, 31.2305, ["christian", "history", "culture"], 100, 75, 9, 17),
    _p(13, "Manial Palace", "Cairo", 30.0283, 31.2265, ["architecture", "culture", "gardens"], 150, 75, 9, 17, True),
    _p(14, "Saqqara Step Pyramid", "Cairo", 29.8713, 31.2165, ["history", "pharaonic"], 300, 120, 8, 17),
    # ---- Luxor ----
    _p(15, "Karnak Temple", "Luxor", 25.7188, 32.6573, ["history", "pharaonic", "temples"], 400, 150, 6, 17),
    _p(16, "Luxor Temple", "Luxor", 25.6995, 32.6396, ["history", "pharaonic", "temples"], 300, 90, 6, 21),
    _p(17, "Valley of the Kings", "Luxor", 25.7402, 32.6014, ["history", "pharaonic", "tombs"], 500, 150, 6, 17),
    _p(18, "Temple of Hatshepsut", "Luxor", 25.7384, 32.6065, ["history", "pharaonic", "temples"], 300, 90, 6, 17),
    _p(19, "Medinet Habu", "Luxor", 25.7197, 32.6003, ["history", "pharaonic", "temples"], 200, 75, 6, 17, True),
]
