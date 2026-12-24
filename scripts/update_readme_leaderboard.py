"""Regenerate the README leaderboard from data/score-lock.json and registry/coingecko-top100.yaml."""
from pathlib import Path

from pqcouncil.leaderboard import update_readme

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print("README.md updated" if update_readme(root) else "README.md already up to date")
