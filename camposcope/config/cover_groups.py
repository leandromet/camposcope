"""About eight groups in place of dozens of classes: the "simple" view of land cover, both pages.

The official classes and colours stay in the "full" view and on the map. A group only adds the
classes it holds, so both views have the same total. One colour set serves the two countries: no two
colours in it are closer than 6 (8 between neighbours in the stack) for normal sight and for the
three kinds of colour blindness (OKLab distance x 100; tests/test_cover_groups.py).

Not a legal reading: a group says what the satellite classification saw, not what a rule calls it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Tuple

COLORS: Dict[str, str] = {
    "forest": "#228044", "wetland": "#7b3fa0", "open": "#a4c55c", "planted": "#563d00",
    "pasture": "#f3dfa0", "crops": "#db841a", "mosaic": "#c7a180", "urban": "#d9538f",
    "bare": "#883f35", "water": "#2c70d9", "no_data": "#ccc6c6",
}


@dataclass(frozen=True)
class Scheme:
    """One page's groups, from the bottom of the stack to the top; the last one is "no data"."""

    order: Tuple[str, ...]
    labels: Dict[str, Dict[str, str]]           # language -> group -> label
    group_of: Callable[[int], str]

    @property
    def no_data(self) -> int:
        return len(self.order) - 1

    def row(self, index: int) -> Dict[str, Any]:
        """The class part of a result row, in the shape the official classes use."""
        key = self.order[index]
        return {"class_id": index, "class_pt": self.labels["pt"][key],
                "class_en": self.labels["en"][key], "color": COLORS[key]}

    def rows(self, class_rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """The same rows with the classes added up into groups: per zone and year."""
        index = {k: i for i, k in enumerate(self.order)}
        total: Dict[Tuple[str, int, int], float] = {}
        names: Dict[str, Any] = {}
        for r in class_rows:
            group = index[self.group_of(r["class_id"])]
            key = (r["zone_key"], int(r["year"]), group)
            total[key] = total.get(key, 0.0) + float(r["area_ha"])
            names[r["zone_key"]] = r.get("zone_label", r["zone_key"])
        return [{"zone_key": z, "zone_label": names[z], "year": y, "area_ha": ha, **self.row(g)}
                for (z, y, g), ha in total.items()]


_MAPBIOMAS: Dict[str, Tuple[int, ...]] = {
    "forest": (1, 2, 3, 5, 6, 49),
    "open": (4, 7, 8, 10, 11, 12, 13, 32, 50, 77, 84),
    "planted": (9,),
    "pasture": (15,),
    "crops": (16, 17, 18, 19, 20, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 62),
    "mosaic": (14, 21),
    "bare": (22, 23, 24, 25, 28, 29, 30, 75, 91),
    "water": (26, 31, 33, 34, 51, 52),
}
_GROUP_OF = {code: group for group, codes in _MAPBIOMAS.items() for code in codes}

MAPBIOMAS_SCHEME = Scheme(
    order=(*_MAPBIOMAS, "no_data"),
    labels={
        "pt": {"forest": "Floresta", "open": "Savana e campo nativo", "planted": "Floresta plantada",
               "pasture": "Pastagem", "crops": "Lavoura", "mosaic": "Mosaico de lavoura e pastagem",
               "bare": "Área construída, mineração, areia ou rocha", "water": "Água",
               "no_data": "Sem dado"},
        "en": {"forest": "Forest", "open": "Savanna and native grassland", "planted": "Planted forest",
               "pasture": "Pasture", "crops": "Crops", "mosaic": "Mix of crops and pasture",
               "bare": "Built-up, mining, sand or rock", "water": "Water", "no_data": "No data"},
    },
    group_of=lambda code: _GROUP_OF.get(int(code), "no_data"),
)
