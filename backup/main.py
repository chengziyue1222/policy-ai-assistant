import argparse

from config import DEFAULT_DEPARTMENTS, OUTPUT_FILE
from spider import HubeiPolicySpider


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="湖北政务服务政策抓取引擎")
    parser.add_argument(
        "--departments",
        nargs="*",
        default=DEFAULT_DEPARTMENTS,
        help="部门代码列表，支持多个",
    )
    parser.add_argument(
        "--item-codes",
        nargs="*",
        default=None,
        help="仅抓取指定 itemCode，支持多个",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_FILE,
        help="输出 JSON 文件路径",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    spider = HubeiPolicySpider(departments=args.departments, output_file=args.output)
    spider.run(selected_item_codes=args.item_codes)


if __name__ == "__main__":
    main()
