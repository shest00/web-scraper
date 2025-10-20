import os
import time
import json
import csv
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
import urllib.robotparser as robotparser


class Scraper:
    def __init__(self, config: Dict[str, Any]):
        self.cfg = config
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.cfg.get("user_agent")})
        self.request_timeout = int(self.cfg.get("request_timeout", 20))
        self.delay = float(self.cfg.get("delay_seconds", 0))
        self.robot_parsers: Dict[str, robotparser.RobotFileParser] = {}

    def run(self) -> List[Dict[str, Any]]:
        records: List[Dict[str, Any]] = []
        for start_url in self.cfg["start_urls"]:
            current_url = start_url
            pages = 0
            max_pages = int(self.cfg.get("pagination", {}).get("max_pages", 1))
            while current_url and pages < max_pages:
                if self.cfg.get("respect_robots") and not self._can_fetch(current_url):
                    break
                html = self._fetch(current_url)
                if html is None:
                    break
                soup = BeautifulSoup(html, "lxml")
                items = self._parse_page(soup, current_url)
                records.extend(items)
                next_selector = self.cfg.get("pagination", {}).get("next_selector")
                if next_selector:
                    next_el = soup.select_one(next_selector)
                    if next_el and next_el.get("href"):
                        current_url = urljoin(current_url, next_el.get("href"))
                    else:
                        current_url = None
                else:
                    current_url = None
                pages += 1
                if self.delay:
                    time.sleep(self.delay)
        self._save(records)
        return records

    def _fetch(self, url: str) -> Optional[str]:
        try:
            resp = self.session.get(url, timeout=self.request_timeout)
            if resp.status_code >= 400:
                return None
            resp.encoding = resp.apparent_encoding or resp.encoding
            return resp.text
        except requests.RequestException:
            return None

    def _can_fetch(self, url: str) -> bool:
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        rp = self.robot_parsers.get(origin)
        if rp is None:
            rp = robotparser.RobotFileParser()
            rp.set_url(urljoin(origin, "/robots.txt"))
            try:
                rp.read()
            except Exception:
                pass
            self.robot_parsers[origin] = rp
        ua = self.cfg.get("user_agent", "*")
        try:
            return rp.can_fetch(ua, url)
        except Exception:
            return True

    def _parse_page(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        list_selector = self.cfg["list_selector"]
        elements = soup.select(list_selector)
        fields = self.cfg["fields"]
        for el in elements:
            rec: Dict[str, Any] = {}
            for f in fields:
                name = f["name"]
                sel = f["selector"]
                attr = f.get("attr")
                multiple = bool(f.get("multiple", False))
                absolute = bool(f.get("absolute", False))
                if multiple:
                    nodes = el.select(sel)
                    values: List[Any] = []
                    for n in nodes:
                        if attr:
                            v = n.get(attr)
                            if v is None:
                                continue
                            if absolute and isinstance(v, str):
                                v = urljoin(base_url, v)
                            values.append(v)
                        else:
                            values.append(n.get_text(strip=True))
                    rec[name] = values
                else:
                    n = el.select_one(sel)
                    if not n:
                        rec[name] = None
                    else:
                        if attr:
                            v = n.get(attr)
                            if isinstance(v, str) and absolute:
                                v = urljoin(base_url, v)
                            rec[name] = v
                        else:
                            rec[name] = n.get_text(strip=True)
            items.append(rec)
        return items

    def _save(self, records: List[Dict[str, Any]]) -> None:
        out = self.cfg["output"]
        fmt = out.get("format", "csv").lower()
        path = out.get("path", "output/results.csv" if fmt == "csv" else "output/results.jsonl")
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        if fmt == "jsonl":
            with open(path, "w", encoding="utf-8") as f:
                for r in records:
                    json.dump(r, f, ensure_ascii=False)
                    f.write("\n")
        else:
            fieldnames = [f["name"] for f in self.cfg["fields"]]
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for r in records:
                    normalized = {}
                    for k, v in r.items():
                        if isinstance(v, list):
                            normalized[k] = " | ".join([str(x) for x in v])
                        elif v is None:
                            normalized[k] = ""
                        else:
                            normalized[k] = v
                    writer.writerow(normalized)
