import csv, re

SRC = "apify_dataset_bDUJcCd3WFZkyVDpn.csv"
OUT = "sentences_en.csv"


def place_name(search_string):
    # 'Direct Detail URL: https://.../place/The+Pulisan/@1.6.../...' -> 'The Pulisan'
    seg = re.search(r"/place/([^/@]+)", search_string)
    return seg.group(1).replace("+", " ") if seg else search_string[:40]


rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
en = [r for r in rows if r["originalLanguage"] == "en" and r["text"].strip()]

out = []
for i, r in enumerate(en):
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", r["text"]) if s.strip()]
    for j, s in enumerate(sents):
        out.append({
            "place": place_name(r["searchString"]),
            "stars": r["stars"],
            "review_id": i,
            "sentence_id": j,
            "sentence": s,
        })

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["place", "stars", "review_id", "sentence_id", "sentence"])
    w.writeheader()
    w.writerows(out)

# self-check
assert len(out) > 0 and all(o["sentence"].strip() for o in out)
assert len({o["stars"] for o in out} - {"1", "2", "3", "4", "5", ""}) == 0
stars_ok = {o["stars"] for o in out} <= {"1", "2", "3", "4", "5"}
print(f"{len(en)} reviews -> {len(out)} sentences -> {OUT}")
print("by place:", {p: sum(1 for o in out if o["place"] == p) for p in {o["place"] for o in out}})
print("star-null reviews:", sum(1 for r in en if not r["stars"]))
