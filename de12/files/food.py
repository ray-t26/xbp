import json
import os
import sys
import urllib.parse
import urllib.request

API_URL = "https://webservice.recruit.co.jp/hotpepper/gourmet/v1/"

COMPANIONS = {
    "A": "恋人",
    "B": "好きな人",
    "C": "親子",
    "D": "夫婦",
    "E": "友人",
    "F": "個人",
}

GENRES = {
    "A": ("和食", "G004", None),
    "B": ("洋食", "G006", None),
    "C": ("中華", "G007", None),
    "D": ("カフェ", "G014", None),
    "E": ("飲み屋", "G001", None),
    "F": ("ジャンルは問わない", None, None),
}

JAPANESE_FOOD = {
    "A": "定食",
    "B": "そば",
    "C": "うどん",
    "E": "肉料理",
    "F": "魚料理",
    "G": "和食",
}

WESTERN_FOOD = {
    "A": "ピザ",
    "B": "パスタ",
    "C": "肉料理",
    "D": "魚料理",
    "E": "洋食",
}

BUDGETS = {
    "A": ("〜2000円", "B009"),
    "B": ("2000〜3000円", "B010"),
    "C": ("3000〜5000円", "B011"),
    "D": ("5000〜10000円", "B003"),
    "E": ("10000円〜", "B004"),
    "F": ("金額は問わない", None),
}


def choose(title, choices):
    print("\n" + title)
    for key, value in choices.items():
        if isinstance(value, tuple):
            value = value[0]
        print(f"  {key}. {value}")

    while True:
        answer = input("選択してください: ").strip().upper()
        if answer in choices:
            return answer
        print("A〜Fの選択肢を入力してください。")


def search_restaurants(api_key, station, genre_code, budget_code, keyword):
    params = {
        "key": api_key,
        "keyword": station if not keyword else f"{station} {keyword}",
        "count": "10",
        "format": "json",
    }
    if genre_code:
        params["genre"] = genre_code
    if budget_code:
        params["budget"] = budget_code

    url = API_URL + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "restaurant-search/1.0"})

    with urllib.request.urlopen(request, timeout=15) as response:
        if response.status != 200:
            raise RuntimeError(f"APIからの応答が異常です（HTTP {response.status}）")
        data = json.loads(response.read().decode("utf-8"))

    return data.get("results", {}).get("shop", [])


def print_shop(index, shop):
    name = shop.get("name", "名称不明")
    genre = shop.get("genre", {}).get("name", "ジャンル不明")
    station = shop.get("station_name", "駅情報なし")
    access = shop.get("access", "")
    budget = shop.get("budget", {}).get("average", "価格情報なし")
    address = shop.get("address", "住所不明")
    url = shop.get("urls", {}).get("pc", "")

    print(f"\n{index}. {name}")
    print(f"   ジャンル: {genre}")
    print(f"   最寄り駅: {station}")
    print(f"   予算目安: {budget}")
    print(f"   住所: {address}")
    if access:
        print(f"   アクセス: {access}")
    if url:
        print(f"   詳細: {url}")


def main():
    print("飲食店検索")

    companion_key = choose("1. 一緒に行く相手を選ぶ", COMPANIONS)

    genre_key = choose("2. ジャンルを選ぶ", {k: v[0] for k, v in GENRES.items()})
    genre_name, genre_code, _ = GENRES[genre_key]
    keyword = ""

    if genre_key == "A":
        sub_key = choose("3. 和食のジャンルを選ぶ", JAPANESE_FOOD)
        keyword = JAPANESE_FOOD[sub_key]
    elif genre_key == "B":
        sub_key = choose("4. 洋食のジャンルを選ぶ", WESTERN_FOOD)
        keyword = WESTERN_FOOD[sub_key]

    budget_key = choose("5. 価格帯を選ぶ（円）", {k: v[0] for k, v in BUDGETS.items()})
    budget_name, budget_code = BUDGETS[budget_key]

    while True:
        station = input("\n6. 最寄り駅を入力してください: ").strip()
        if station:
            break
        print("駅名を入力してください。")

    api_key = os.getenv("HOTPEPPER_API_KEY", "82819793e80d092b").strip()
    if not api_key:
        print("\nエラー: 環境変数 HOTPEPPER_API_KEY にHot PepperグルメサーチAPIのキーを設定してください。")
        print("例（Windows PowerShell）: $env:HOTPEPPER_API_KEY='あなたのキー'")
        sys.exit(1)

    print("\n検索条件")
    print(f"  相手: {COMPANIONS[companion_key]}")
    print(f"  ジャンル: {genre_name}" + (f" / {keyword}" if keyword else ""))
    print(f"  価格帯: {budget_name}")
    print(f"  最寄り駅: {station}")

    try:
        shops = search_restaurants(api_key, station, genre_code, budget_code, keyword)
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"\nネットワークエラー: {error}")
        sys.exit(1)
    except Exception as error:
        print(f"\n検索エラー: {error}")
        sys.exit(1)

    if not shops:
        print("\n条件に一致する飲食店は見つかりませんでした。")
        return

    print(f"\n候補: {len(shops)}件")
    for index, shop in enumerate(shops, start=1):
        print_shop(index, shop)


if __name__ == "__main__":
    main()
