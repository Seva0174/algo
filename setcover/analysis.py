"""Analyse reproductible des résultats CSV et génération de graphiques SVG.

Aucune bibliothèque graphique externe n'est nécessaire : les graphiques sont
produits au format SVG afin d'être lisibles dans un navigateur et un rapport.
"""

import csv
import html
import math
import os


def _mean(values):
    return sum(values) / len(values) if values else None


def _std(values):
    if len(values) < 2:
        return 0.0
    avg = _mean(values)
    return math.sqrt(sum((value - avg) ** 2 for value in values) / (len(values) - 1))


def _group(rows, group_fields):
    groups = {}
    for row in rows:
        key = tuple(row.get(field, "") for field in group_fields)
        groups.setdefault(key, []).append(row)
    return groups


def family_of(instance):
    name = instance.upper()
    if name.startswith("RAND"):
        return "Random"
    for family in ("CYC", "CLR", "STS"):
        if name.startswith(family):
            return family
    if name.startswith("E.") or name.startswith("E-"):
        return "E"
    return "Other"


def aggregate(rows, group_fields=("family", "algorithm"), value_field="gap_pct"):
    """Calcule moyenne, écart-type et nombre de répétitions."""
    result = []
    usable = []
    for row in rows:
        copy = dict(row)
        copy["family"] = family_of(row.get("instance", ""))
        value = row.get(value_field)
        if value not in (None, ""):
            try:
                copy["_value"] = float(value)
                usable.append(copy)
            except ValueError:
                pass

    for key, group in _group(usable, ("family", "algorithm") if group_fields == ("family", "algorithm") else group_fields).items():
        values = [row["_value"] for row in group]
        item = dict(zip(group_fields, key))
        item.update({"mean": _mean(values), "std": _std(values), "count": len(values),
                     "min": min(values), "max": max(values), "value_field": value_field})
        result.append(item)
    return sorted(result, key=lambda item: tuple(str(item.get(field, "")) for field in group_fields))


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_summary(rows, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    gap = aggregate(rows, value_field="gap_pct")
    time = aggregate(rows, value_field="time_s")
    fields = ["family", "algorithm", "value_field", "mean", "std", "count", "min", "max"]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for item in gap + time:
            writer.writerow({field: item.get(field, "") for field in fields})


def svg_bar_chart(items, title, y_label, path):
    """Barres avec barres d'erreur = écart-type de l'échantillon."""
    width, height = 900, 520
    left, right, top, bottom = 90, 25, 60, 100
    chart_width = width - left - right
    chart_height = height - top - bottom

    values = [item["mean"] for item in items]
    stds = [item["std"] for item in items]
    if not values:
        values = [0]
        stds = [0]

    low = min(0.0, *(value - std for value, std in zip(values, stds)))
    high = max(0.0, *(value + std for value, std in zip(values, stds)))
    if high == low:
        high = low + 1.0

    def x_position(index):
        step = chart_width / len(items) if items else chart_width
        return left + step * (index + 0.5)

    def y_position(value):
        return top + (high - value) / (high - low) * chart_height

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{width/2}" y="28" text-anchor="middle" font-family="sans-serif" font-size="18">{html.escape(title)}</text>',
             f'<text x="18" y="{height/2}" text-anchor="middle" font-family="sans-serif" font-size="13" transform="rotate(-90 18 {height/2})">{html.escape(y_label)}</text>']

    zero = y_position(0)
    parts.append(f'<line x1="{left}" y1="{zero:.1f}" x2="{width-right}" y2="{zero:.1f}" stroke="#666"/>')

    step = chart_width / len(items) if items else chart_width
    bar_width = min(60, step * 0.55)
    palette = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2"]

    for index, item in enumerate(items):
        x = x_position(index)
        y = y_position(item["mean"])
        top_y = y_position(item["mean"] + item["std"])
        bottom_y = y_position(item["mean"] - item["std"])
        color = palette[index % len(palette)]
        parts.append(f'<rect x="{x-bar_width/2:.1f}" y="{min(y, zero):.1f}" width="{bar_width:.1f}" height="{abs(zero-y):.1f}" fill="{color}"/>')
        parts.append(f'<line x1="{x:.1f}" y1="{top_y:.1f}" x2="{x:.1f}" y2="{bottom_y:.1f}" stroke="#222" stroke-width="2"/>')
        parts.append(f'<line x1="{x-bar_width*0.25:.1f}" y1="{top_y:.1f}" x2="{x+bar_width*0.25:.1f}" y2="{top_y:.1f}" stroke="#222" stroke-width="2"/>')
        parts.append(f'<line x1="{x-bar_width*0.25:.1f}" y1="{bottom_y:.1f}" x2="{x+bar_width*0.25:.1f}" y2="{bottom_y:.1f}" stroke="#222" stroke-width="2"/>')
        label = f'{item["family"]} / {item["algorithm"]}'
        parts.append(f'<text x="{x:.1f}" y="{height-bottom+25:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" transform="rotate(-35 {x:.1f} {height-bottom+25:.1f})">{html.escape(label)}</text>')
        parts.append(f'<text x="{x:.1f}" y="{min(y, top_y)-7:.1f}" text-anchor="middle" font-family="sans-serif" font-size="11">{item["mean"]:.2f}</text>')

    for tick in range(5):
        value = low + (high - low) * tick / 4
        y = y_position(value)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#ddd"/>')
        parts.append(f'<text x="{left-8}" y="{y+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11">{value:.2f}</text>')

    parts.append('</svg>')
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        f.write("\n".join(parts))


def density_parameter(instance_name):
    """Densité demandée au générateur, lue dans le nom : "rand_n25_m25_p0.05_s0" -> 0.05.

    (La colonne "density" du CSV est la densité MESURÉE, un peu différente pour chaque
    instance à cause de la réparation : elle ne sert pas à regrouper les instances.)
    """
    for morceau in instance_name.split("_"):
        if morceau.startswith("p"):
            return morceau[1:]
    return ""


def fill_generated_reference(rows):
    """Donne une valeur de référence aux instances générées, qui n'en ont pas.

    Pour chaque instance générée :
      * si un algorithme EXACT a terminé (statut "ok"), son coût est l'optimum
        -> known_status = "optimal" ;
      * sinon, on prend le meilleur coût trouvé par n'importe quel algorithme
        -> known_status = "best_found" (ce n'est PAS un optimum prouvé).
    Puis on calcule l'écart (gap_pct) de chaque ligne qui a une solution.
    Les lignes sont modifiées sur place.
    """
    # 1. on range les lignes par instance
    par_instance = {}
    for row in rows:
        if family_of(row.get("instance", "")) != "Random":
            continue
        nom = row["instance"]
        if nom not in par_instance:
            par_instance[nom] = []
        par_instance[nom].append(row)

    for nom in par_instance:
        lignes = par_instance[nom]

        # 2. optimum prouvé par un algorithme exact qui a terminé ?
        optimum = None
        for row in lignes:
            if row["exact"] == "True" and row["status"] == "ok":
                optimum = int(row["cost"])

        # 3. sinon : meilleur coût trouvé (les dépassements de temps peuvent avoir un coût)
        reference = optimum
        statut = "optimal"
        if optimum is None:
            statut = "best_found"
            for row in lignes:
                if row["cost"] not in ("", None):
                    if reference is None or int(row["cost"]) < reference:
                        reference = int(row["cost"])
        if reference is None:
            continue            # aucun algorithme n'a trouvé de solution

        # 4. écart de chaque ligne à la référence
        for row in lignes:
            row["known"] = reference
            row["known_status"] = statut
            if row["cost"] not in ("", None):
                row["gap_pct"] = 100.0 * (int(row["cost"]) - reference) / reference


def time_by_size(rows, size_field):
    """Temps moyen par algorithme et par taille (size_field = "n", "m" ou "p").

    Le temps moyen est calculé sur les exécutions terminées (statut "ok") ;
    les dépassements de temps sont comptés à part ("timeouts").
    Renvoie une liste de dictionnaires {algorithm, size, mean, std, count, timeouts},
    triée par algorithme puis par taille croissante.
    """
    # 1. on range les lignes dans un dictionnaire : (algorithme, taille) -> [temps], nb timeouts
    temps_ok = {}
    nb_timeouts = {}
    for row in rows:
        algo = row["algorithm"]
        if size_field == "p":
            taille = float(density_parameter(row["instance"]))
        else:
            taille = int(row[size_field])
        cle = (algo, taille)
        if cle not in temps_ok:
            temps_ok[cle] = []
            nb_timeouts[cle] = 0
        if row["status"] == "ok":
            temps_ok[cle].append(float(row["time_s"]))
        elif row["status"] == "timeout":
            nb_timeouts[cle] += 1

    # 2. pour chaque groupe : moyenne, écart-type, nombre de mesures, dépassements
    result = []
    for cle in sorted(temps_ok):
        algo, taille = cle
        temps = temps_ok[cle]
        moyenne = None
        ecart_type = None
        if len(temps) > 0:
            moyenne = _mean(temps)
            ecart_type = _std(temps)
        result.append({"algorithm": algo, "size": taille, "mean": moyenne, "std": ecart_type,
                       "count": len(temps), "timeouts": nb_timeouts[cle]})
    return result


def write_time_by_size(items, size_field, path):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["algorithm", size_field, "mean_time_s", "std_time_s", "count_ok", "timeouts"])
        for item in items:
            writer.writerow([item["algorithm"], item["size"], item["mean"], item["std"],
                             item["count"], item["timeouts"]])


def svg_line_chart(items, size_field, title, path):
    """Courbes du temps en fonction de la taille, une courbe par algorithme.

    L'axe du temps est en échelle logarithmique (1 graduation = temps x 10) :
    sinon une courbe exponentielle écrase toutes les autres.
    """
    width, height = 900, 520
    left, right, top, bottom = 90, 180, 60, 60
    chart_width = width - left - right
    chart_height = height - top - bottom

    # un point sans temps moyen (que des dépassements de temps) n'est pas tracé :
    # la courbe s'arrête là où l'algorithme ne termine plus dans la limite de temps
    items = [item for item in items if item["mean"] is not None]
    if not items:
        return

    # bornes des axes ; un temps nul est remplacé par 1 microseconde (log(0) n'existe pas)
    tailles = sorted({item["size"] for item in items})
    temps = [max(item["mean"], 1e-6) for item in items]
    x_min, x_max = tailles[0], tailles[-1]
    if x_max == x_min:
        x_max = x_min + 1
    log_min = math.floor(math.log10(min(temps)))
    log_max = math.ceil(math.log10(max(temps)))
    if log_max == log_min:
        log_max = log_min + 1

    def x_position(taille):
        return left + (taille - x_min) / (x_max - x_min) * chart_width

    def y_position(secondes):
        valeur_log = math.log10(max(secondes, 1e-6))
        return top + (log_max - valeur_log) / (log_max - log_min) * chart_height

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{(left + width - right) / 2}" y="28" text-anchor="middle" font-family="sans-serif" font-size="18">{html.escape(title)}</text>',
             f'<text x="18" y="{height/2}" text-anchor="middle" font-family="sans-serif" font-size="13" transform="rotate(-90 18 {height/2})">Temps (secondes, échelle log)</text>',
             f'<text x="{left + chart_width/2}" y="{height-15}" text-anchor="middle" font-family="sans-serif" font-size="13">{size_field}</text>']

    # graduations horizontales : une ligne par puissance de 10
    for puissance in range(log_min, log_max + 1):
        y = y_position(10 ** puissance)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left+chart_width}" y2="{y:.1f}" stroke="#ddd"/>')
        parts.append(f'<text x="{left-8}" y="{y+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11">1e{puissance}</text>')

    # graduations verticales : une par taille mesurée
    for taille in tailles:
        x = x_position(taille)
        parts.append(f'<text x="{x:.1f}" y="{top+chart_height+18}" text-anchor="middle" font-family="sans-serif" font-size="11">{taille:g}</text>')

    # une courbe par algorithme
    palette = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2", "#B279A2", "#9D755D", "#222222"]
    algorithmes = sorted({item["algorithm"] for item in items})
    for index, algo in enumerate(algorithmes):
        couleur = palette[index % len(palette)]
        points = [item for item in items if item["algorithm"] == algo]
        coordonnees = []
        for item in points:
            coordonnees.append(f'{x_position(item["size"]):.1f},{y_position(item["mean"]):.1f}')
        parts.append(f'<polyline points="{" ".join(coordonnees)}" fill="none" stroke="{couleur}" stroke-width="2"/>')
        for item in points:
            parts.append(f'<circle cx="{x_position(item["size"]):.1f}" cy="{y_position(item["mean"]):.1f}" r="3" fill="{couleur}"/>')
        # légende à droite
        y_legende = top + 20 * index
        parts.append(f'<line x1="{left+chart_width+15}" y1="{y_legende}" x2="{left+chart_width+35}" y2="{y_legende}" stroke="{couleur}" stroke-width="3"/>')
        parts.append(f'<text x="{left+chart_width+40}" y="{y_legende+4}" font-family="sans-serif" font-size="12">{html.escape(algo)}</text>')

    parts.append('</svg>')
    with open(path, "w") as f:
        f.write("\n".join(parts))


def analyze(csv_paths, output_dir):
    """Analyse plusieurs CSV et écrit un résumé plus quatre graphiques."""
    rows = []
    for path in csv_paths:
        rows.extend(read_csv(path))

    os.makedirs(output_dir, exist_ok=True)
    fill_generated_reference(rows)      # écart pour les instances générées
    ok_rows = [row for row in rows if row.get("status") == "ok"]
    gap = aggregate(ok_rows, value_field="gap_pct")
    time = aggregate(ok_rows, value_field="time_s")

    write_summary(rows, os.path.join(output_dir, "summary.csv"))
    svg_bar_chart(gap, "Écart moyen à la référence par famille", "Écart (%)", os.path.join(output_dir, "gap_by_family.svg"))
    svg_bar_chart(time, "Temps moyen par famille", "Temps (secondes)", os.path.join(output_dir, "time_by_family.svg"))

    families = sorted({item["family"] for item in gap + time})
    for family in families:
        family_gap = [item for item in gap if item["family"] == family]
        family_time = [item for item in time if item["family"] == family]
        svg_bar_chart(family_gap, f"Écart moyen — {family}", "Écart (%)", os.path.join(output_dir, f"gap_{family.lower()}.svg"))
        svg_bar_chart(family_time, f"Temps moyen — {family}", "Temps (secondes)", os.path.join(output_dir, f"time_{family.lower()}.svg"))

    # Temps selon la taille, sur les instances générées seulement.
    # Pour un paramètre (n, m ou p = densité) qui prend au moins 2 valeurs,
    # on écrit time_by_n.csv / .svg (ou _m, _p).
    # Analyser chaque série séparément (une série = un seul paramètre qui varie).
    random_rows = [row for row in rows if family_of(row.get("instance", "")) == "Random"]
    for size_field in ("n", "m", "p"):
        valeurs = set()
        for row in random_rows:
            if size_field == "p":
                valeurs.add(density_parameter(row["instance"]))
            else:
                valeurs.add(row[size_field])
        if len(valeurs) >= 2:
            items = time_by_size(random_rows, size_field)
            write_time_by_size(items, size_field, os.path.join(output_dir, f"time_by_{size_field}.csv"))
            svg_line_chart(items, size_field, f"Temps selon {size_field} (instances générées)",
                           os.path.join(output_dir, f"time_by_{size_field}.svg"))

    return {"rows": len(rows), "feasible_runs": len(ok_rows), "summary": os.path.join(output_dir, "summary.csv")}
