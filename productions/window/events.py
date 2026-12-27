"""Key moments in seconds, as a function of shot duration D (shared by picture and sound)."""
def events(shot, D):
    return {"hook": {"pull": .95, "turn": 1.9, "point": 1.5}, "cruise": {}, "press": {}, "bolts": {"pops": [D * f for f in (.47, .55, .62, .69, .76)]}, "panes": {"split": .35, "hole": D * .62}, "hole": {"flow": D * .17, "load": D * .53},
            "crack": {"crack": .25, "burst": D * .22, "leak": D * .60}, "blowout": {"blow": D * .67}, "grip": {}, "landed": {"touch": D * .38}, "close": {"smile": D * .42}}[shot]
