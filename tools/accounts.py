USERS = ["Arcade828", "IllAddMyself", "TheAMVGuy"]  # owner's accounts: projects, favourites, follow lists
FRIENDS = ["JAK18", "madcow2000"]                   # owner's friends: shared projects only
GREATS = ["08jackt", "goalkeepery"]                 # admired creators of the time: shared projects only
# To add someone: add the name above, then run download.py, wayback.py and rebuild-site.bat.
OTHERS = FRIENDS + GREATS
KINDS = {**{u: ("projects", "favorites", "following", "followers") for u in USERS}, **{u: ("projects",) for u in OTHERS}}
