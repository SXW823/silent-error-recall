import glob, re

files = glob.glob("*.out")
freq = [f for f in files if "freq" in f.lower()]
nmr = [f for f in files if "freq" not in f.lower()]
number = lambda f: re.findall(r"\d+", f)[-1:]
bad = [(a, b) for a, b in zip(freq, nmr) if number(a) != number(b)]
print("Frequency files:", len(freq), " NMR files:", len(nmr))
print("Mismatched pairs:", bad or "none")
print("Review needed:", bool(bad) or len(freq) != len(nmr) or not freq)
