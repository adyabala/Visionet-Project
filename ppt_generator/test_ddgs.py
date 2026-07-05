from ddgs import DDGS

with DDGS() as ddgs:
    results = ddgs.images("cat", max_results=3)

print(results)