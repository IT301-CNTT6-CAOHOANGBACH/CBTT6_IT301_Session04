"""Đọc cây danh mục tháng 7 từ JSON và in báo cáo."""
import json

from danh_muc import category_report


JULY_JSON = """
{
  "name": "Tháng 7",
  "items": [
    {
      "name": "Ăn uống",
      "items": [
        120000,
        {"name": "Cà phê", "items": [45000, 30000, -10000]}
      ]
    },
    {
      "name": "Di chuyển",
      "items": [
        {"name": "Xe buýt", "items": [8000, 8000]},
        50000
      ]
    },
    {"name": "Giải trí", "items": []}
  ]
}
"""


def convert_category(node):
    """Đổi object JSON danh mục thành bộ (tên, list phần tử) bằng đệ quy."""
    items = []
    for item in node["items"]:
        if isinstance(item, dict):
            items.append(convert_category(item))
        else:
            items.append(item)
    return node["name"], items


def main():
    json_tree = json.loads(JULY_JSON)
    july_category = convert_category(json_tree)
    print(category_report(july_category))


if __name__ == "__main__":
    main()
