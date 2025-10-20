import argparse

from scraper.config import load_config
from scraper.scraper import Scraper


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", "-c", default="config.json")
    args = parser.parse_args()

    cfg = load_config(args.config)
    s = Scraper(cfg)
    records = s.run()
    print(f"Toplam kayıt: {len(records)}")


if __name__ == "__main__":
    main()
