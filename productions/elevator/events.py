"""Key moments of each shot in seconds, as a function of shot duration D.
Imported by the Blender scenes AND the sound mixer, so picture and sound cannot drift apart."""
def events(shot, D):
    return {
        "hook":     {"snap": 0.42, "look": 0.75, "shrug": D * .6},
        "ropes":    {"snaps": [D * f for f in (.57, .65, .72, .78, .84)]},
        "fall":     {"snap": D * .45},
        "governor": {"trip": D * .55, "clamp": D * .66},
        "wedges":   {"contact": D * .45, "stop": D * 1.25},
        "halt":     {"stop": 0.42},
        "otis":     {"axe": D - .62},
        "held":     {"cut": 0.10, "catch": 0.27, "hat": D * .55},
        "tower":    {"impact": D * .56, "drop": D * .76},
        "severed":  {"snaps": [D * .16, D * .24, D * .32], "brake": D * .56},
        "pit":      {"land": 0.0, "wake": D * .62},
        "close":    {"shudder": D * .10, "calm": D * .34},
    }[shot]
