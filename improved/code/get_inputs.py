"""Download the public inputs into inputs/ and check each against its sha256.
Usage: python3 code/get_inputs.py
The BLS site refuses scripts, so one file is put in place by hand (see README.md)."""
import hashlib, io, os, sys, urllib.request, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN = os.path.join(HERE, "inputs")
FILES = {
    "report.pdf": ("https://cdn.openai.com/pdf/the-ai-jobs-transition-framework_report.pdf", None,
                   "5cd921c76f1ef2f19b31afd97fbbffbe870b312642d895b331e310d0d8f6ce28"),
    "authors/occupation-archetype-spreadsheet.csv": (
        "https://cdn.openai.com/signals/ai-job-transition-framework-data-download.zip", "occupation-archetype-spreadsheet.csv",
        "152a31b4e999dbb9f858971a1ba87500c91fc5cae97c0bceaafc171cdc446042"),
    "eloundou/full_labelset.tsv": ("https://raw.githubusercontent.com/openai/GPTs-are-GPTs/main/data/full_labelset.tsv", None,
                                   "094378905e1f3349e50a9a83dc69643a2ef227954d611c8316a46da08cb3d8de"),
    "onet/Task Ratings.txt": ("https://www.onetcenter.org/dl_files/database/db_27_2_text.zip", "Task Ratings.txt",
                              "c9aeadb26fce0134b6e1c0d44654b1c7e6819b8514fd489f9817836804a11bb4"),
}
BY_HAND = {"oews/national_M2024_dl.csv": "0f39a3dcd12de258edb8874d47e7225c96445b8d573d0cdedb2a52af844ba055"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    bad = 0
    for name, (url, member, want) in FILES.items():
        path = os.path.join(IN, name)
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            body = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=120).read()
            if member:
                z = zipfile.ZipFile(io.BytesIO(body))
                hit = [n for n in z.namelist() if n.endswith("/" + member) and "__MACOSX" not in n]
                body = z.read(hit[0])
            open(path, "wb").write(body)
        ok = sha(open(path, "rb").read()) == want
        bad += not ok
        print(("same file  " if ok else "DIFFERENT  ") + name)
    for name, want in BY_HAND.items():
        path = os.path.join(IN, name)
        if not os.path.exists(path):
            print("MISSING    " + name + "  (put in place by hand, see README.md)"); bad += 1
        else:
            print(("same file  " if sha(open(path, "rb").read()) == want else "other bytes (fine if saved from the BLS workbook)  ") + name)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
