name: Update Football IPTV

on:
  schedule:
    # Автозапуск каждые 2 часа
    - cron: '0 */2 * * *'
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repo
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install requests

      - name: Run IPTV checker
        run: python checker.py

      - name: Commit and push updated playlist
        run: |
          git config --local user.email "action@github.com"
          git config --local user.name "GitHub Action"
          git add football.m3u
          git commit -m "Auto-update football.m3u" || exit 0
          git push
