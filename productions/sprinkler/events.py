"""Key moments in seconds, as a function of shot duration D (shared by picture and sound)."""
def events(shot, D):
    return {"hook": {"glint": .6}, "valve": {"push": D * .35}, "heat": {"boil": D * .30}, "burst": {"pop": D * .235}, "rooms": {"all": .55, "undo": D * .44, "one": D * .66},
            "smoke": {"puff": .15, "flame": D * .55}, "mill": {"light": D * .50}, "mill_out": {"open": D * .42, "out": D * .74}, "close": {"look": D * .22}}[shot]
